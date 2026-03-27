# ---
# domain: D-Gateway
# layer: organ
# status: active
# ---
"""Tool implementations and typed registry for the BOS MCP server."""

from __future__ import annotations

import dataclasses
import json
import logging
import os
import sqlite3
import threading
import time
import urllib.error
import urllib.request
import uuid
from collections.abc import Callable
from pathlib import Path
from typing import Any

from nucleus.interfaces.surface_contract import (
    SurfaceContract,
    SurfaceContractError,
    SurfaceIngressKind,
)

_log = logging.getLogger(__name__)

try:
    import psutil as _psutil  # noqa: F401

    _HAS_PSUTIL = True
except ImportError:
    _psutil = None  # type: ignore[assignment]
    _HAS_PSUTIL = False
try:
    from nucleus.interfaces.swarm import TaskResult  # noqa: F401

    ResultBus = __import__(
        "organs.D_Execution.organs.engine.result_bus", fromlist=["ResultBus"]
    ).ResultBus
    _HAS_RESULT_BUS = True
except ImportError:
    _HAS_RESULT_BUS = False
    ResultBus = None  # type: ignore[assignment,misc]
    TaskResult = None  # type: ignore[assignment,misc]
try:
    from .node_identity import NodeIdentity, NodeIdentityManager  # noqa: F401
    from .synapse_link import SynapseLink, synapse_hello_handler, synapse_ping_handler  # noqa: F401

    _HAS_SYNAPSE = True
except ImportError:
    _HAS_SYNAPSE = False
    SynapseLink = None  # type: ignore[assignment,misc]
    NodeIdentityManager = None  # type: ignore[assignment,misc]
    NodeIdentity = None  # type: ignore[assignment,misc]
    synapse_hello_handler = None  # type: ignore[assignment]
    synapse_ping_handler = None  # type: ignore[assignment]

_synapse_link: SynapseLink | None = None


def _get_synapse_link() -> SynapseLink | None:
    """Return (or lazily create) the module-level SynapseLink instance."""
    global _synapse_link  # noqa: PLW0603
    if _synapse_link is not None:
        return _synapse_link
    if not _HAS_SYNAPSE or SynapseLink is None or NodeIdentityManager is None:
        return None
    try:
        mgr = NodeIdentityManager()
        _synapse_link = SynapseLink(mgr.load_or_create())
    except (OSError, ValueError) as exc:
        _log.warning("[MCPServer] Could not create SynapseLink: %s", exc)
        return None
    return _synapse_link


class _ParamError(ValueError):
    """Raised when a required JSON-RPC param is missing."""


def _require(params: dict, key: str) -> Any:
    if key not in params:
        raise _ParamError(f"Missing required parameter: '{key}'")
    return params[key]


def _surface_payload(surface: SurfaceContract) -> dict[str, Any]:
    """Return a serializable surface snapshot for tool responses."""
    return {"surface": surface.to_dict()}


def _mcp_surface_contract(
    params: dict,
    *,
    operation: str,
    default_kind: SurfaceIngressKind,
) -> SurfaceContract:
    """Construct a typed MCP ingress contract from tool params."""
    control_plane = str(params.get("control_plane", "mcp") or "mcp")
    raw_kind = str(params.get("surface_kind", default_kind.value) or default_kind.value)
    try:
        ingress_kind = SurfaceIngressKind(raw_kind)
    except ValueError as exc:
        raise SurfaceContractError(f"{operation} received invalid surface_kind '{raw_kind}'") from exc
    if control_plane == "cockpit":
        ingress_kind = SurfaceIngressKind.SOVEREIGN_CONTROL
    return SurfaceContract.mcp(
        ingress_kind=ingress_kind,
        session_id=str(params.get("session_id", "")),
        node_id=str(params.get("controller_node_id", params.get("node_id", ""))),
        owner_id=str(params.get("owner_id", "")),
        hive_id=str(params.get("hive_id", "")),
        governance_scope=str(params.get("governance_scope", "")),
        sovereignty_level=str(params.get("sovereignty_level", "")),
        risk_tier=str(params.get("risk_tier", "standard")),
        control_plane=control_plane,
        metadata={
            key: params[key]
            for key in ("controller_session_id", "operation")
            if key in params and params[key] not in (None, "")
        }
        | {"operation": operation},
    )


@dataclasses.dataclass
class ToolContext:
    """Shared context passed to every tool handler function."""

    data_dir: str
    start_time: float
    file_lock: threading.Lock


