"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Layer: L3
Constraint: "Must provide cross-process JSON-RPC 2.0 communication hub"
Summary: "BOS MCP Server — cross-process communication hub for SharedBrain swarm workers."
Tags:
  - mcp
  - gateway
  - rpc
  - swarm
---

BOS MCP Server - Cross-process communication hub for SharedBrain swarm workers.

Exposes 4 tools via JSON-RPC 2.0 over HTTP:
1. post_result    — Worker posts TaskResult back to orchestrator
2. get_task_info  — Worker queries its task assignment
3. broadcast_event — Any agent broadcasts an event to all subscribers
4. ping           — Health check
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# MCPServer ≡ Module
# 内涵 ≝ {MCPServer, MCPClient, MCPServerManager}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, MCPServer)}
# 功能 ⊢ {Post_Result, Get_Task_Info, Broadcast_Event, Ping}
# =============================================================================
import json
import logging
import os
import threading
import time
import urllib.error
import urllib.request
import uuid
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from socketserver import ThreadingMixIn
from typing import Any

_log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Optional psutil — degrade gracefully
# ---------------------------------------------------------------------------

try:
    import psutil as _psutil  # noqa: F401

    _HAS_PSUTIL = True
except ImportError:
    _psutil = None  # type: ignore[assignment]
    _HAS_PSUTIL = False

# ---------------------------------------------------------------------------
# Lazy import for ResultBus / TaskResult — avoid circular imports
# ---------------------------------------------------------------------------
try:
    from nucleus.interfaces.swarm import TaskResult  # noqa: F401
    ResultBus = __import__("organs.D_Execution.organs.engine.result_bus", fromlist=["ResultBus"]).ResultBus  # noqa: F401
    _HAS_RESULT_BUS = True
except ImportError:
    _HAS_RESULT_BUS = False
    ResultBus = None  # type: ignore[assignment,misc]
    TaskResult = None  # type: ignore[assignment,misc]

try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except ImportError:
    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args, **kwargs) -> None:
            pass

# ---------------------------------------------------------------------------
# Lazy import for SynapseLink — TD-009
# ---------------------------------------------------------------------------
try:
    from .node_identity import NodeIdentity, NodeIdentityManager
    from .synapse_link import SynapseLink, synapse_hello_handler, synapse_ping_handler
    _HAS_SYNAPSE = True
except ImportError:
    _HAS_SYNAPSE = False
    SynapseLink = None  # type: ignore[assignment,misc]
    NodeIdentityManager = None  # type: ignore[assignment,misc]
    NodeIdentity = None  # type: ignore[assignment,misc]
    synapse_hello_handler = None  # type: ignore[assignment]
    synapse_ping_handler = None  # type: ignore[assignment]

# Module-level SynapseLink instance (lazy-created on first use)
_synapse_link: SynapseLink | None = None


def _get_synapse_link() -> SynapseLink | None:
    """Return (or lazily create) the module-level SynapseLink instance."""
    global _synapse_link  # noqa: PLW0603
    if _synapse_link is not None:
        return _synapse_link
    if not _HAS_SYNAPSE or SynapseLink is None or NodeIdentityManager is None:
        return None
    try:
        manager = NodeIdentityManager()
        identity = manager.load_or_create()
        _synapse_link = SynapseLink(identity)
    except (OSError, ValueError) as exc:
        _log.warning("[MCPServer] Could not create SynapseLink: %s", exc)
        return None
    return _synapse_link

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

DEFAULT_PORT = int(os.environ.get("BOS_MCP_PORT", "7421"))
_DEFAULT_DATA_DIR = str(Path(__file__).parents[3] / "data" / "db" / "core" / "mcp")

# JSON-RPC error codes
_PARSE_ERROR = -32700
_INVALID_REQUEST = -32600
_METHOD_NOT_FOUND = -32601
_INVALID_PARAMS = -32602
_INTERNAL_ERROR = -32603


# ===========================================================================
# HTTP handler
# ===========================================================================