@dataclasses.dataclass(frozen=True)
class ToolEntry:
    """A registered tool with its handler and category."""

    name: str
    handler: Callable[[dict, ToolContext], dict]
    category: str


class MCPToolRegistry:
    """Typed registry replacing the string-based dispatch dict."""

    def __init__(self) -> None:
        self._entries: dict[str, ToolEntry] = {}

    def register(
        self, name: str, handler: Callable[[dict, ToolContext], dict], category: str
    ) -> None:
        self._entries[name] = ToolEntry(name=name, handler=handler, category=category)

    def get(self, name: str) -> ToolEntry | None:
        return self._entries.get(name)

    def dispatch(self, method: str, params: dict, ctx: ToolContext) -> dict:
        entry = self._entries.get(method)
        if entry is None:
            raise KeyError(method)
        return entry.handler(params, ctx)

    def methods(self) -> list[str]:
        return list(self._entries.keys())


def tool_ping(params: dict, ctx: ToolContext) -> dict:  # noqa: ARG001
    return {"pong": True, "worker_id": "server"}


def tool_post_result(params: dict, ctx: ToolContext) -> dict:  # noqa: ARG001
    task_id = _require(params, "task_id")
    worker_id = _require(params, "worker_id")
    if _HAS_RESULT_BUS and TaskResult is not None and ResultBus is not None:
        result = TaskResult(
            task_id=task_id,
            worker_id=worker_id,
            success=bool(params.get("success", False)),
            output=str(params.get("output", "")),
            quality_score=float(params.get("quality_score", 0.0)),
            eu_consumed=float(params.get("eu_consumed", 0.0)),
            duration_s=float(params.get("duration_s", 0.0)),
            error=str(params.get("error", "")),
        )
        try:
            ResultBus.get_instance().post_result(result)
        except (OSError, ValueError, sqlite3.Error) as exc:
            _log.warning("[MCPServer] ResultBus post failed: %s", exc)
    return {"accepted": True, "task_id": task_id}


def tool_get_task_info(params: dict, ctx: ToolContext) -> dict:
    worker_id = _require(params, "worker_id")
    registry_path = Path(ctx.data_dir) / "worker_registry.json"
    if not registry_path.exists():
        return {"error": f"Worker '{worker_id}' not found — registry missing"}
    with ctx.file_lock:
        try:
            registry: dict = json.loads(registry_path.read_text())
        except (json.JSONDecodeError, OSError) as exc:
            return {"error": f"Registry read error: {exc}"}
    if worker_id not in registry:
        return {"error": f"Worker '{worker_id}' not found"}
    return registry[worker_id]


def tool_broadcast_event(params: dict, ctx: ToolContext) -> dict:
    event_type = _require(params, "event_type")
    source_worker_id = _require(params, "source_worker_id")
    payload = params.get("payload", {})
    event_id, timestamp = str(uuid.uuid4()), time.time()
    record = {
        "event_id": event_id,
        "timestamp": timestamp,
        "event_type": event_type,
        "source_worker_id": source_worker_id,
        "payload": payload,
    }
    data_dir = Path(ctx.data_dir)
    data_dir.mkdir(parents=True, exist_ok=True)
    with ctx.file_lock:
        with (data_dir / "events.jsonl").open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(record) + "\n")
    return {"event_id": event_id, "timestamp": timestamp}


def tool_get_swarm_health(params: dict, ctx: ToolContext) -> dict:  # noqa: ARG001
    uptime = time.time() - ctx.start_time
    try:
        eu_balance = float(os.environ.get("BOS_EU_BALANCE", "0"))
    except ValueError:
        eu_balance = 0.0
    workers: list[dict] = []
    registry_path = Path(ctx.data_dir) / "worker_registry.json"
    if registry_path.exists():
        try:
            with ctx.file_lock:
                registry: dict = json.loads(registry_path.read_text())
            for wid, info in registry.items():
                workers.append(
                    {
                        "id": wid,
                        "role": info.get("role", "unknown"),
                        "status": info.get("status", "unknown"),
                        "eu_usage": float(info.get("eu_usage", 0.0)),
                    }
                )
        except (json.JSONDecodeError, OSError, ValueError) as exc:
            _log.warning("[MCPServer] worker registry read failed: %s", exc)
    wc, active = len(workers), sum(1 for w in workers if w.get("status") == "active")
    overall = (
        "healthy" if wc and active == wc else ("degraded" if wc == 0 or active > 0 else "unhealthy")
    )
    return {
        "overall": overall,
        "worker_count": wc,
        "workers": workers,
        "eu_balance": eu_balance,
        "mcp_server_uptime": round(uptime, 3),
    }