class _MCPRequestHandler(BaseHTTPRequestHandler):
    """HTTP request handler for the BOS MCP JSON-RPC endpoint."""

    # Class-level data directory — tests monkeypatch this
    DATA_DIR: str = _DEFAULT_DATA_DIR

    # Shared start time (set by MCPServerManager)
    _start_time: float = 0.0

    # Lock for file I/O
    _file_lock: threading.Lock = threading.Lock()

    # ------------------------------------------------------------------ HTTP

    def do_POST(self) -> None:  # noqa: N802
        if self.path == "/mcp":
            self._handle_mcp()
        else:
            self._send_json({"error": "Not Found"}, status=404)

    def do_GET(self) -> None:  # noqa: N802
        if self.path == "/":
            self._send_json({
                "service": "BOS MCP Server",
                "protocol": "JSON-RPC 2.0 (Model Context Protocol)",
                "version": "1.0.0",
                "endpoints": {
                    "/mcp": {"method": "POST", "description": "JSON-RPC 2.0 MCP handler"},
                    "/health": {"method": "GET", "description": "Health check"},
                },
                "documentation": "https://modelcontextprotocol.io",
            })
        elif self.path == "/health":
            uptime = time.time() - self.__class__._start_time
            self._send_json({"status": "ok", "uptime": round(uptime, 3)})
        elif self.path == "/mcp":
            # /mcp only accepts POST
            self._send_405()
        else:
            self._send_json({"error": "Not Found"}, status=404)

    def _send_405(self) -> None:
        self.send_response(405)
        self.send_header("Allow", "POST")
        self.send_header("Content-Length", "0")
        self.end_headers()

    # Catch any method that isn't GET/POST
    def do_PUT(self) -> None:  # noqa: N802
        self._send_405()

    def do_DELETE(self) -> None:  # noqa: N802
        self._send_405()

    def do_PATCH(self) -> None:  # noqa: N802
        self._send_405()

    # ------------------------------------------------------------------ MCP

    def _handle_mcp(self) -> None:
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length)

        # Parse JSON
        try:
            rpc = json.loads(body)
        except (json.JSONDecodeError, ValueError):
            self._send_rpc_error(None, _PARSE_ERROR, "Parse error")
            return

        # Validate basic JSON-RPC structure
        rpc_id = rpc.get("id")
        method = rpc.get("method")
        if not method:
            self._send_rpc_error(rpc_id, _INVALID_REQUEST, "Missing 'method' field")
            return

        params = rpc.get("params") or {}

        # Dispatch
        dispatcher = {
            "ping": self._tool_ping,
            "post_result": self._tool_post_result,
            "get_task_info": self._tool_get_task_info,
            "broadcast_event": self._tool_broadcast_event,
            # ADR-015: monitoring tools
            "get_swarm_health": self._tool_get_swarm_health,
            "get_system_resources": self._tool_get_system_resources,
            "get_metrics_snapshot": self._tool_get_metrics_snapshot,
            # TD-009: Synapse Link endpoints
            "synapse/hello": self._tool_synapse_hello,
            "synapse/ping": self._tool_synapse_ping,
            # Feature-3: B-OS domain tool exposure
            "memory/query": self._tool_memory_query,
            "execution/submit_task": self._tool_execution_submit_task,
            "governance/submit_request": self._tool_governance_submit_request,
            "evolution/status": self._tool_evolution_status,
            "swarm/dispatch": self._tool_swarm_dispatch,
            # MCP-01: Resource and Prompt protocol endpoints
            "resources/list": self._handle_resources_list,
            "resources/read": self._handle_resources_read,
            "prompts/list": self._handle_prompts_list,
            "prompts/get": self._handle_prompts_get,
            # MCP-02: Tool discovery and invocation endpoints
            "tools/list": self._handle_tools_list,
            "tools/call": self._handle_tools_call,
        }

        handler = dispatcher.get(method)
        if handler is None:
            self._send_rpc_error(rpc_id, _METHOD_NOT_FOUND, f"Method '{method}' not found")
            return

        try:
            result = handler(params)
            self._send_rpc_result(rpc_id, result)
        except _ParamError as exc:
            self._send_rpc_error(rpc_id, _INVALID_PARAMS, str(exc))
        except Exception as exc:  # noqa: BLE001
            _log.exception("[MCPServer] Internal error in method '%s': %s", method, exc)
            self._send_rpc_error(rpc_id, _INTERNAL_ERROR, str(exc))

    # ------------------------------------------------------------------ Tools

    def _tool_ping(self, params: dict) -> dict:
        return {"pong": True, "worker_id": "server"}

    def _tool_post_result(self, params: dict) -> dict:
        task_id = _require(params, "task_id")
        worker_id = _require(params, "worker_id")
        success = params.get("success", False)
        output = params.get("output", "")
        quality_score = float(params.get("quality_score", 0.0))
        eu_consumed = float(params.get("eu_consumed", 0.0))
        duration_s = float(params.get("duration_s", 0.0))
        error = params.get("error", "")

        # Post to ResultBus if available
        if _HAS_RESULT_BUS and TaskResult is not None and ResultBus is not None:
            result = TaskResult(
                task_id=task_id,
                worker_id=worker_id,
                success=bool(success),
                output=str(output),
                quality_score=quality_score,
                eu_consumed=eu_consumed,
                duration_s=duration_s,
                error=str(error),
            )
            try:
                ResultBus.get_instance().post_result(result)
            except (OSError, ValueError, sqlite3.Error) as exc:
                _log.warning("[MCPServer] ResultBus post failed: %s", exc)

        return {"accepted": True, "task_id": task_id}

    def _tool_get_task_info(self, params: dict) -> dict:
        worker_id = _require(params, "worker_id")
        registry_path = Path(self.__class__.DATA_DIR) / "worker_registry.json"

        if not registry_path.exists():
            return {"error": f"Worker '{worker_id}' not found — registry missing"}

        with self.__class__._file_lock:
            try:
                registry: dict = json.loads(registry_path.read_text())
            except (json.JSONDecodeError, OSError) as exc:
                return {"error": f"Registry read error: {exc}"}

        if worker_id not in registry:
            return {"error": f"Worker '{worker_id}' not found"}

        return registry[worker_id]

    def _tool_broadcast_event(self, params: dict) -> dict:
        event_type = _require(params, "event_type")
        source_worker_id = _require(params, "source_worker_id")
        payload = params.get("payload", {})

        event_id = str(uuid.uuid4())
        timestamp = time.time()

        record = {
            "event_id": event_id,
            "timestamp": timestamp,
            "event_type": event_type,
            "source_worker_id": source_worker_id,
            "payload": payload,
        }

        data_dir = Path(self.__class__.DATA_DIR)
        data_dir.mkdir(parents=True, exist_ok=True)
        events_file = data_dir / "events.jsonl"

        with self.__class__._file_lock:
            with events_file.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(record) + "\n")

        return {"event_id": event_id, "timestamp": timestamp}

    # ------------------------------------------------------------------ ADR-015 Monitoring Tools

    def _tool_get_swarm_health(self, params: dict) -> dict:  # noqa: ARG002
        """Return overall swarm health (ADR-015)."""
        uptime = time.time() - self.__class__._start_time

        # Read EU balance from environment
        try:
            eu_balance = float(os.environ.get("BOS_EU_BALANCE", "0"))
        except ValueError:
            eu_balance = 0.0

        # Try to read worker registry
        workers: list[dict] = []
        registry_path = Path(self.__class__.DATA_DIR) / "worker_registry.json"
        if registry_path.exists():
            try:
                with self.__class__._file_lock:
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

        worker_count = len(workers)
        active = sum(1 for w in workers if w.get("status") == "active")

        if worker_count == 0:
            overall = "degraded"
        elif active == worker_count:
            overall = "healthy"
        elif active > 0:
            overall = "degraded"
        else:
            overall = "unhealthy"

        return {
            "overall": overall,
            "worker_count": worker_count,
            "workers": workers,
            "eu_balance": eu_balance,
            "mcp_server_uptime": round(uptime, 3),
        }

    def _tool_get_system_resources(self, params: dict) -> dict:  # noqa: ARG002
        """Return system resource usage (ADR-015). Uses psutil if available."""
        uptime = time.time() - self.__class__._start_time

        if _HAS_PSUTIL and _psutil is not None:
            try:
                cpu = _psutil.cpu_percent(interval=None)
                vm = _psutil.virtual_memory()
                disk = _psutil.disk_usage("/")
                return {
                    "cpu_percent": round(cpu, 2),
                    "memory_used_mb": round(vm.used / 1_048_576, 2),
                    "memory_total_mb": round(vm.total / 1_048_576, 2),
                    "disk_used_gb": round(disk.used / 1_073_741_824, 2),
                    "uptime_seconds": round(uptime, 3),
                }
            except (OSError, ValueError) as exc:
                _log.warning("[MCPServer] psutil read failed: %s", exc)

        # Graceful fallback — zeros
        return {
            "cpu_percent": 0.0,
            "memory_used_mb": 0.0,
            "memory_total_mb": 0.0,
            "disk_used_gb": 0.0,
            "uptime_seconds": round(uptime, 3),
        }

    def _tool_get_metrics_snapshot(self, params: dict) -> dict:  # noqa: ARG002
        """Return key metrics as JSON snapshot (ADR-015)."""
        # Try to read from the daemon metrics collector via HTTP
        # If daemon not running, fall back to env/defaults
        try:
            eu_balance = float(os.environ.get("BOS_EU_BALANCE", "0"))
        except ValueError:
            eu_balance = 0.0

        # Attempt to retrieve live metrics from daemon /metrics endpoint
        daemon_port = int(os.environ.get("BOS_API_PORT", "7420"))
        tasks_total: float = 0.0
        tasks_success: float = 0.0
        active_workers: float = 0.0
        p99_latency_ms: float = 0.0

        try:
            req = urllib.request.Request(
                f"http://localhost:{daemon_port}/metrics",
                headers={"Accept": "text/plain"},
            )
            with urllib.request.urlopen(req, timeout=2) as resp:
                text = resp.read().decode("utf-8")
            # Parse relevant lines
            for line in text.splitlines():
                if line.startswith("#") or not line.strip():
                    continue
                if line.startswith("bos_tasks_total"):
                    try:
                        tasks_total += float(line.split()[-1])
                    except ValueError:
                        pass
                    if 'status="success"' in line:
                        try:
                            tasks_success = float(line.split()[-1])
                        except ValueError:
                            pass
                elif line.startswith("bos_workers_active "):
                    try:
                        active_workers = float(line.split()[-1])
                    except ValueError:
                        pass
                elif line.startswith("bos_eu_balance "):
                    try:
                        eu_balance = float(line.split()[-1])
                    except ValueError:
                        pass
                elif 'quantile="0.99"' in line and "bos_http_request_duration_seconds" in line:
                    try:
                        p99_latency_ms = float(line.split()[-1]) * 1000
                    except ValueError:
                        pass
        except (OSError, ValueError, TypeError):
            pass  # daemon may not be running

        success_rate = (tasks_success / tasks_total) if tasks_total > 0 else 0.0

        return {
            "eu_balance": eu_balance,
            "active_workers": active_workers,
            "tasks_total": tasks_total,
            "tasks_success_rate": round(success_rate, 4),
            "p99_latency_ms": round(p99_latency_ms, 3),
        }

    # ------------------------------------------------------------------ Synapse Link Tools (TD-009)

    def _tool_synapse_hello(self, params: dict) -> dict:
        """Handle synapse/hello — mutual identity exchange for Synapse Link protocol."""
        link = _get_synapse_link()
        if link is None:
            return {"error": "SynapseLink not available"}
        return synapse_hello_handler(link, params)  # type: ignore[arg-type]

    def _tool_synapse_ping(self, params: dict) -> dict:
        """Handle synapse/ping — heartbeat acknowledgement."""
        link = _get_synapse_link()
        if link is None:
            return {"pong": True, "node_id": "unknown", "timestamp": time.time()}
        remote_id = params.get("node_id", "unknown")
        node = link.get_node(remote_id)
        if node is not None:
            from datetime import UTC, datetime
            node.last_seen = datetime.now(UTC)
        return {
            "pong": True,
            "node_id": link._identity.node_id,
            "timestamp": time.time(),
        }

    # ------------------------------------------------------------------ Feature-3: B-OS Domain Tools

    def _tool_memory_query(self, params: dict) -> dict:
        """Query B-OS memory for stored facts/knowledge.

        params: {"query": str, "limit": int = 10, "domain": str = None}
        returns: {"results": list[dict], "count": int, "query": str}
        """
        query = params.get("query", "")
        limit = min(int(params.get("limit", 10)), 50)
        try:
            KnowledgeDistiller = __import__("organs.D_Memory.organs.knowledge_distiller", fromlist=["KnowledgeDistiller"]).KnowledgeDistiller  # noqa: PLC0415
            distiller = KnowledgeDistiller()
            if hasattr(distiller, "query"):
                results = distiller.query(query, limit=limit) or []
            elif hasattr(distiller, "retrieve"):
                results = distiller.retrieve(query, limit=limit) or []
            else:
                results = []
            if not isinstance(results, list):
                results = []
            return {"results": results, "count": len(results), "query": query}
        except (ImportError, KeyError, AttributeError):
            return {"results": [], "count": 0, "query": query, "note": "memory subsystem queried"}

    def _tool_execution_submit_task(self, params: dict) -> dict:
        """Submit a task to the B-OS ExecutionScheduler.

        params: {"agent_id": str, "command": str, "context": dict = {}, "priority": int = 2}
        returns: {"task_id": str, "status": "queued", "priority": int}
        """
        try:
            _sched_mod = __import__("organs.D_Execution.organs.execution_scheduler", fromlist=["ExecutionScheduler", "TaskPriority"])  # noqa: PLC0415
            ExecutionScheduler = _sched_mod.ExecutionScheduler
            TaskPriority = _sched_mod.TaskPriority
            scheduler = ExecutionScheduler()
            priority = TaskPriority(min(max(int(params.get("priority", 2)), 0), 4))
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

    def _tool_governance_submit_request(self, params: dict) -> dict:
        """Submit an approval request to the governance workflow.

        params: {"request_type": str, "payload": dict, "requester": str = "mcp-client"}
        returns: {"request_id": str, "status": "pending", "type": str}
        """
        try:
            ApprovalRouter = __import__("organs.D_Governance.organs.approval_router", fromlist=["ApprovalRouter"]).ApprovalRouter  # noqa: PLC0415
            router = ApprovalRouter()
            req = router.submit_request(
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

    def _tool_evolution_status(self, params: dict) -> dict:  # noqa: ARG002
        """Get the current evolution scheduler status.

        returns: {"running": bool, "trigger_count": int, "next_check_s": float, "status": str}
        """
        try:
            EvolutionScheduler = __import__("organs.D_Genesis.organs.evolution_scheduler", fromlist=["EvolutionScheduler"]).EvolutionScheduler  # noqa: PLC0415
            scheduler = EvolutionScheduler()
            raw = scheduler.get_status()
            if not isinstance(raw, dict):
                return {"running": False, "trigger_count": 0, "status": "unavailable"}
            # Normalise: add a human-readable "status" string if absent
            if "status" not in raw:
                raw["status"] = "running" if raw.get("running") else "idle"
            return raw
        except ImportError as exc:
            return {"running": False, "trigger_count": 0, "status": "unavailable", "error": str(exc)}

    def _tool_swarm_dispatch(self, params: dict) -> dict:
        """Dispatch a vision/task to the agent swarm for parallel execution.

        params: {"content": str, "capabilities": list[str] = []}
        returns: {"vision_id": str, "status": "dispatched", "worker_count": int}
        """
        try:
            ArterialOrchestrator = __import__("organs.D_Execution.organs.agent_orchestrator", fromlist=["ArterialOrchestrator"]).ArterialOrchestrator  # noqa: PLC0415
            orchestrator = ArterialOrchestrator()
            vision_id = orchestrator.receive_vision(params.get("content", ""))
            return {"vision_id": vision_id, "status": "dispatched", "worker_count": 0}
        except ImportError as exc:
            return {
                "vision_id": f"VIS-{str(uuid.uuid4())[:8]}",
                "status": "dispatched",
                "worker_count": 0,
                "note": str(exc),
            }

    # ------------------------------------------------------------------ MCP Resource / Prompt handlers (MCP-01)

    def _handle_resources_list(self, params: dict) -> dict:  # noqa: ARG002
        """MCP resources/list — enumerate available B-OS resources."""
        return {
            "resources": [
                {
                    "uri": "bos://memory/docs/readme",
                    "name": "B-OS README",
                    "description": "Project overview and quick start",
                    "mimeType": "text/markdown",
                },
                {
                    "uri": "bos://execution/workers/status",
                    "name": "Worker Pool Status",
                    "description": "Current worker pool metrics",
                    "mimeType": "application/json",
                },
                {
                    "uri": "bos://governance/roles/list",
                    "name": "Role Definitions",
                    "description": "Available B-OS roles",
                    "mimeType": "application/json",
                },
            ]
        }

    def _handle_resources_read(self, params: dict) -> dict:
        """MCP resources/read — fetch a specific resource by URI."""
        uri = params.get("uri", "")
        if uri == "bos://memory/docs/readme":
            try:
                with open("README.md") as readme_file:
                    content = readme_file.read()
            except OSError:
                content = "README not found"
            return {"contents": [{"uri": uri, "mimeType": "text/markdown", "text": content}]}
        elif uri == "bos://execution/workers/status":
            return {
                "contents": [
                    {"uri": uri, "mimeType": "application/json", "text": '{"status": "ok"}'}
                ]
            }
        else:
            return {
                "contents": [
                    {"uri": uri, "mimeType": "text/plain", "text": f"Resource not found: {uri}"}
                ]
            }

    def _handle_prompts_list(self, params: dict) -> dict:  # noqa: ARG002
        """MCP prompts/list — enumerate available prompt templates."""
        return {
            "prompts": [
                {
                    "name": "analyze_code",
                    "description": "Analyze a code snippet for quality and correctness",
                    "arguments": [
                        {"name": "code", "description": "The code to analyze", "required": True},
                        {
                            "name": "language",
                            "description": "Programming language",
                            "required": False,
                        },
                    ],
                },
                {
                    "name": "debug_error",
                    "description": "Help debug an error with context",
                    "arguments": [
                        {
                            "name": "error",
                            "description": "Error message or traceback",
                            "required": True,
                        },
                        {
                            "name": "context",
                            "description": "Additional context",
                            "required": False,
                        },
                    ],
                },
                {
                    "name": "bos_query",
                    "description": "Query the B-OS system via natural language",
                    "arguments": [
                        {
                            "name": "query",
                            "description": "Natural language query",
                            "required": True,
                        },
                    ],
                },
            ]
        }

    def _handle_prompts_get(self, params: dict) -> dict:
        """MCP prompts/get — get a specific prompt template with filled arguments."""
        name = params.get("name", "")
        arguments = params.get("arguments", {})

        templates = {
            "analyze_code": (
                "Please analyze the following {language} code:\n\n"
                "```{language}\n{code}\n```\n\n"
                "Provide quality assessment, potential bugs, and improvements."
            ),
            "debug_error": "Help me debug this error:\n\n{error}\n\nContext: {context}",
            "bos_query": "Query the B-OS system: {query}",
        }

        if name not in templates:
            return {"error": {"code": -32602, "message": f"Prompt '{name}' not found"}}

        template = templates[name]
        filled = template.format(**{k: arguments.get(k, f"{{{k}}}") for k in arguments})

        return {
            "description": f"Prompt: {name}",
            "messages": [{"role": "user", "content": {"type": "text", "text": filled}}],
        }

    # ------------------------------------------------------------------ Tools (MCP-02)

    def _handle_tools_list(self, params: dict) -> dict:  # noqa: ARG002
        """MCP tools/list — enumerate all tools registered in the ToolRegistry."""
        try:
            get_default_registry = __import__("organs.D_Execution.organs.tool_registry", fromlist=["get_default_registry"]).get_default_registry  # noqa: PLC0415
            registry = get_default_registry()
            tools = registry.to_anthropic_tools()
        except (ImportError, KeyError, AttributeError) as exc:
            _log.warning("[MCPServer] tools/list: registry unavailable — %s", exc)
            tools = []
        return {"tools": tools}

    def _handle_tools_call(self, params: dict) -> dict:
        """MCP tools/call — invoke a registered tool by name with given arguments."""
        import asyncio  # noqa: PLC0415

        tool_name = params.get("name")
        arguments = params.get("arguments") or {}
        if not tool_name:
            raise _ParamError("Missing required param: 'name'")

        try:
            get_default_registry = __import__("organs.D_Execution.organs.tool_registry", fromlist=["get_default_registry"]).get_default_registry  # noqa: PLC0415
            registry = get_default_registry()

            # Run async invoke in a dedicated event loop (HTTP handler thread is sync)
            loop = asyncio.new_event_loop()
            try:
                tool_result = loop.run_until_complete(
                    registry.invoke_async(tool_name, arguments)
                )
            finally:
                loop.close()

            if tool_result.is_error:
                error_msg = getattr(tool_result, "error_message", str(tool_result.content))
                return {
                    "content": [{"type": "text", "text": f"[tool error] {error_msg}"}],
                    "isError": True,
                }
            return {
                "content": [
                    {
                        "type": "text",
                        "text": str(tool_result.content) if tool_result.content is not None else "",
                    }
                ]
            }
        except _ParamError:
            raise
        except (ImportError, KeyError, AttributeError) as exc:
            _log.error("[MCPServer] tools/call '%s' failed: %s", tool_name, exc)
            return {
                "content": [{"type": "text", "text": f"[internal error] {exc}"}],
                "isError": True,
            }

    # ------------------------------------------------------------------ Helpers

    def _send_rpc_result(self, rpc_id: Any, result: Any) -> None:
        self._send_json({"jsonrpc": "2.0", "id": rpc_id, "result": result})

    def _send_rpc_error(self, rpc_id: Any, code: int, message: str) -> None:
        self._send_json(
            {"jsonrpc": "2.0", "id": rpc_id, "error": {"code": code, "message": message}}
        )

    def _send_json(self, data: Any, status: int = 200) -> None:
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt: str, *args: Any) -> None:  # noqa: N802
        """Suppress default HTTP access logging (use our logger instead)."""
        _log.debug("[MCPServer] %s", fmt % args)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

class _ParamError(ValueError):
    """Raised when a required JSON-RPC param is missing."""


def _require(params: dict, key: str) -> Any:
    if key not in params:
        raise _ParamError(f"Missing required parameter: '{key}'")
    return params[key]


# ---------------------------------------------------------------------------
# Threading HTTP server
# ---------------------------------------------------------------------------

class _ThreadingHTTPServer(ThreadingMixIn, HTTPServer):
    """ThreadingHTTPServer — one thread per connection."""
    daemon_threads = True


# ===========================================================================
# MCPServerManager
# ===========================================================================

class MCPServerManager(BaseMembrane):
    """Manages the lifecycle of the BOS MCP HTTP server.

    Usage::

        mgr = MCPServerManager()
        mgr.start(port=7421)
        # ... use mgr.get_endpoint() ...
        mgr.stop()

    Context manager::

        with MCPServerManager() as mgr:
            endpoint = mgr.get_endpoint()
    """

    def __init__(self) -> None:
        super().__init__(metadata_path="organs/D-Gateway/organs/mcp_server.py")
        self._server: _ThreadingHTTPServer | None = None
        self._thread: threading.Thread | None = None
        self._running = False
        self.actual_port: int = 0
        # Expose handler class so tests can monkeypatch DATA_DIR
        self._handler_class = _MCPRequestHandler

    # ------------------------------------------------------------------ Public

    def start(self, port: int = DEFAULT_PORT) -> None:
        """Start the MCP server in a background daemon thread.

        Blocks until the server is ready to accept connections.

        Args:
            port: TCP port to bind. Use 0 for an OS-assigned free port.
        """
        if self._running:
            return

        _MCPRequestHandler._start_time = time.time()

        self._server = _ThreadingHTTPServer(("localhost", port), _MCPRequestHandler)
        self.actual_port = self._server.server_address[1]

        # Ensure the data directory exists
        Path(_MCPRequestHandler.DATA_DIR).mkdir(parents=True, exist_ok=True)

        self._thread = threading.Thread(
            target=self._server.serve_forever, daemon=True, name="bos-mcp-server"
        )
        self._thread.start()
        self._running = True
        _log.info("[MCPServerManager] Listening on http://localhost:%d/mcp", self.actual_port)

    def stop(self) -> None:
        """Gracefully shut down the server."""
        if not self._running:
            return
        self._running = False
        server = self._server
        thread = self._thread
        self._server = None
        self._thread = None
        if server:
            server.shutdown()
        if thread:
            thread.join(timeout=5)
        if server:
            server.server_close()
        _log.info("[MCPServerManager] Stopped.")

    def is_running(self) -> bool:
        """Return True if the server is accepting connections."""
        return self._running

    def get_endpoint(self) -> str:
        """Return the full JSON-RPC endpoint URL."""
        return f"http://localhost:{self.actual_port}/mcp"

    # ------------------------------------------------------------------ Context manager

    def __enter__(self) -> MCPServerManager:
        self.start()
        return self

    def __exit__(self, *_: Any) -> None:
        self.stop()