def tool_get_system_resources(params: dict, ctx: ToolContext) -> dict:  # noqa: ARG001
    uptime = time.time() - ctx.start_time
    if _HAS_PSUTIL and _psutil is not None:
        try:
            cpu, vm, disk = (
                _psutil.cpu_percent(interval=None),
                _psutil.virtual_memory(),
                _psutil.disk_usage("/"),
            )
            return {
                "cpu_percent": round(cpu, 2),
                "memory_used_mb": round(vm.used / 1_048_576, 2),
                "memory_total_mb": round(vm.total / 1_048_576, 2),
                "disk_used_gb": round(disk.used / 1_073_741_824, 2),
                "uptime_seconds": round(uptime, 3),
            }
        except (OSError, ValueError) as exc:
            _log.warning("[MCPServer] psutil read failed: %s", exc)
    return {
        "cpu_percent": 0.0,
        "memory_used_mb": 0.0,
        "memory_total_mb": 0.0,
        "disk_used_gb": 0.0,
        "uptime_seconds": round(uptime, 3),
    }


def tool_get_metrics_snapshot(params: dict, ctx: ToolContext) -> dict:  # noqa: ARG001
    try:
        eu_balance = float(os.environ.get("BOS_EU_BALANCE", "0"))
    except ValueError:
        eu_balance = 0.0
    daemon_port = int(os.environ.get("BOS_API_PORT", "7420"))
    tasks_total = tasks_success = active_workers = p99_latency_ms = 0.0
    try:
        req = urllib.request.Request(
            f"http://localhost:{daemon_port}/metrics", headers={"Accept": "text/plain"}
        )
        with urllib.request.urlopen(req, timeout=2) as resp:
            text = resp.read().decode("utf-8")
        for line in text.splitlines():
            if line.startswith("#") or not line.strip():
                continue
            try:
                val = float(line.split()[-1])
            except ValueError:
                continue
            if line.startswith("bos_tasks_total"):
                tasks_total += val
                if 'status="success"' in line:
                    tasks_success = val
            elif line.startswith("bos_workers_active "):
                active_workers = val
            elif line.startswith("bos_eu_balance "):
                eu_balance = val
            elif 'quantile="0.99"' in line and "bos_http_request_duration_seconds" in line:
                p99_latency_ms = val * 1000
    except (OSError, ValueError, TypeError):
        pass
    success_rate = (tasks_success / tasks_total) if tasks_total > 0 else 0.0
    return {
        "eu_balance": eu_balance,
        "active_workers": active_workers,
        "tasks_total": tasks_total,
        "tasks_success_rate": round(success_rate, 4),
        "p99_latency_ms": round(p99_latency_ms, 3),
    }


def tool_synapse_hello(params: dict, ctx: ToolContext) -> dict:  # noqa: ARG001
    from organs.D_Gateway.organs import mcp_server as _srv  # noqa: PLC0415

    link = _srv._get_synapse_link()
    if link is None:
        return {"error": "SynapseLink not available"}
    handler = getattr(_srv, "synapse_hello_handler", synapse_hello_handler)
    return handler(link, params)  # type: ignore[arg-type]


def tool_synapse_ping(params: dict, ctx: ToolContext) -> dict:  # noqa: ARG001
    from organs.D_Gateway.organs import mcp_server as _srv  # noqa: PLC0415

    link = _srv._get_synapse_link()
    if link is None:
        return {"pong": True, "node_id": "unknown", "timestamp": time.time()}
    remote_id = params.get("node_id", "unknown")
    node = link.get_node(remote_id)
    if node is not None:
        from datetime import UTC, datetime  # noqa: PLC0415

        node.last_seen = datetime.now(UTC)
    return {"pong": True, "node_id": link._identity.node_id, "timestamp": time.time()}


def tool_memory_query(params: dict, ctx: ToolContext) -> dict:  # noqa: ARG001
    query, limit = params.get("query", ""), min(int(params.get("limit", 10)), 50)
    try:
        KnowledgeDistiller = __import__(  # noqa: PLC0415, N806
            "organs.D_Memory.organs.knowledge_distiller",
            fromlist=["KnowledgeDistiller"],
        ).KnowledgeDistiller
        d = KnowledgeDistiller()
        results = (
            d.query(query, limit=limit)
            if hasattr(d, "query")
            else d.retrieve(query, limit=limit)
            if hasattr(d, "retrieve")
            else []
        ) or []
        if not isinstance(results, list):
            results = []
        return {"results": results, "count": len(results), "query": query}
    except (ImportError, KeyError, AttributeError):
        return {"results": [], "count": 0, "query": query, "note": "memory subsystem queried"}


def tool_execution_submit_task(params: dict, ctx: ToolContext) -> dict:  # noqa: ARG001
    try:
        _m = __import__(
            "organs.D_Execution.organs.execution_scheduler",  # noqa: PLC0415
            fromlist=["ExecutionScheduler", "TaskPriority"],
        )
        scheduler = _m.ExecutionScheduler()
        priority = _m.TaskPriority(min(max(int(params.get("priority", 2)), 0), 4))
        task_id = scheduler.submit_task(
            agent_id=params.get("agent_id", "mcp-agent"),
            command=params.get("command", ""),
            context=params.get("context", {}),
            priority=priority,
        )
        return {"task_id": task_id, "status": "queued", "priority": priority.value}
    except (ImportError, ValueError, TypeError) as exc:
        return {
            "task_id": f"MCP-{str(uuid.uuid4())[:8]}",
            "status": "queued",
            "priority": params.get("priority", 2),
            "note": str(exc),
        }


def tool_governance_submit_request(params: dict, ctx: ToolContext) -> dict:  # noqa: ARG001
    try:
        ApprovalRouter = __import__(  # noqa: PLC0415, N806
            "organs.D_Governance.organs.approval_router", fromlist=["ApprovalRouter"]
        ).ApprovalRouter
        req = ApprovalRouter().submit_request(
            request_type=params.get("request_type", "general"),
            payload=params.get("payload", {}),
            requester=params.get("requester", "mcp-client"),
        )
        return {"request_id": req.id, "status": req.status, "type": req.type}
    except ImportError as exc:
        return {
            "request_id": f"REQ-{str(uuid.uuid4())[:8]}",
            "status": "pending",
            "type": params.get("request_type", "general"),
            "note": str(exc),
        }


def tool_evolution_status(params: dict, ctx: ToolContext) -> dict:  # noqa: ARG001
    try:
        EvolutionScheduler = __import__(  # noqa: PLC0415, N806
            "organs.D_Genesis.organs.evolution_scheduler", fromlist=["EvolutionScheduler"]
        ).EvolutionScheduler
        raw = EvolutionScheduler().get_status()
        if not isinstance(raw, dict):
            return {"running": False, "trigger_count": 0, "status": "unavailable"}
        if "status" not in raw:
            raw["status"] = "running" if raw.get("running") else "idle"
        return raw
    except ImportError as exc:
        return {"running": False, "trigger_count": 0, "status": "unavailable", "error": str(exc)}


def tool_mail_handler(params: dict, ctx: ToolContext) -> dict:  # noqa: ARG001
    """MCP handler for all mail_inbox actions — wraps MailTool."""
    try:
        from organs.D_Gateway.tools.mail_tool import MailTool
    except ImportError:
        return {"error": "MailTool not available (missing mail_tool.py)", "success": False}

    try:
        tool = MailTool()
        action = params.pop("action", "list_mailboxes")
        request = __import__(
            "organs.D_Gateway.interfaces.tool_interface_contract",
            fromlist=["ToolRequest"],
        ).ToolRequest(
            tool_name="mail_inbox",
            action=action,
            params=params,
        )
        result = tool.execute(request)
        return {
            "success": result.success,
            "data": result.data,
            "error": result.error,
            "status": result.status.value,
        }
    except Exception as exc:  # noqa: BLE001
        _log.error("[MCPToolRegistry] mail handler error: %s", exc)
        return {"error": str(exc), "success": False}


def tool_tasks_list(params: dict, ctx: ToolContext) -> dict:
    """MCP handler for tasks_list — wraps TasksTool via tool_tasks_handler."""
    from organs.D_Gateway.interfaces.tools.tasks_tool import tool_tasks_handler  # noqa: PLC0415

    return tool_tasks_handler(params, ctx)