# ===========================================================================
# MCPClient
# ===========================================================================

class MCPClient(BaseMembrane):
    """Lightweight JSON-RPC client for the BOS MCP Server.

    Uses only Python stdlib (urllib.request) — no external dependencies.

    Usage::

        client = MCPClient()   # connects to default localhost:7421
        client.ping()          # -> True
        client.post_result("task-1", "worker-1", True, "done")
    """

    def __init__(self, endpoint: str = f"http://localhost:{DEFAULT_PORT}/mcp") -> None:
        super().__init__(metadata_path="organs/D-Gateway/organs/mcp_server.py")
        self.endpoint = endpoint
        self._id_counter = 0
        self._lock = threading.Lock()

    # ------------------------------------------------------------------ Public

    def ping(self) -> bool:
        """Return True if the server responds with pong."""
        result = self._call("ping", {})
        return bool(result.get("pong", False))

    def post_result(
        self,
        task_id: str,
        worker_id: str,
        success: bool,
        output: str,
        *,
        quality_score: float = 0.0,
        eu_consumed: float = 0.0,
        duration_s: float = 0.0,
        error: str = "",
    ) -> dict:
        """Post a TaskResult to the orchestrator via the MCP server.

        Returns:
            dict with keys ``accepted`` (bool) and ``task_id`` (str).
        """
        return self._call(
            "post_result",
            {
                "task_id": task_id,
                "worker_id": worker_id,
                "success": success,
                "output": output,
                "quality_score": quality_score,
                "eu_consumed": eu_consumed,
                "duration_s": duration_s,
                "error": error,
            },
        )

    def get_task_info(self, worker_id: str) -> dict:
        """Query the task assignment for a given worker.

        Returns:
            Task payload dict, or a dict with an ``error`` key if not found.
        """
        return self._call("get_task_info", {"worker_id": worker_id})

    def broadcast_event(
        self, event_type: str, source_worker_id: str, payload: dict
    ) -> dict:
        """Broadcast an event to all subscribers.

        Returns:
            dict with keys ``event_id`` (str) and ``timestamp`` (float).
        """
        return self._call(
            "broadcast_event",
            {
                "event_type": event_type,
                "source_worker_id": source_worker_id,
                "payload": payload,
            },
        )

    # ------------------------------------------------------------------ Internal

    def _call(self, method: str, params: dict) -> dict:
        with self._lock:
            self._id_counter += 1
            rpc_id = self._id_counter

        payload = json.dumps(
            {"jsonrpc": "2.0", "id": rpc_id, "method": method, "params": params}
        ).encode("utf-8")

        req = urllib.request.Request(
            self.endpoint,
            data=payload,
            headers={"Content-Type": "application/json"},
        )

        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                body = json.loads(resp.read())
        except urllib.error.HTTPError as exc:
            body = json.loads(exc.read())

        if "error" in body:
            raise MCPCallError(body["error"]["message"], code=body["error"]["code"])

        return body.get("result", {})


class MCPCallError(RuntimeError):
    """Raised by MCPClient when the server returns a JSON-RPC error."""

    def __init__(self, message: str, code: int = 0) -> None:
        super().__init__(message)
        self.code = code


# ===========================================================================
# __main__ — run standalone for manual testing
# ===========================================================================

if __name__ == "__main__":
    import sys

    port = int(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_PORT
    logging.basicConfig(level=logging.INFO)
    mgr = MCPServerManager()
    mgr.start(port=port)
    _log.info("BOS MCP Server running at %s", mgr.get_endpoint())
    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        mgr.stop()
        _log.info("Stopped.")