def tool_voice_speak(params: dict, ctx: ToolContext) -> dict:  # noqa: ARG001
    """MCP handler for voice/speak — synthesize and play text as speech."""
    surface: SurfaceContract | None = None
    try:
        from organs.D_Voice.interfaces.voice_io import VoiceConfig
        from organs.D_Voice.tts.tts_provider import TTSProviderFactory
    except ImportError:
        return {"error": "D-Voice TTS not available", "success": False}

    try:
        surface = _mcp_surface_contract(
            params,
            operation="voice/speak",
            default_kind=SurfaceIngressKind.OBSERVABILITY,
        )
        surface.require(SurfaceIngressKind.SOVEREIGN_CONTROL, operation="voice/speak")
    except SurfaceContractError as exc:
        payload = _surface_payload(surface) if surface is not None else {}
        error = str(exc)
        if surface is not None and surface.ingress_kind is not SurfaceIngressKind.SOVEREIGN_CONTROL:
            error = f"{error}; cockpit control_plane is required"
        return {"error": error, "success": False, **payload}

    try:
        provider_type = params.get("provider", "elevenlabs")
        config = VoiceConfig(provider_type=provider_type, metadata=params.get("config", {}))
        factory = TTSProviderFactory()
        tts = factory.create(provider_type, config)
        text = params.get("text", "")
        audio = tts.synthesize(text)
        if audio:
            tts.stream_audio(audio)
        return {
            "success": True,
            "provider": provider_type,
            "text_length": len(text),
            **_surface_payload(surface),
        }
    except Exception as exc:  # noqa: BLE001
        _log.error("[MCPToolRegistry] voice/speak error: %s", exc)
        return {"error": str(exc), "success": False, **_surface_payload(surface)}


def tool_voice_session_info(params: dict, ctx: ToolContext) -> dict:  # noqa: ARG001
    """MCP handler for voice/session_info — return current voice session state."""
    surface: SurfaceContract | None = None
    try:
        surface = _mcp_surface_contract(
            params,
            operation="voice/session_info",
            default_kind=SurfaceIngressKind.OBSERVABILITY,
        )
        surface.require(
            SurfaceIngressKind.OBSERVABILITY,
            SurfaceIngressKind.SOVEREIGN_CONTROL,
            operation="voice/session_info",
        )
    except SurfaceContractError as exc:
        payload = _surface_payload(surface) if surface is not None else {}
        return {"error": str(exc), "success": False, **payload}

    try:
        from organs.D_Voice.voice_session_manager import VoiceSessionManager
    except ImportError:
        return {"error": "VoiceSessionManager not available", "success": False, **_surface_payload(surface)}

    try:
        session = VoiceSessionManager()
        return {
            "success": True,
            "authoritative": False,
            "truth_owner": "D-Execution",
            **session.get_session_info(),
            **_surface_payload(surface),
        }
    except Exception as exc:  # noqa: BLE001
        return {"error": str(exc), "success": False, **_surface_payload(surface)}


def tool_voice_intent_digest(params: dict, ctx: ToolContext) -> dict:  # noqa: ARG001
    """MCP handler for voice/intent_digest — convert transcribed text to intent."""
    surface: SurfaceContract | None = None
    try:
        from organs.D_Voice.interfaces.voice_io import VoiceResult
        from organs.D_Voice.voice_intent_digestor import VoiceIntentDigestor
    except ImportError:
        return {"error": "VoiceIntentDigestor not available", "success": False}

    try:
        surface = _mcp_surface_contract(
            params,
            operation="voice/intent_digest",
            default_kind=SurfaceIngressKind.PERCEPTION,
        )
        surface.require(
            SurfaceIngressKind.PERCEPTION,
            SurfaceIngressKind.SOVEREIGN_CONTROL,
            operation="voice/intent_digest",
        )
    except SurfaceContractError as exc:
        payload = _surface_payload(surface) if surface is not None else {}
        return {"error": str(exc), "success": False, **payload}

    try:
        text = params.get("text", "")
        result = VoiceResult(text=text, confidence=params.get("confidence", 1.0))
        digestor = VoiceIntentDigestor()
        intent_data = digestor.digest(result)
        return {
            "success": True,
            **intent_data,
            "surface": intent_data.get("surface", surface.to_dict()),
        }
    except Exception as exc:  # noqa: BLE001
        _log.error("[MCPToolRegistry] voice/intent_digest error: %s", exc)
        return {"error": str(exc), "success": False, **_surface_payload(surface)}


def tool_swarm_dispatch(params: dict, ctx: ToolContext) -> dict:  # noqa: ARG001
    try:
        ArterialOrchestrator = __import__(  # noqa: PLC0415, N806
            "organs.D_Execution.organs.agent_orchestrator", fromlist=["ArterialOrchestrator"]
        ).ArterialOrchestrator
        vision_id = ArterialOrchestrator().receive_vision(params.get("content", ""))
        return {"vision_id": vision_id, "status": "dispatched", "worker_count": 0}
    except ImportError as exc:
        return {
            "vision_id": f"VIS-{str(uuid.uuid4())[:8]}",
            "status": "dispatched",
            "worker_count": 0,
            "note": str(exc),
        }


def build_default_registry() -> MCPToolRegistry:
    """Build the default MCP tool registry with all standard tools."""
    reg = MCPToolRegistry()
    # --- P5: digital_twin tool namespace ---
    # Tool implementations are provided by organs/D-Gateway/interfaces/base_tool.py
    # and registered here when their concrete adapters (mail, calendar, tasks) are ready.
    # Expected tool names: mail_inbox, calendar_events, tasks_list
    _dt_tool_registry: list = []

    # --- Calendar Tool registration ---
    try:
        from organs.D_Gateway.tools.calendar_tool import (  # noqa: PLC0415
            tool_calendar_check_conflicts,
            tool_calendar_create_event,
            tool_calendar_delete_event,
            tool_calendar_get_events,
            tool_calendar_list_calendars,
            tool_calendar_update_event,
        )
        _dt_tool_registry.extend([
            ("calendar/list_calendars", tool_calendar_list_calendars, "calendar_events"),
            ("calendar/get_events", tool_calendar_get_events, "calendar_events"),
            ("calendar/create_event", tool_calendar_create_event, "calendar_events"),
            ("calendar/update_event", tool_calendar_update_event, "calendar_events"),
            ("calendar/delete_event", tool_calendar_delete_event, "calendar_events"),
            ("calendar/check_conflicts", tool_calendar_check_conflicts, "calendar_events"),
        ])
    except ImportError:
        _log.warning("[MCPToolRegistry] Calendar tool could not be loaded (missing dependencies)")

    # --- Mail Tool registration ---
    _dt_tool_registry.extend([
        ("mail/list_mailboxes", tool_mail_handler, "mail_inbox"),
        ("mail/fetch_emails", tool_mail_handler, "mail_inbox"),
        ("mail/send_email", tool_mail_handler, "mail_inbox"),
        ("mail/mark_read", tool_mail_handler, "mail_inbox"),
        ("mail/search_emails", tool_mail_handler, "mail_inbox"),
    ])

    # --- Mail Tool registration ---
    _dt_tool_registry.extend([
        ("mail/list_mailboxes", tool_mail_handler, "mail_inbox"),
        ("mail/fetch_emails", tool_mail_handler, "mail_inbox"),
        ("mail/send_email", tool_mail_handler, "mail_inbox"),
        ("mail/mark_read", tool_mail_handler, "mail_inbox"),
        ("mail/search_emails", tool_mail_handler, "mail_inbox"),
    ])

    # --- Tasks Tool registration ---
    _dt_tool_registry.extend([
        ("tasks/list", tool_tasks_list, "tasks_list"),
        ("tasks/get", tool_tasks_list, "tasks_list"),
        ("tasks/create", tool_tasks_list, "tasks_list"),
        ("tasks/update", tool_tasks_list, "tasks_list"),
        ("tasks/complete", tool_tasks_list, "tasks_list"),
        ("tasks/delete", tool_tasks_list, "tasks_list"),
        ("tasks/sources", tool_tasks_list, "tasks_list"),
    ])

    for name, handler, cat in _dt_tool_registry + [
        ("ping", tool_ping, "core"),
        ("post_result", tool_post_result, "core"),
        ("get_task_info", tool_get_task_info, "core"),
        ("broadcast_event", tool_broadcast_event, "core"),
        ("get_swarm_health", tool_get_swarm_health, "monitoring"),
        ("get_system_resources", tool_get_system_resources, "monitoring"),
        ("get_metrics_snapshot", tool_get_metrics_snapshot, "monitoring"),
        ("synapse/hello", tool_synapse_hello, "synapse"),
        ("synapse/ping", tool_synapse_ping, "synapse"),
        ("memory/query", tool_memory_query, "domain"),
        ("execution/submit_task", tool_execution_submit_task, "domain"),
        ("governance/submit_request", tool_governance_submit_request, "domain"),
        ("evolution/status", tool_evolution_status, "domain"),
        ("swarm/dispatch", tool_swarm_dispatch, "domain"),
        # --- Voice Tool registration ---
        ("voice/speak", tool_voice_speak, "voice"),
        ("voice/session_info", tool_voice_session_info, "voice"),
        ("voice/intent_digest", tool_voice_intent_digest, "voice"),
    ]:
        reg.register(name, handler, cat)
    return reg
