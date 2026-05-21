from __future__ import annotations

#!/usr/bin/env python3
"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Bos Web Dashboard ≡ Dashboard
# 内涵 ≝ {Bos, Web, Dashboard}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, BosWebDashboard)}
# 功能 ⊢ {Bos_Web, Web_Dashboard, Dashboard_Init}
# =============================================================================

"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: L0
Summary: B-OS Web Dashboard - Real-time visualization of digital twin status.
Authority: bin/bos_cli/AGENTS.md
---

B-OS Web Dashboard - 数字分身状态实时可视化

功能:
- FastAPI Web 应用 + WebSocket 实时推送
- JWT Bearer Token 认证
- 数字分身状态、记忆概览、能量经济、控制面板
- 内联 HTML/CSS/JS 前端，无外部依赖

Usage:
    python bin/bos_web_dashboard.py
    python bin/bos_web_dashboard.py --port 7422
    python bin/bos_web_dashboard.py --daemon-url http://127.0.0.1:7420
"""


import asyncio
import json
import logging
import os
import threading
import time
import uuid
from contextlib import asynccontextmanager
from typing import Any

# ---------------------------------------------------------------------------
# Bootstrap: ensure project root on sys.path
# ---------------------------------------------------------------------------
from bin.bos_daemon.bootstrap import ensure_project_root_on_sys_path

ensure_project_root_on_sys_path()

from datetime import UTC

from nucleus.Z_Spore.interfaces.surface_contract import SurfaceContract

# ---------------------------------------------------------------------------
# FastAPI + WebSocket + HTTP client
# ---------------------------------------------------------------------------

try:
    from fastapi import Depends, FastAPI, HTTPException, WebSocket, WebSocketDisconnect, status
    from fastapi.responses import HTMLResponse, JSONResponse
    from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
except ImportError:
    class _Status:
        HTTP_401_UNAUTHORIZED = 401

    status = _Status()

    class HTTPException(Exception):
        def __init__(self, *, status_code: int, detail: str, headers: dict[str, str] | None = None) -> None:
            super().__init__(detail)
            self.status_code = status_code
            self.detail = detail
            self.headers = headers or {}

    class WebSocketDisconnect(Exception):
        pass

    class WebSocket:
        async def accept(self) -> None:
            return None

        async def receive_text(self) -> str:
            raise WebSocketDisconnect()

        async def send_text(self, _message: str) -> None:
            return None

        async def close(self, code: int = 1000) -> None:  # noqa: ARG002
            return None

    class HTTPAuthorizationCredentials:
        def __init__(self, credentials: str = "") -> None:
            self.credentials = credentials

    class HTTPBearer:
        def __init__(self, auto_error: bool = False) -> None:  # noqa: ARG002
            pass

    def Depends(_dependency: Any) -> Any:
        return None

    class HTMLResponse:
        def __init__(self, content: str, status_code: int = 200) -> None:
            self.status_code = status_code
            self.body = content.encode()

    class JSONResponse:
        def __init__(self, content: Any, status_code: int = 200) -> None:
            self.status_code = status_code
            self.body = json.dumps(content).encode()

    class FastAPI:
        def __init__(self, **kwargs: Any) -> None:  # noqa: ARG002
            pass

        def get(self, _path: str, **kwargs: Any):  # noqa: ARG002
            def _decorator(func: Any) -> Any:
                return func

            return _decorator

        def post(self, _path: str, **kwargs: Any):  # noqa: ARG002
            def _decorator(func: Any) -> Any:
                return func

            return _decorator

        def websocket(self, _path: str, **kwargs: Any):  # noqa: ARG002
            def _decorator(func: Any) -> Any:
                return func

            return _decorator

try:
    import httpx
except ImportError:
    httpx = None  # type: ignore[assignment]

_log = logging.getLogger(__name__)

if httpx is not None:
    _DAEMON_CLIENT_ERRORS = (httpx.HTTPError, OSError, ValueError)
else:
    _DAEMON_CLIENT_ERRORS = (OSError, ValueError)

# ---------------------------------------------------------------------------
# Tool Bundle Imports (lazy, graceful degradation)
# ---------------------------------------------------------------------------

_MailTool: Any = None
_CalendarTool: Any = None
_TasksTool: Any = None
_HoloMemoryAPI: Any = None
_OPTIONAL_TOOL_ERRORS = (AttributeError, ImportError, OSError, RuntimeError, TypeError, ValueError)
_DASHBOARD_SURFACE_ERRORS = (AttributeError, OSError, RuntimeError, TypeError, ValueError)
_WS_SEND_ERRORS = (OSError, RuntimeError, WebSocketDisconnect)


def _get_mail_tool() -> Any:
    global _MailTool
    if _MailTool is None:
        try:
            from organs.D_Gateway.tools.mail_tool import MailTool
            _MailTool = MailTool()
        except _OPTIONAL_TOOL_ERRORS as exc:
            _log.warning("[Dashboard] MailTool unavailable: %s", exc)
            return None
    return _MailTool


def _get_calendar_tool() -> Any:
    global _CalendarTool
    if _CalendarTool is None:
        try:
            from organs.D_Gateway.tools.calendar_tool import CalendarTool
            _CalendarTool = CalendarTool()
            _CalendarTool.initialize()
        except _OPTIONAL_TOOL_ERRORS as exc:
            _log.warning("[Dashboard] CalendarTool unavailable: %s", exc)
            return None
    return _CalendarTool


def _get_tasks_tool() -> Any:
    global _TasksTool
    if _TasksTool is None:
        try:
            from organs.D_Gateway.interfaces.tools.tasks_tool import TasksTool
            _TasksTool = TasksTool()
        except _OPTIONAL_TOOL_ERRORS as exc:
            _log.warning("[Dashboard] TasksTool unavailable: %s", exc)
            return None
    return _TasksTool


def _get_holo_memory() -> Any:
    global _HoloMemoryAPI
    if _HoloMemoryAPI is None:
        try:
            from organs.D_Memory.organs.holo_memory_api import HoloMemoryAPI
            _HoloMemoryAPI = HoloMemoryAPI()
        except _OPTIONAL_TOOL_ERRORS as exc:
            _log.warning("[Dashboard] HoloMemoryAPI unavailable: %s", exc)
            return None
    return _HoloMemoryAPI


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

_DASHBOARD_PORT = int(os.environ.get("BOS_DASHBOARD_PORT", "7422"))
_DASHBOARD_HOST = os.environ.get("BOS_DASHBOARD_HOST", "127.0.0.1")
_DAEMON_URL = os.environ.get("BOS_DAEMON_URL", "http://127.0.0.1:7420")
_JWT_SECRET = os.environ.get("BOS_DASHBOARD_JWT_SECRET", "")
_JWT_ISSUER = os.environ.get("BOS_DASHBOARD_JWT_ISSUER", "sharedbrain-gateway")


def dashboard_surface_contract(
    *,
    session_id: str = "",
    owner_id: str = "",
    metadata: dict[str, Any] | None = None,
) -> SurfaceContract:
    """Return the explicit, non-canonical dashboard ingress binding."""
    return SurfaceContract.dashboard(
        session_id=session_id,
        owner_id=owner_id,
        metadata=metadata,
    )


def _dashboard_approval_metadata(approval: dict[str, Any]) -> list[dict[str, str]]:
    """Return operator-facing metadata rows for a pending approval entry."""
    required_fields = approval.get("required_fields", [])
    normalized_required_fields = [
        field for field in required_fields if isinstance(field, str) and field
    ] if isinstance(required_fields, list) else []

    metadata: list[dict[str, str]] = []
    if isinstance(approval.get("uri"), str) and approval["uri"]:
        metadata.append({"label": "URI", "value": approval["uri"]})
    if isinstance(approval.get("governance_scope"), str) and approval["governance_scope"]:
        metadata.append({"label": "Scope", "value": approval["governance_scope"]})
    if isinstance(approval.get("approval_type"), str) and approval["approval_type"]:
        metadata.append({"label": "Approval", "value": approval["approval_type"]})
    if normalized_required_fields:
        metadata.append(
            {"label": "Required", "value": ", ".join(normalized_required_fields)}
        )
    return metadata


def _normalize_dashboard_approval(approval: dict[str, Any]) -> dict[str, Any]:
    """Normalize pending approval entries for dashboard rendering."""
    normalized = dict(approval)
    required_fields = normalized.get("required_fields", [])
    normalized["required_fields"] = [
        field for field in required_fields if isinstance(field, str) and field
    ] if isinstance(required_fields, list) else []
    normalized["receipt_required"] = "approval_receipt" in normalized["required_fields"]
    normalized["metadata"] = _dashboard_approval_metadata(normalized)
    return normalized


def _read_voice_session_snapshots(
    session_id: str | None = None,
) -> tuple[list[dict[str, Any]], str | None]:
    """Return read-only voice session observability snapshots for dashboard surfaces."""
    try:
        from organs.D_Voice.voice_session_manager import (
            get_voice_session_snapshot,
            list_voice_session_snapshots,
        )
    except ImportError as exc:
        return [], f"Voice session surface unavailable: {exc}"

    try:
        if session_id:
            snapshot = get_voice_session_snapshot(session_id)
            return ([] if snapshot is None else [snapshot], None)
        return (list_voice_session_snapshots(), None)
    except (AttributeError, RuntimeError, TypeError, ValueError) as exc:
        return [], f"Voice session snapshot read failed: {exc}"

# ---------------------------------------------------------------------------
# JWT Authentication
# ---------------------------------------------------------------------------

security = HTTPBearer(auto_error=False)


def _validate_jwt(token: str) -> dict[str, Any]:
    """Validate a JWT token and return the payload.

    Tries PyJWT first, then falls back to a basic decode check.
    """
    try:
        import jwt
    except ImportError:
        # PyJWT not available — do basic JSON parse
        try:
            import base64

            parts = token.split(".")
            if len(parts) != 3:
                raise ValueError("Invalid JWT format")
            # Add padding if needed
            padded = parts[1] + "=" * (4 - len(parts[1]) % 4) if len(parts[1]) % 4 else parts[1]
            payload_bytes = base64.urlsafe_b64decode(padded)
            return json.loads(payload_bytes)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"Cannot validate token: {exc}") from exc

    try:
        if _JWT_SECRET:
            payload = jwt.decode(
                token,
                _JWT_SECRET,
                algorithms=["HS256"],
                issuer=_JWT_ISSUER,
                options={"verify_aud": False},
            )
        else:
            # No secret configured — do unverified decode for development
            payload = jwt.decode(token, options={"verify_signature": False})
        return payload
    except jwt.InvalidTokenError as exc:
        raise ValueError(f"Invalid token: {exc}") from exc
    except _DASHBOARD_SURFACE_ERRORS as exc:
        raise ValueError(f"Invalid token: {exc}") from exc


async def _get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
) -> dict[str, Any]:
    """Dependency: extract and validate JWT from Authorization: Bearer header."""
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing Authorization header",
            headers={"WWW-Authenticate": "Bearer"},
        )
    try:
        payload = _validate_jwt(credentials.credentials)
        return payload
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc


# ---------------------------------------------------------------------------
# Daemon HTTP Client
# ---------------------------------------------------------------------------


class DaemonClient:
    """HTTP client for communicating with the B-OS daemon."""

    def __init__(self, base_url: str = _DAEMON_URL, timeout: float = 5.0) -> None:
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout
        self._lock = threading.RLock()
        self._online: bool = False
        self._latency_ms: float = 0.0

    def _get_client(self) -> Any:
        if httpx is None:
            return None
        return httpx.Client(base_url=self._base_url, timeout=self._timeout)

    def _get_async_client(self) -> Any:
        if httpx is None:
            return None
        return httpx.AsyncClient(base_url=self._base_url, timeout=self._timeout)

    def _safe_json(self, data: Any) -> dict[str, Any]:
        if isinstance(data, dict):
            return data
        return {}

    def preflight(self) -> tuple[bool, float | None]:
        """Quick health check against daemon."""
        client = self._get_client()
        if client is None:
            return False, None
        try:
            t0 = time.monotonic()
            resp = client.get("/health/simple", timeout=2.0)
            latency = (time.monotonic() - t0) * 1000.0
            ok = resp.status_code == 200
            with self._lock:
                self._online = ok
                if ok:
                    self._latency_ms = latency
            return ok, latency if ok else None
        except _DAEMON_CLIENT_ERRORS:
            with self._lock:
                self._online = False
            return False, None
        finally:
            client.close()

    def get_health(self) -> dict[str, Any]:
        """Fetch /health endpoint."""
        client = self._get_client()
        if client is None:
            return {"status": "error", "detail": "httpx not available"}
        try:
            resp = client.get("/health")
            return self._safe_json(resp.json())
        except _DAEMON_CLIENT_ERRORS as exc:
            return {"status": "error", "detail": str(exc)}
        finally:
            client.close()

    def get_metrics_snapshot(self) -> dict[str, Any]:
        """Fetch /bos/metrics_snapshot endpoint."""
        client = self._get_client()
        if client is None:
            return {}
        try:
            resp = client.get("/bos/metrics_snapshot")
            return self._safe_json(resp.json())
        except _DAEMON_CLIENT_ERRORS:
            return {}
        finally:
            client.close()

    def get_pending_approvals(self, limit: int = 20) -> dict[str, Any]:
        """Fetch pending approval proposals via control-plane HTTP surface."""
        client = self._get_client()
        if client is None:
            return {"status": "error", "detail": "httpx not available"}
        try:
            resp = client.get("/approval/pending", params={"limit": limit})
            return self._safe_json(resp.json())
        except _DAEMON_CLIENT_ERRORS as exc:
            return {"status": "error", "detail": str(exc)}
        finally:
            client.close()

    def get_memory_digest(self) -> dict[str, Any]:
        """Fetch memory digest via RPC."""
        return self.rpc_call("bos://memory/fact/digest", {})

    def get_emergency_stop(self) -> dict[str, Any]:
        """Trigger emergency stop via RPC."""
        return self.rpc_call("bos://immunity/emergency_stop", {})

    def get_veto(self, task_id: str | None = None) -> dict[str, Any]:
        """Trigger veto operation via RPC."""
        return self.rpc_call("bos://execution/veto", {"task_id": task_id} if task_id else {})

    def rpc_call(self, uri: str, params: dict | None = None) -> dict[str, Any]:
        """Make a BOS-RPC call to the daemon."""
        client = self._get_client()
        if client is None:
            return {"status": "error", "detail": "httpx not available"}
        try:
            resp = client.post(
                "/bos/rpc",
                json={"uri": uri, "params": params or {}},
                timeout=self._timeout,
            )
            return self._safe_json(resp.json())
        except _DAEMON_CLIENT_ERRORS as exc:
            return {"status": "error", "detail": str(exc)}
        finally:
            client.close()

    def get_online_status(self) -> tuple[bool, float]:
        with self._lock:
            return self._online, self._latency_ms


# Global daemon client
_daemon: DaemonClient = DaemonClient()


# ---------------------------------------------------------------------------
# WebSocket Connection Manager
# ---------------------------------------------------------------------------


class WSConnectionManager:
    """Manages active WebSocket connections and broadcasts."""

    def __init__(self) -> None:
        self._connections: list[WebSocket] = []
        self._lock = threading.Lock()
        self._broadcast_queue: asyncio.Queue[str] = asyncio.Queue()

    def connect(self, websocket: WebSocket) -> str:
        conn_id = str(uuid.uuid4())[:8]
        with self._lock:
            self._connections.append(websocket)
        return conn_id

    def disconnect(self, websocket: WebSocket) -> None:
        with self._lock:
            if websocket in self._connections:
                self._connections.remove(websocket)

    async def broadcast(self, message: str) -> None:
        with self._lock:
            conns = list(self._connections)
        disconnected = []
        for ws in conns:
            try:
                await ws.send_text(message)
            except _WS_SEND_ERRORS:
                disconnected.append(ws)
        for ws in disconnected:
            self.disconnect(ws)

    @property
    def connection_count(self) -> int:
        with self._lock:
            return len(self._connections)


_ws_manager = WSConnectionManager()


# ---------------------------------------------------------------------------
# SSE Reader (background task for WebSocket broadcast)
# ---------------------------------------------------------------------------

_sse_reader_running = False
_sse_reader_task: asyncio.Task[Any] | None = None


async def _read_sse_broadcast() -> None:
    """Read SSE stream from daemon and broadcast events to all WS clients."""
    global _sse_reader_running
    _sse_reader_running = True

    if httpx is None:
        return
    async with httpx.AsyncClient(base_url=_DAEMON_URL, timeout=30.0) as client:
        while _sse_reader_running:
            try:
                async with client.stream("GET", "/events/stream") as resp:
                    async for line in resp.aiter_lines():
                        if not _sse_reader_running:
                            break
                        if line.startswith("data: "):
                            data = line[6:]
                            try:
                                payload = json.loads(data)
                                event = {
                                    "type": "sse_event",
                                    "data": payload,
                                    "ts": time.time(),
                                }
                                await _ws_manager.broadcast(json.dumps(event))
                            except json.JSONDecodeError:
                                pass
            except _DAEMON_CLIENT_ERRORS:
                # Reconnect after delay
                await asyncio.sleep(5.0)


# ---------------------------------------------------------------------------
# State Publisher (periodic status push)
# ---------------------------------------------------------------------------

_publisher_running = False
_publisher_task: asyncio.Task[Any] | None = None
_BACKGROUND_TASK_SHUTDOWN_TIMEOUT_SECONDS = 3.0


async def _publish_state() -> None:
    """Periodically publish system state to all WS clients."""
    global _publisher_running
    _publisher_running = True

    while _publisher_running:
        try:
            health = _daemon.get_health()
            metrics = _daemon.get_metrics_snapshot()
            voice_sessions, voice_surface_error = _read_voice_session_snapshots()

            state = {
                "type": "state_update",
                "data": {
                    "health": health,
                    "metrics": metrics,
                    "voice_sessions": voice_sessions,
                    "voice_session_surface_error": voice_surface_error,
                    "online": _daemon.get_online_status()[0],
                    "ts": time.time(),
                },
            }
            await _ws_manager.broadcast(json.dumps(state))
        except _DAEMON_CLIENT_ERRORS:
            pass
        await asyncio.sleep(3.0)


async def _cancel_background_task(task: asyncio.Task[Any] | None, *, name: str) -> None:
    """Cancel a dashboard background task without hanging shutdown."""
    if task is None or task.done():
        return

    task.cancel()
    try:
        await asyncio.wait_for(
            asyncio.shield(task),
            timeout=_BACKGROUND_TASK_SHUTDOWN_TIMEOUT_SECONDS,
        )
    except TimeoutError:
        _log.warning(
            "[Dashboard] %s shutdown timed out after %.1fs",
            name,
            _BACKGROUND_TASK_SHUTDOWN_TIMEOUT_SECONDS,
        )
    except asyncio.CancelledError:
        pass


# ---------------------------------------------------------------------------
# FastAPI Application
# ---------------------------------------------------------------------------

@asynccontextmanager
async def _lifespan(application: FastAPI):  # noqa: ARG001
    """FastAPI lifespan context for dashboard background tasks."""
    global _publisher_running, _publisher_task, _sse_reader_running, _sse_reader_task

    ok, latency = _daemon.preflight()
    if ok:
        _log.info("Dashboard started. Daemon reachable (latency=%.1fms)", latency)
    else:
        _log.warning("Dashboard started. Daemon unreachable — running in offline mode")

    _sse_reader_task = asyncio.create_task(
        _read_sse_broadcast(),
        name="bos-dashboard-sse-reader",
    )
    _publisher_task = asyncio.create_task(
        _publish_state(),
        name="bos-dashboard-state-publisher",
    )
    try:
        yield
    finally:
        _sse_reader_running = False
        _publisher_running = False
        await _cancel_background_task(_sse_reader_task, name="sse reader")
        await _cancel_background_task(_publisher_task, name="state publisher")
        _sse_reader_task = None
        _publisher_task = None


app = FastAPI(
    title="B-OS Web Dashboard",
    description="Real-time visualization of digital twin status",
    version="1.0.0",
    lifespan=_lifespan,
)

# ---------------------------------------------------------------------------
# HTML Frontend (inline)
# ---------------------------------------------------------------------------

DASHBOARD_HTML = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>B-OS Web Dashboard</title>
    <style>
        :root {
            --bg-primary: #0f1419;
            --bg-secondary: #1a1f25;
            --bg-tertiary: #22272e;
            --border: #2f3336;
            --text-primary: #e7e9ea;
            --text-secondary: #71767b;
            --text-muted: #8b98a5;
            --accent-blue: #1d9bf0;
            --accent-green: #00ba7c;
            --accent-yellow: #f7931a;
            --accent-red: #f4212e;
            --accent-magenta: #7856ff;
            --accent-cyan: #00d4ff;
        }
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: var(--bg-primary);
            color: var(--text-primary);
            min-height: 100vh;
        }
        .header {
            background: var(--bg-secondary);
            padding: 16px 24px;
            border-bottom: 1px solid var(--border);
            display: flex;
            justify-content: space-between;
            align-items: center;
            position: sticky;
            top: 0;
            z-index: 100;
        }
        .header h1 { font-size: 22px; color: var(--accent-blue); font-weight: 700; }
        .header-right { display: flex; align-items: center; gap: 16px; }
        .ws-indicator {
            display: flex; align-items: center; gap: 6px;
            font-size: 12px; color: var(--text-secondary);
        }
        .ws-dot { width: 8px; height: 8px; border-radius: 50%; background: var(--text-muted); }
        .ws-dot.connected { background: var(--accent-green); box-shadow: 0 0 6px var(--accent-green); }
        .ws-dot.disconnected { background: var(--accent-red); }
        .refresh-info { font-size: 12px; color: var(--text-secondary); }
        .container { max-width: 1400px; margin: 0 auto; padding: 24px; }

        /* Stats Grid */
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
            gap: 16px;
            margin-bottom: 24px;
        }
        .stat-card {
            background: var(--bg-secondary);
            border-radius: 12px;
            padding: 20px;
            border: 1px solid var(--border);
            transition: border-color 0.2s;
        }
        .stat-card:hover { border-color: var(--text-muted); }
        .stat-label { font-size: 12px; color: var(--text-secondary); margin-bottom: 8px; text-transform: uppercase; letter-spacing: 0.5px; }
        .stat-value { font-size: 32px; font-weight: 700; }
        .stat-value.green { color: var(--accent-green); }
        .stat-value.yellow { color: var(--accent-yellow); }
        .stat-value.red { color: var(--accent-red); }
        .stat-value.blue { color: var(--accent-blue); }
        .stat-value.cyan { color: var(--accent-cyan); }

        /* Panels */
        .panel {
            background: var(--bg-secondary);
            border-radius: 12px;
            border: 1px solid var(--border);
            margin-bottom: 24px;
        }
        .panel-header {
            padding: 16px 20px;
            border-bottom: 1px solid var(--border);
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .panel-title { font-size: 16px; font-weight: 600; }
        .panel-body { padding: 20px; }

        /* Status badges */
        .badge {
            display: inline-flex; align-items: center; gap: 4px;
            padding: 3px 10px; border-radius: 12px;
            font-size: 11px; font-weight: 600; text-transform: uppercase;
        }
        .badge-healthy { background: rgba(0,186,124,0.15); color: var(--accent-green); }
        .badge-degraded { background: rgba(247,147,26,0.15); color: var(--accent-yellow); }
        .badge-unhealthy { background: rgba(244,33,46,0.15); color: var(--accent-red); }
        .badge-offline { background: rgba(113,118,123,0.15); color: var(--text-secondary); }
        .badge-active { background: rgba(29,155,240,0.15); color: var(--accent-blue); }

        /* Info grid */
        .info-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 12px; }
        .info-row { display: flex; justify-content: space-between; padding: 6px 0; border-bottom: 1px solid var(--border); }
        .info-row:last-child { border-bottom: none; }
        .info-key { color: var(--text-secondary); font-size: 13px; }
        .info-val { color: var(--text-primary); font-size: 13px; font-weight: 500; }

        /* Control Panel */
        .controls { display: flex; gap: 12px; flex-wrap: wrap; }
        .btn {
            padding: 10px 20px;
            border-radius: 8px;
            border: 1px solid var(--border);
            font-size: 13px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.2s;
            background: var(--bg-tertiary);
            color: var(--text-primary);
        }
        .btn:hover { border-color: var(--text-muted); }
        .btn-danger { border-color: var(--accent-red); color: var(--accent-red); background: rgba(244,33,46,0.1); }
        .btn-danger:hover { background: rgba(244,33,46,0.2); border-color: var(--accent-red); }
        .btn-warning { border-color: var(--accent-yellow); color: var(--accent-yellow); background: rgba(247,147,26,0.1); }
        .btn-warning:hover { background: rgba(247,147,26,0.2); }
        .btn:disabled { opacity: 0.5; cursor: not-allowed; }

        /* Log area */
        .log-area {
            background: var(--bg-primary);
            border-radius: 8px;
            padding: 12px;
            max-height: 200px;
            overflow-y: auto;
            font-family: 'SF Mono', 'Fira Code', 'Consolas', monospace;
            font-size: 12px;
        }
        .log-entry { padding: 2px 0; }
        .log-entry.error { color: var(--accent-red); }
        .log-entry.warn { color: var(--accent-yellow); }
        .log-entry.info { color: var(--text-muted); }
        .log-ts { color: var(--text-secondary); margin-right: 8px; }

        /* Economy chart */
        .econ-bar {
            display: flex; align-items: center; gap: 12px;
            padding: 8px 0; border-bottom: 1px solid var(--border);
        }
        .econ-bar:last-child { border-bottom: none; }
        .econ-label { width: 120px; font-size: 13px; color: var(--text-secondary); }
        .econ-bar-track {
            flex: 1; height: 8px; background: var(--bg-tertiary);
            border-radius: 4px; overflow: hidden;
        }
        .econ-bar-fill { height: 100%; border-radius: 4px; transition: width 0.5s ease; }
        .econ-bar-fill.green { background: var(--accent-green); }
        .econ-bar-fill.yellow { background: var(--accent-yellow); }
        .econ-bar-fill.blue { background: var(--accent-blue); }
        .econ-value { width: 80px; text-align: right; font-size: 13px; font-weight: 600; }

        /* Loading */
        .loading { text-align: center; padding: 40px; color: var(--text-secondary); }
        .loading::after {
            content: ''; display: inline-block; width: 20px; height: 20px;
            border: 2px solid var(--border); border-top-color: var(--accent-blue);
            border-radius: 50%; animation: spin 1s linear infinite; vertical-align: middle; margin-left: 8px;
        }
        @keyframes spin { to { transform: rotate(360deg); } }

        /* Auth modal */
        .modal-overlay {
            position: fixed; inset: 0; background: rgba(0,0,0,0.7);
            display: flex; align-items: center; justify-content: center;
            z-index: 1000;
        }
        .modal {
            background: var(--bg-secondary); border-radius: 16px;
            padding: 32px; max-width: 400px; width: 90%;
            border: 1px solid var(--border);
        }
        .modal h2 { margin-bottom: 8px; color: var(--accent-blue); }
        .modal p { color: var(--text-secondary); font-size: 14px; margin-bottom: 20px; }
        .modal input {
            width: 100%; padding: 10px 14px; border-radius: 8px;
            border: 1px solid var(--border); background: var(--bg-primary);
            color: var(--text-primary); font-size: 14px; margin-bottom: 16px;
        }
        .modal input:focus { outline: none; border-color: var(--accent-blue); }
        .modal .btn { width: 100%; text-align: center; }
        .modal-error { color: var(--accent-red); font-size: 12px; margin-bottom: 12px; min-height: 16px; }

        /* Responsive */
        @media (max-width: 768px) {
            .stats-grid { grid-template-columns: repeat(2, 1fr); }
            .container { padding: 16px; }
        }
    </style>
</head>
<body>
    <!-- Auth Modal -->
    <div id="auth-modal" class="modal-overlay">
        <div class="modal">
            <h2>B-OS Dashboard</h2>
            <p>Enter your JWT token to access the dashboard.</p>
            <div id="auth-error" class="modal-error"></div>
            <input type="password" id="token-input" placeholder="Bearer token..." />
            <button class="btn" onclick="submitToken()">Connect</button>
        </div>
    </div>

    <!-- Main Dashboard -->
    <div id="dashboard" style="display:none">
        <div class="header">
            <h1>B-OS Web Dashboard</h1>
            <div class="header-right">
                <div class="ws-indicator">
                    <span class="ws-dot" id="ws-dot"></span>
                    <span id="ws-status">Connecting...</span>
                </div>
                <div class="refresh-info">Updated: <span id="last-update">-</span></div>
            </div>
        </div>

        <div class="container">
            <!-- Stats Cards -->
            <div class="stats-grid">
                <div class="stat-card">
                    <div class="stat-label">System Status</div>
                    <div class="stat-value" id="stat-status">-</div>
                </div>
                <div class="stat-card">
                    <div class="stat-label">EU Balance</div>
                    <div class="stat-value yellow" id="stat-eu">-</div>
                </div>
                <div class="stat-card">
                    <div class="stat-label">Nectar Price</div>
                    <div class="stat-value cyan" id="stat-nectar">-</div>
                </div>
                <div class="stat-card">
                    <div class="stat-label">Workers Active</div>
                    <div class="stat-value blue" id="stat-workers">-</div>
                </div>
                <div class="stat-card">
                    <div class="stat-label">LLM Quota</div>
                    <div class="stat-value" id="stat-llm-quota">-</div>
                </div>
                <div class="stat-card">
                    <div class="stat-label">Memory Facts</div>
                    <div class="stat-value green" id="stat-memory">-</div>
                </div>
                <div class="stat-card">
                    <div class="stat-label">Version</div>
                    <div class="stat-value" id="stat-version" style="font-size:20px">-</div>
                </div>
            </div>

            <!-- System Status Panel -->
            <div class="panel">
                <div class="panel-header">
                    <span class="panel-title">System Components</span>
                </div>
                <div class="panel-body">
                    <div class="info-grid" id="components-grid">
                        <div class="loading" style="padding:20px">Loading...</div>
                    </div>
                </div>
            </div>

            <!-- Economy Panel -->
            <div class="panel">
                <div class="panel-header">
                    <span class="panel-title">Metabolic Economy</span>
                </div>
                <div class="panel-body">
                    <div class="econ-bar">
                        <div class="econ-label">EU Balance</div>
                        <div class="econ-bar-track"><div class="econ-bar-fill green" id="eu-bar" style="width:0%"></div></div>
                        <div class="econ-value" id="eu-val">-</div>
                    </div>
                    <div class="econ-bar">
                        <div class="econ-label">EU Spent (Total)</div>
                        <div class="econ-bar-track"><div class="econ-bar-fill yellow" id="spent-bar" style="width:0%"></div></div>
                        <div class="econ-value" id="spent-val">-</div>
                    </div>
                    <div class="econ-bar">
                        <div class="econ-label">HTTP Requests</div>
                        <div class="econ-bar-track"><div class="econ-bar-fill blue" id="req-bar" style="width:0%"></div></div>
                        <div class="econ-value" id="req-val">-</div>
                    </div>
                </div>
            </div>

            <!-- Voice Session Observability -->
            <div class="panel">
                <div class="panel-header">
                    <span class="panel-title">Voice Sessions</span>
                    <span id="voice-session-summary" style="font-size:12px;color:var(--text-secondary)">Waiting for runtime state...</span>
                </div>
                <div class="panel-body">
                    <div id="voice-sessions-list" class="log-area" style="max-height:260px">
                        <div class="log-entry info">Waiting for voice session state...</div>
                    </div>
                </div>
            </div>

            <!-- Control Panel -->
            <div class="panel">
                <div class="panel-header">
                    <span class="panel-title">Control Panel</span>
                </div>
                <div class="panel-body">
                    <div class="controls">
                        <button class="btn btn-danger" id="btn-emergency" onclick="doEmergencyStop()">
                            Emergency Stop
                        </button>
                        <button class="btn btn-warning" id="btn-veto" onclick="doVeto()">
                            Veto Operation
                        </button>
                    </div>
                    <div id="control-status" style="margin-top:12px; font-size:13px; color:var(--text-secondary)"></div>
                </div>
            </div>

            <!-- Tool Panels: Tabs -->
            <div class="panel">
                <div class="panel-header">
                    <span class="panel-title">Tools</span>
                    <div style="display:flex;gap:8px">
                        <button class="btn" id="tab-mail" onclick="switchToolTab('mail')">Mail</button>
                        <button class="btn" id="tab-calendar" onclick="switchToolTab('calendar')">Calendar</button>
                        <button class="btn" id="tab-tasks" onclick="switchToolTab('tasks')">Tasks</button>
                        <button class="btn" id="tab-memory" onclick="switchToolTab('memory')">Memory</button>
                        <button class="btn" id="tab-approvals" onclick="switchToolTab('approvals')">Approvals</button>
                    </div>
                </div>
                <div class="panel-body">
                    <!-- Mail Tab -->
                    <div id="panel-mail" class="tool-panel" style="display:none">
                        <div style="margin-bottom:12px">
                            <button class="btn" onclick="loadMail()">Refresh</button>
                            <span id="mail-count" style="font-size:12px;color:var(--text-secondary);margin-left:8px"></span>
                        </div>
                        <div id="mail-list" class="log-area" style="max-height:300px">
                            <div class="log-entry info">Loading emails...</div>
                        </div>
                        <div style="margin-top:12px;border-top:1px solid var(--border);padding-top:12px">
                            <div style="margin-bottom:8px;font-weight:600;font-size:13px">Send Email</div>
                            <input type="text" id="mail-to" placeholder="To" style="width:100%;padding:8px;border-radius:6px;border:1px solid var(--border);background:var(--bg-primary);color:var(--text-primary);margin-bottom:6px;font-size:13px">
                            <input type="text" id="mail-subject" placeholder="Subject" style="width:100%;padding:8px;border-radius:6px;border:1px solid var(--border);background:var(--bg-primary);color:var(--text-primary);margin-bottom:6px;font-size:13px">
                            <textarea id="mail-body" placeholder="Body" rows="3" style="width:100%;padding:8px;border-radius:6px;border:1px solid var(--border);background:var(--bg-primary);color:var(--text-primary);margin-bottom:6px;font-size:13px;resize:vertical"></textarea>
                            <button class="btn" onclick="sendMail()">Send</button>
                            <div id="mail-send-status" style="margin-top:6px;font-size:12px;color:var(--text-secondary)"></div>
                        </div>
                    </div>
                    <!-- Calendar Tab -->
                    <div id="panel-calendar" class="tool-panel" style="display:none">
                        <div style="margin-bottom:12px">
                            <input type="date" id="cal-start" style="padding:6px;border-radius:6px;border:1px solid var(--border);background:var(--bg-primary);color:var(--text-primary)">
                            <input type="date" id="cal-end" style="padding:6px;border-radius:6px;border:1px solid var(--border);background:var(--bg-primary);color:var(--text-primary)">
                            <button class="btn" onclick="loadCalendar()">Load Events</button>
                        </div>
                        <div id="cal-list" class="log-area" style="max-height:300px">
                            <div class="log-entry info">Select date range and load events...</div>
                        </div>
                        <div style="margin-top:12px;border-top:1px solid var(--border);padding-top:12px">
                            <div style="margin-bottom:8px;font-weight:600;font-size:13px">New Event</div>
                            <input type="text" id="cal-title" placeholder="Title" style="width:100%;padding:8px;border-radius:6px;border:1px solid var(--border);background:var(--bg-primary);color:var(--text-primary);margin-bottom:6px;font-size:13px">
                            <input type="datetime-local" id="cal-start-dt" style="padding:6px;border-radius:6px;border:1px solid var(--border);background:var(--bg-primary);color:var(--text-primary);margin-bottom:6px;font-size:13px">
                            <input type="datetime-local" id="cal-end-dt" style="padding:6px;border-radius:6px;border:1px solid var(--border);background:var(--bg-primary);color:var(--text-primary);margin-bottom:6px;font-size:13px">
                            <input type="text" id="cal-location" placeholder="Location" style="width:100%;padding:8px;border-radius:6px;border:1px solid var(--border);background:var(--bg-primary);color:var(--text-primary);margin-bottom:6px;font-size:13px">
                            <button class="btn" onclick="createCalendarEvent()">Create Event</button>
                            <div id="cal-status" style="margin-top:6px;font-size:12px;color:var(--text-secondary)"></div>
                        </div>
                    </div>
                    <!-- Tasks Tab -->
                    <div id="panel-tasks" class="tool-panel" style="display:none">
                        <div style="margin-bottom:12px">
                            <input type="text" id="task-filter" placeholder="Filter tasks..." style="padding:8px;border-radius:6px;border:1px solid var(--border);background:var(--bg-primary);color:var(--text-primary);margin-right:8px;font-size:13px">
                            <button class="btn" onclick="loadTasks()">Load Tasks</button>
                            <span id="task-count" style="font-size:12px;color:var(--text-secondary);margin-left:8px"></span>
                        </div>
                        <div id="task-list" class="log-area" style="max-height:300px">
                            <div class="log-entry info">Loading tasks...</div>
                        </div>
                        <div style="margin-top:12px;border-top:1px solid var(--border);padding-top:12px">
                            <div style="margin-bottom:8px;font-weight:600;font-size:13px">New Task</div>
                            <input type="text" id="task-title" placeholder="Title" style="width:100%;padding:8px;border-radius:6px;border:1px solid var(--border);background:var(--bg-primary);color:var(--text-primary);margin-bottom:6px;font-size:13px">
                            <input type="text" id="task-desc" placeholder="Description" style="width:100%;padding:8px;border-radius:6px;border:1px solid var(--border);background:var(--bg-primary);color:var(--text-primary);margin-bottom:6px;font-size:13px">
                            <input type="date" id="task-due" style="padding:6px;border-radius:6px;border:1px solid var(--border);background:var(--bg-primary);color:var(--text-primary);margin-bottom:6px;font-size:13px">
                            <select id="task-priority" style="padding:6px;border-radius:6px;border:1px solid var(--border);background:var(--bg-primary);color:var(--text-primary);margin-bottom:6px;font-size:13px">
                                <option value="none">Priority</option>
                                <option value="p1">P1</option><option value="p2">P2</option><option value="p3">P3</option><option value="p4">P4</option>
                            </select>
                            <button class="btn" onclick="createTask()">Create</button>
                            <div id="task-status" style="margin-top:6px;font-size:12px;color:var(--text-secondary)"></div>
                        </div>
                    </div>
                    <!-- Memory Tab -->
                    <div id="panel-memory" class="tool-panel" style="display:none">
                        <div style="margin-bottom:12px">
                            <button class="btn" onclick="loadMemory()">Load Preferences</button>
                            <input type="text" id="memory-query" placeholder="Search memory..." style="padding:8px;border-radius:6px;border:1px solid var(--border);background:var(--bg-primary);color:var(--text-primary);margin-left:8px;font-size:13px;width:200px">
                            <button class="btn" onclick="searchMemory()">Search</button>
                        </div>
                        <div id="memory-stats" style="margin-bottom:12px;font-size:13px;color:var(--text-secondary)"></div>
                        <div id="memory-content" class="log-area" style="max-height:300px">
                            <div class="log-entry info">Memory data...</div>
                        </div>
                    </div>
                    <!-- Approvals Tab -->
                    <div id="panel-approvals" class="tool-panel" style="display:none">
                        <div style="margin-bottom:12px">
                            <button class="btn" onclick="loadApprovals()">Refresh Queue</button>
                            <span id="approval-count" style="font-size:12px;color:var(--text-secondary);margin-left:8px"></span>
                        </div>
                        <div id="approval-list" class="log-area" style="max-height:400px">
                            <div class="log-entry info">Loading approvals...</div>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Log Panel -->
            <div class="panel">
                <div class="panel-header">
                    <span class="panel-title">Event Log</span>
                    <span id="log-count" style="font-size:12px;color:var(--text-secondary)">0 events</span>
                </div>
                <div class="panel-body">
                    <div class="log-area" id="log-area">
                        <div class="log-entry info">Waiting for events...</div>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <script>
        const API_BASE = '';
        let _token = '';
        let _ws = null;
        let _eventCount = 0;
        const _maxLog = 100;

        function getHeaders() {
            return { 'Authorization': 'Bearer ' + _token };
        }

        async function apiFetch(path, options = {}) {
            const resp = await fetch(API_BASE + path, {
                ...options,
                headers: { ...getHeaders(), ...(options.headers || {}) },
            });
            if (resp.status === 401) {
                document.getElementById('auth-modal').style.display = 'flex';
                document.getElementById('dashboard').style.display = 'none';
                throw new Error('Unauthorized');
            }
            return resp.json();
        }

        async function submitToken() {
            _token = document.getElementById('token-input').value.trim();
            if (!_token) {
                document.getElementById('auth-error').textContent = 'Token required';
                return;
            }
            document.getElementById('auth-error').textContent = '';
            try {
                const health = await apiFetch('/api/status');
                document.getElementById('auth-modal').style.display = 'none';
                document.getElementById('dashboard').style.display = 'block';
                connectWS();
                updateUI(health);
            } catch (e) {
                document.getElementById('auth-error').textContent = 'Invalid token or daemon unreachable';
            }
        }

        document.getElementById('token-input').addEventListener('keydown', e => {
            if (e.key === 'Enter') submitToken();
        });

        function connectWS() {
            const proto = location.protocol === 'https:' ? 'wss:' : 'ws:';
            const wsUrl = proto + '//' + location.host + '/ws';
            _ws = new WebSocket(wsUrl);

            _ws.onopen = () => {
                // Send auth
                _ws.send(JSON.stringify({ type: 'auth', token: _token }));
                document.getElementById('ws-status').textContent = 'Connected';
                document.getElementById('ws-dot').className = 'ws-dot connected';
            };

            _ws.onmessage = (evt) => {
                try {
                    const msg = JSON.parse(evt.data);
                    if (msg.type === 'auth_ok') {
                        addLog('info', 'WebSocket authenticated');
                    } else if (msg.type === 'state_update') {
                        updateUI(msg.data);
                    } else if (msg.type === 'sse_event') {
                        _eventCount++;
                        document.getElementById('log-count').textContent = _eventCount + ' events';
                        const ev = msg.data;
                        addLog(ev.event_type === 'error' ? 'error' : 'info',
                            '[' + ev.event_type + '] ' + JSON.stringify(ev.payload).substring(0, 80));
                    }
                } catch (e) {}
            };

            _ws.onclose = () => {
                document.getElementById('ws-status').textContent = 'Reconnecting...';
                document.getElementById('ws-dot').className = 'ws-dot disconnected';
                setTimeout(connectWS, 3000);
            };

            _ws.onerror = () => {
                document.getElementById('ws-status').textContent = 'WS Error';
            };
        }

        function updateUI(data) {
            const health = data.health || {};
            const metrics = data.metrics || {};

            // Status card
            const statusEl = document.getElementById('stat-status');
            const status = health.status || 'offline';
            statusEl.textContent = status.toUpperCase();
            statusEl.className = 'stat-value ' + (status === 'healthy' ? 'green' : status === 'degraded' ? 'yellow' : 'red');

            // Version
            document.getElementById('stat-version').textContent = health.version || '-';

            // EU
            const eu = metrics.eu || {};
            document.getElementById('stat-eu').textContent = (eu.balance || 0).toFixed(2);
            document.getElementById('eu-val').textContent = (eu.balance || 0).toFixed(2) + ' EU';
            document.getElementById('spent-val').textContent = (eu.spent_total || 0).toFixed(2) + ' EU';

            // Nectar price
            const price = metrics.eu ? (metrics.eu.nectar_price || 1.0) : 1.0;
            document.getElementById('stat-nectar').textContent = price.toFixed(4);

            // Workers
            const workers = metrics.workers || {};
            document.getElementById('stat-workers').textContent = workers.active || 0;

            // LLM Quota
            const llm = health.components && health.components.llm_quota || {};
            const quotaEl = document.getElementById('stat-llm-quota');
            if (llm.status === 'healthy') {
                const models = llm.model_list || [];
                quotaEl.textContent = models.length + ' models';
                quotaEl.className = 'stat-value green';
            } else if (llm.status === 'degraded' || llm.status === 'unavailable') {
                quotaEl.textContent = llm.status;
                quotaEl.className = 'stat-value yellow';
            } else {
                quotaEl.textContent = '-';
                quotaEl.className = 'stat-value';
            }

            // Memory
            document.getElementById('stat-memory').textContent = metrics.memory ? metrics.memory.total_count || 0 : '-';

            // Components
            const comps = health.components || {};
            renderComponents(comps);
            renderVoiceSessions(data.voice_sessions || [], data.voice_session_surface_error || null);

            // Economy bars
            const balance = eu.balance || 0;
            const maxEU = Math.max(balance * 2, 1000);
            document.getElementById('eu-bar').style.width = Math.min((balance / maxEU * 100), 100) + '%';
            const spent = eu.spent_total || 0;
            document.getElementById('spent-bar').style.width = Math.min((spent / maxEU * 100), 100) + '%';

            const http = metrics.http || {};
            const reqTotal = http.requests_total || 0;
            document.getElementById('req-val').textContent = reqTotal.toLocaleString();
            document.getElementById('req-bar').style.width = Math.min((reqTotal % 1000) / 10, 100) + '%';

            // Timestamp
            document.getElementById('last-update').textContent = new Date().toLocaleTimeString();
        }

        function renderComponents(comps) {
            const grid = document.getElementById('components-grid');
            const entries = Object.entries(comps);
            if (!entries.length) {
                grid.innerHTML = '<div class="loading" style="padding:20px">No components</div>';
                return;
            }
            grid.innerHTML = entries.map(([name, info]) => {
                const s = typeof info === 'object' ? (info.status || 'unknown') : info;
                const badgeClass = s === 'healthy' || s === 'ok' ? 'badge-healthy' : s === 'degraded' ? 'badge-degraded' : s === 'unhealthy' || s === 'error' ? 'badge-unhealthy' : 'badge-offline';
                const uptime = typeof info === 'object' ? info.uptime_seconds : null;
                let extra = '';
                if (uptime) {
                    const mins = Math.floor(uptime / 60);
                    const hrs = Math.floor(mins / 60);
                    extra = hrs > 0 ? ` · ${hrs}h ${mins % 60}m` : mins > 0 ? ` · ${mins}m` : '';
                }
                // Show extra detail for quota/model components
                let detailHtml = '';
                if (name === 'llm_quota' && typeof info === 'object') {
                    const models = info.model_list || [];
                    const count = info.available_models || 0;
                    if (count > 0) {
                        detailHtml = `<div style="font-size:11px;color:var(--text-secondary);margin-top:4px">${models.join(' · ')}</div>`;
                    }
                }
                return `<div class="info-row">
                    <span class="info-key">${name}</span>
                    <span><span class="badge ${badgeClass}">${s}</span>${extra}</span>
                </div>${detailHtml}`;
            }).join('');
        }

        function escapeHtml(value) {
            return String(value ?? '').replace(/[&<>"']/g, ch => (
                { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[ch]
            ));
        }

        function renderApprovalMetadata(approval) {
            const metadata = Array.isArray(approval.metadata) ? approval.metadata : [];
            const chips = metadata.map(item => (
                `<span class="badge badge-active">${escapeHtml(item.label)}: ${escapeHtml(item.value)}</span>`
            )).join('');
            const receipt = approval.receipt_required
                ? '<span class="badge badge-degraded">receipt required</span>'
                : '';
            if (!chips && !receipt) return '';
            return `<div style="display:flex;flex-wrap:wrap;gap:6px;margin-top:6px">${chips}${receipt}</div>`;
        }

        function renderVoiceSessions(sessions, surfaceError) {
            const summary = document.getElementById('voice-session-summary');
            const list = document.getElementById('voice-sessions-list');
            if (surfaceError) {
                summary.textContent = 'Surface degraded';
                list.innerHTML = '<div class="log-entry error">' + escapeHtml(surfaceError) + '</div>';
                return;
            }
            if (!sessions.length) {
                summary.textContent = '0 active sessions';
                list.innerHTML = '<div class="log-entry info">No active voice sessions.</div>';
                return;
            }

            summary.textContent = sessions.length + ' active session' + (sessions.length === 1 ? '' : 's');
            list.innerHTML = sessions.map(session => {
                const lastHandoff = session.last_handoff || {};
                const execution = lastHandoff.execution || {};
                const executionState = execution.state || (lastHandoff.error ? 'error' : 'pending');
                const badgeClass =
                    executionState === 'completed' ? 'badge-healthy' :
                    executionState === 'running' ? 'badge-degraded' :
                    executionState === 'failed' || executionState === 'error' ? 'badge-unhealthy' :
                    'badge-offline';
                const taskId = lastHandoff.task_id || '-';
                const workerId = execution.worker_id || '-';
                const queueDepth = Number(session.queue_depth || 0);
                const subscriptions = Number(session.result_subscription_count || 0);
                const state = session.state || 'unknown';
                const continuity = session.continuity_context || {};
                const particleId = session.last_particle_id || '-';
                const controlPlane = continuity.control_plane || '-';
                const deviceId = continuity.device_id || '-';
                return `
                    <div class="info-row">
                        <span class="info-key">${escapeHtml(session.session_id || '-')}</span>
                        <span><span class="badge ${badgeClass}">${escapeHtml(executionState)}</span></span>
                    </div>
                    <div class="info-row">
                        <span class="info-key">state / queue</span>
                        <span>${escapeHtml(state)} · q=${queueDepth} · sub=${subscriptions}</span>
                    </div>
                    <div class="info-row">
                        <span class="info-key">task / worker</span>
                        <span>${escapeHtml(taskId)} · ${escapeHtml(workerId)}</span>
                    </div>
                    <div class="info-row">
                        <span class="info-key">particle / continuity</span>
                        <span>${escapeHtml(particleId)} · ${escapeHtml(controlPlane)} · ${escapeHtml(deviceId)}</span>
                    </div>
                `;
            }).join('');
        }

        function addLog(level, msg) {
            const area = document.getElementById('log-area');
            const ts = new Date().toLocaleTimeString();
            const entry = document.createElement('div');
            entry.className = 'log-entry ' + level;
            entry.innerHTML = '<span class="log-ts">' + ts + '</span>' + msg;
            area.appendChild(entry);
            // Trim
            while (area.children.length > _maxLog) {
                area.removeChild(area.firstChild);
            }
            area.scrollTop = area.scrollHeight;
        }

        async function doEmergencyStop() {
            const btn = document.getElementById('btn-emergency');
            btn.disabled = true;
            document.getElementById('control-status').textContent = 'Triggering emergency stop...';
            addLog('warn', 'Emergency stop triggered');
            try {
                const r = await apiFetch('/api/control/emergency_stop', { method: 'POST' });
                document.getElementById('control-status').textContent = 'Result: ' + JSON.stringify(r);
                addLog(r.status === 'success' ? 'info' : 'error', 'Emergency stop response: ' + JSON.stringify(r).substring(0, 100));
            } catch (e) {
                document.getElementById('control-status').textContent = 'Error: ' + e.message;
            }
            btn.disabled = false;
        }

        async function doVeto() {
            const btn = document.getElementById('btn-veto');
            btn.disabled = true;
            document.getElementById('control-status').textContent = 'Triggering veto...';
            addLog('warn', 'Veto operation triggered');
            try {
                const r = await apiFetch('/api/control/veto', { method: 'POST' });
                document.getElementById('control-status').textContent = 'Result: ' + JSON.stringify(r);
                addLog(r.status === 'success' ? 'info' : 'error', 'Veto response: ' + JSON.stringify(r).substring(0, 100));
            } catch (e) {
                document.getElementById('control-status').textContent = 'Error: ' + e.message;
            }
            btn.disabled = false;
        }

        // ---- Tool Panel Tab Management ----
        let _activeTab = 'mail';

        function switchToolTab(tab) {
            document.querySelectorAll('.tool-panel').forEach(p => p.style.display = 'none');
            const el = document.getElementById('panel-' + tab);
            if (el) el.style.display = 'block';
            _activeTab = tab;
            // Lazy-load data on first tab switch
            if (tab === 'mail') loadMail();
            else if (tab === 'calendar') loadCalendar();
            else if (tab === 'tasks') loadTasks();
            else if (tab === 'memory') loadMemory();
            else if (tab === 'approvals') loadApprovals();
        }

        // ---- Mail ----
        async function loadMail() {
            const el = document.getElementById('mail-list');
            el.innerHTML = '<div class="loading" style="padding:20px">Loading...</div>';
            try {
                const r = await apiFetch('/api/mail?limit=20');
                const emails = r.emails || [];
                document.getElementById('mail-count').textContent = emails.length + ' emails';
                if (!emails.length) {
                    el.innerHTML = '<div class="log-entry info">No emails found</div>';
                    return;
                }
                el.innerHTML = emails.map(e => `<div class="log-entry info" style="padding:8px 0;border-bottom:1px solid var(--border)">
                    <strong>${e.subject || '(no subject)'}</strong> from ${e.from || '?'} <span style="color:var(--text-secondary)">${e.date || ''}</span>
                    <div style="font-size:12px;color:var(--text-secondary);margin-top:2px">${e.snippet || ''}</div>
                </div>`).join('');
            } catch (e) {
                el.innerHTML = '<div class="log-entry error">Error: ' + e.message + '</div>';
            }
        }

        async function sendMail() {
            const to = document.getElementById('mail-to').value.trim();
            const subject = document.getElementById('mail-subject').value.trim();
            const body = document.getElementById('mail-body').value.trim();
            const status = document.getElementById('mail-send-status');
            if (!to || !subject) { status.textContent = 'To and Subject required'; return; }
            status.textContent = 'Sending...';
            try {
                const r = await apiFetch('/api/mail/send?to=' + encodeURIComponent(to) + '&subject=' + encodeURIComponent(subject) + '&body=' + encodeURIComponent(body), { method: 'POST' });
                status.textContent = r.success ? 'Email sent!' : 'Error: ' + (r.error || JSON.stringify(r));
            } catch (e) {
                status.textContent = 'Error: ' + e.message;
            }
        }

        // ---- Calendar ----
        async function loadCalendar() {
            const el = document.getElementById('cal-list');
            el.innerHTML = '<div class="loading" style="padding:20px">Loading...</div>';
            const start = document.getElementById('cal-start').value;
            const end = document.getElementById('cal-end').value;
            let url = '/api/calendar';
            const params = [];
            if (start) params.push('start_date=' + start);
            if (end) params.push('end_date=' + end);
            if (params.length) url += '?' + params.join('&');
            try {
                const r = await apiFetch(url);
                const events = r.events || [];
                if (!events.length) {
                    el.innerHTML = '<div class="log-entry info">No events found</div>';
                    return;
                }
                el.innerHTML = events.map(e => `<div class="log-entry info" style="padding:8px 0;border-bottom:1px solid var(--border)">
                    <strong>${e.title || '(no title)'}</strong>
                    <span style="color:var(--text-secondary)">${e.start || ''} → ${e.end || ''}</span>
                    <div style="font-size:12px;color:var(--text-secondary);margin-top:2px">${e.location || ''}</div>
                </div>`).join('');
            } catch (e) {
                el.innerHTML = '<div class="log-entry error">Error: ' + e.message + '</div>';
            }
        }

        async function createCalendarEvent() {
            const title = document.getElementById('cal-title').value.trim();
            const start = document.getElementById('cal-start-dt').value;
            const end = document.getElementById('cal-end-dt').value;
            const location = document.getElementById('cal-location').value.trim();
            const status = document.getElementById('cal-status');
            if (!title || !start || !end) { status.textContent = 'Title, start, and end required'; return; }
            status.textContent = 'Creating...';
            try {
                const params = new URLSearchParams({ title, start, end, location });
                const r = await apiFetch('/api/calendar/event?' + params.toString(), { method: 'POST' });
                status.textContent = r.success ? 'Event created!' : 'Error: ' + (r.error || JSON.stringify(r));
                if (r.success) { document.getElementById('cal-title').value = ''; loadCalendar(); }
            } catch (e) {
                status.textContent = 'Error: ' + e.message;
            }
        }

        // ---- Tasks ----
        async function loadTasks() {
            const el = document.getElementById('task-list');
            el.innerHTML = '<div class="loading" style="padding:20px">Loading...</div>';
            const filter = document.getElementById('task-filter').value.trim();
            let url = '/api/tasks';
            if (filter) url += '?filter=' + encodeURIComponent(filter);
            try {
                const r = await apiFetch(url);
                const tasks = r.data || [];
                document.getElementById('task-count').textContent = (r.count || 0) + ' tasks';
                if (!tasks.length) {
                    el.innerHTML = '<div class="log-entry info">No tasks found</div>';
                    return;
                }
                el.innerHTML = tasks.map(t => `<div class="log-entry info" style="padding:8px 0;border-bottom:1px solid var(--border)">
                    <strong>${t.title || '(no title)'}</strong>
                    <span class="badge badge-${t.status === 'completed' ? 'healthy' : t.priority === 'p1' ? 'unhealthy' : 'active'}" style="margin-left:8px">${t.priority || 'none'}</span>
                    <span style="color:var(--text-secondary);margin-left:8px">${t.status || ''}</span>
                    <div style="font-size:12px;color:var(--text-secondary);margin-top:2px">${t.due_date || ''} · ${t.source || ''}</div>
                </div>`).join('');
            } catch (e) {
                el.innerHTML = '<div class="log-entry error">Error: ' + e.message + '</div>';
            }
        }

        async function createTask() {
            const title = document.getElementById('task-title').value.trim();
            const description = document.getElementById('task-desc').value.trim();
            const dueDate = document.getElementById('task-due').value;
            const priority = document.getElementById('task-priority').value;
            const status = document.getElementById('task-status');
            if (!title) { status.textContent = 'Title required'; return; }
            status.textContent = 'Creating...';
            try {
                const params = new URLSearchParams({ title, description, priority });
                if (dueDate) params.append('due_date', dueDate);
                const r = await apiFetch('/api/tasks?' + params.toString(), { method: 'POST' });
                status.textContent = r.success ? 'Task created!' : 'Error: ' + (r.error || JSON.stringify(r));
                if (r.success) { document.getElementById('task-title').value = ''; loadTasks(); }
            } catch (e) {
                status.textContent = 'Error: ' + e.message;
            }
        }

        // ---- Memory ----
        async function loadMemory() {
            const el = document.getElementById('memory-content');
            const stats = document.getElementById('memory-stats');
            el.innerHTML = '<div class="loading" style="padding:20px">Loading...</div>';
            try {
                const r = await apiFetch('/api/memory/preferences');
                if (r.stats) {
                    const s = r.stats;
                    stats.textContent = `Hot: ${s.hot_count || 0} · Warm: ${s.warm_count || 0} · Cold: ${s.cold_count || 0} · Total: ${s.total_count || 0}`;
                }
                const prefs = r.preferences;
                el.innerHTML = prefs ? '<pre style="white-space:pre-wrap;font-size:12px">' + JSON.stringify(prefs, null, 2) + '</pre>' : '<div class="log-entry info">No preferences stored</div>';
            } catch (e) {
                el.innerHTML = '<div class="log-entry error">Error: ' + e.message + '</div>';
            }
        }

        async function searchMemory() {
            const el = document.getElementById('memory-content');
            const query = document.getElementById('memory-query').value.trim();
            if (!query) { el.innerHTML = '<div class="log-entry warn">Enter a search query</div>'; return; }
            el.innerHTML = '<div class="loading" style="padding:20px">Searching...</div>';
            try {
                const r = await apiFetch('/api/memory/relationships?query=' + encodeURIComponent(query) + '&limit=20');
                const hits = r.relationships || [];
                if (!hits.length) { el.innerHTML = '<div class="log-entry info">No results for "' + query + '"</div>'; return; }
                el.innerHTML = hits.map(h => `<div class="log-entry info" style="padding:6px 0;border-bottom:1px solid var(--border)">
                    <span class="badge badge-active" style="margin-right:6px">${h.tier || '?'}</span>
                    <strong>${h.key || h.subject || ''}</strong>: ${h.value || h.object || ''}
                </div>`).join('');
            } catch (e) {
                el.innerHTML = '<div class="log-entry error">Error: ' + e.message + '</div>';
            }
        }

        // ---- Approvals ----
        async function loadApprovals() {
            const el = document.getElementById('approval-list');
            el.innerHTML = '<div class="loading" style="padding:20px">Loading...</div>';
            try {
                const r = await apiFetch('/api/control/approvals');
                if (r.status === 'error') {
                    document.getElementById('approval-count').textContent = 'unavailable';
                    el.innerHTML = '<div class="log-entry error">' + escapeHtml(r.detail || 'Pending approval surface unavailable') + '</div>';
                    return;
                }
                const approvals = Array.isArray(r.approvals) ? r.approvals : [];
                document.getElementById('approval-count').textContent = approvals.length + ' pending';
                if (!approvals.length) {
                    el.innerHTML = '<div class="log-entry info">No pending approvals</div>';
                    return;
                }
                el.innerHTML = approvals.map(a => `<div class="log-entry info" style="padding:8px 0;border-bottom:1px solid var(--border)">
                    <strong>${escapeHtml(a.summary || a.work_id || 'Approval')}</strong>
                    <div style="font-size:12px;color:var(--text-secondary);margin-top:2px">Requested by: ${escapeHtml(a.requested_by || '?')} · Created: ${escapeHtml(a.created_at || '')}</div>
                    ${renderApprovalMetadata(a)}
                </div>`).join('');
            } catch (e) {
                el.innerHTML = '<div class="log-entry error">Error: ' + e.message + '</div>';
            }
        }

        // Start with modal
        document.getElementById('token-input').focus();
    </script>
</body>
</html>
"""


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.get("/", response_class=HTMLResponse)
async def dashboard_home() -> HTMLResponse:
    """Serve the dashboard HTML page."""
    return HTMLResponse(content=DASHBOARD_HTML)


@app.get("/api/status")
async def api_status(_user: dict = Depends(_get_current_user)) -> JSONResponse:
    """Get digital twin status from daemon health endpoint."""
    health = _daemon.get_health()
    online, latency = _daemon.get_online_status()
    return JSONResponse(
        content={
            "status": "success",
            "health": health,
            "online": online,
            "latency_ms": latency,
        }
    )


@app.get("/api/memory")
async def api_memory(_user: dict = Depends(_get_current_user)) -> JSONResponse:
    """Get memory overview from daemon."""
    digest = _daemon.get_memory_digest()
    return JSONResponse(
        content={
            "status": "success",
            "data": digest,
        }
    )


@app.get("/api/economy")
async def api_economy(_user: dict = Depends(_get_current_user)) -> JSONResponse:
    """Get energy economy data from daemon."""
    metrics = _daemon.get_metrics_snapshot()
    eu_data = metrics.get("eu", {})
    return JSONResponse(
        content={
            "status": "success",
            "data": {
                "balance": eu_data.get("balance", 0),
                "spent_total": eu_data.get("spent_total", 0),
                "nectar_price": eu_data.get("nectar_price", 1.0),
                "budget_remaining": eu_data.get("budget_remaining", 0),
            },
        }
    )


@app.post("/api/control/emergency_stop")
async def api_emergency_stop(_user: dict = Depends(_get_current_user)) -> JSONResponse:
    """Trigger emergency stop — kills all running tasks."""
    result = _daemon.get_emergency_stop()
    return JSONResponse(content=result)


@app.post("/api/control/veto")
async def api_veto(
    _user: dict = Depends(_get_current_user),
    task_id: str | None = None,
) -> JSONResponse:
    """Veto an operation or pending task."""
    result = _daemon.get_veto(task_id)
    return JSONResponse(content=result)


# ---------------------------------------------------------------------------
# Mail Tool Endpoints
# ---------------------------------------------------------------------------


@app.get("/api/mail")
async def api_mail_list(
    _user: dict = Depends(_get_current_user),
    folder: str = "INBOX",
    limit: int = 10,
    unread_only: bool = False,
) -> JSONResponse:
    """Get email summaries from mailbox."""
    tool = _get_mail_tool()
    if tool is None:
        return JSONResponse(
            status_code=503,
            content={"status": "error", "detail": "MailTool not configured"},
        )

    def _fetch() -> dict:
        try:
            return tool.fetch_emails(folder=folder, limit=limit, unread_only=unread_only)
        except _DASHBOARD_SURFACE_ERRORS as exc:
            return {"error": str(exc)}

    emails = await asyncio.to_thread(_fetch)
    if isinstance(emails, dict) and "error" in emails:
        return JSONResponse(
            status_code=500,
            content={"status": "error", "detail": emails["error"]},
        )
    return JSONResponse(content={"status": "success", "emails": emails, "folder": folder, "count": len(emails)})


@app.post("/api/mail/send")
async def api_mail_send(
    _user: dict = Depends(_get_current_user),
    to: str = "",
    subject: str = "",
    body: str = "",
    cc: str = "",
) -> JSONResponse:
    """Send an email."""
    tool = _get_mail_tool()
    if tool is None:
        return JSONResponse(
            status_code=503,
            content={"status": "error", "detail": "MailTool not configured"},
        )

    def _send() -> dict:
        try:
            return tool.send_email(to=to, subject=subject, body=body, cc=cc)
        except _DASHBOARD_SURFACE_ERRORS as exc:
            return {"success": False, "error": str(exc)}

    result = await asyncio.to_thread(_send)
    return JSONResponse(content={"status": "success" if result.get("success") else "error", **result})


# ---------------------------------------------------------------------------
# Calendar Tool Endpoints
# ---------------------------------------------------------------------------


@app.get("/api/calendar")
async def api_calendar_list(
    _user: dict = Depends(_get_current_user),
    start_date: str | None = None,
    end_date: str | None = None,
) -> JSONResponse:
    """Get calendar events. Defaults to next 7 days if dates not specified."""
    tool = _get_calendar_tool()
    if tool is None:
        return JSONResponse(
            status_code=503,
            content={"status": "error", "detail": "CalendarTool not configured"},
        )

    from datetime import datetime, timedelta

    if not start_date:
        start_date = datetime.now(UTC).isoformat()
    if not end_date:
        end_date = (datetime.now(UTC) + timedelta(days=7)).isoformat()

    try:
        from organs.D_Gateway.tools.calendar_tool import tool_calendar_get_events
        result = await asyncio.to_thread(
            tool_calendar_get_events,
            {"start_date": start_date, "end_date": end_date},
            None,
        )
        return JSONResponse(content={"status": "success", **result})
    except _OPTIONAL_TOOL_ERRORS as exc:
        return JSONResponse(
            status_code=500,
            content={"status": "error", "detail": str(exc)},
        )


@app.post("/api/calendar/event")
async def api_calendar_create(
    _user: dict = Depends(_get_current_user),
    title: str = "",
    start: str = "",
    end: str = "",
    description: str = "",
    location: str = "",
    attendees: str = "",
) -> JSONResponse:
    """Create a calendar event."""
    try:
        from organs.D_Gateway.tools.calendar_tool import tool_calendar_create_event
        params: dict[str, Any] = {
            "title": title or "Untitled Event",
            "start": start,
            "end": end,
            "description": description,
            "location": location,
        }
        if attendees:
            params["attendees"] = [a.strip() for a in attendees.split(",") if a.strip()]
        result = await asyncio.to_thread(tool_calendar_create_event, params, None)
        return JSONResponse(content={"status": "success", **result})
    except _OPTIONAL_TOOL_ERRORS as exc:
        return JSONResponse(
            status_code=500,
            content={"status": "error", "detail": str(exc)},
        )


# ---------------------------------------------------------------------------
# Tasks Tool Endpoints
# ---------------------------------------------------------------------------


@app.get("/api/tasks")
async def api_tasks_list(
    _user: dict = Depends(_get_current_user),
    filter: str | None = None,
    source: str = "todoist",
) -> JSONResponse:
    """Get task list from configured task source."""
    tool = _get_tasks_tool()
    if tool is None:
        return JSONResponse(
            status_code=503,
            content={"status": "error", "detail": "TasksTool not configured"},
        )

    def _list() -> dict:
        try:
            from organs.D_Gateway.interfaces.tools.tasks_tool import ToolRequest as _TR
            tr = _TR(tool_name="tasks", action="list", params={"filter": filter}, context={})
            result = tool.execute(tr)
            return {"success": result.success, "data": result.data, "count": len(result.data) if result.data else 0}
        except _OPTIONAL_TOOL_ERRORS as exc:
            return {"success": False, "error": str(exc)}

    result = await asyncio.to_thread(_list)
    return JSONResponse(content={"status": "success", **result})


@app.post("/api/tasks")
async def api_tasks_create(
    _user: dict = Depends(_get_current_user),
    title: str = "",
    description: str = "",
    due_date: str | None = None,
    priority: str = "none",
    source: str = "todoist",
) -> JSONResponse:
    """Create a new task."""
    tool = _get_tasks_tool()
    if tool is None:
        return JSONResponse(
            status_code=503,
            content={"status": "error", "detail": "TasksTool not configured"},
        )

    def _create() -> dict:
        try:
            from organs.D_Gateway.interfaces.tools.tasks_tool import ToolRequest as _TR
            tr = _TR(
                tool_name="tasks", action="create",
                params={"title": title, "description": description, "due_date": due_date, "priority": priority},
                context={},
            )
            result = tool.execute(tr)
            return {"success": result.success, "data": result.data, "error": result.error}
        except _OPTIONAL_TOOL_ERRORS as exc:
            return {"success": False, "error": str(exc)}

    result = await asyncio.to_thread(_create)
    return JSONResponse(content={"status": "success", **result})


# ---------------------------------------------------------------------------
# Personal Memory Endpoints
# ---------------------------------------------------------------------------


@app.get("/api/memory/preferences")
async def api_memory_preferences(
    _user: dict = Depends(_get_current_user),
) -> JSONResponse:
    """Get user preference data from personal memory."""
    memory = _get_holo_memory()
    if memory is None:
        return JSONResponse(
            status_code=503,
            content={"status": "error", "detail": "HoloMemoryAPI not configured"},
        )

    def _fetch() -> dict:
        try:
            prefs = memory.recall("user:preferences")
            stats = memory.get_stats()
            return {"preferences": prefs, "stats": stats}
        except _DASHBOARD_SURFACE_ERRORS as exc:
            return {"error": str(exc)}

    result = await asyncio.to_thread(_fetch)
    if "error" in result:
        return JSONResponse(
            status_code=500,
            content={"status": "error", "detail": result["error"]},
        )
    return JSONResponse(content={"status": "success", **result})


@app.get("/api/memory/relationships")
async def api_memory_relationships(
    _user: dict = Depends(_get_current_user),
    query: str = "",
    limit: int = 20,
) -> JSONResponse:
    """Get relationship graph data from personal memory."""
    memory = _get_holo_memory()
    if memory is None:
        return JSONResponse(
            status_code=503,
            content={"status": "error", "detail": "HoloMemoryAPI not configured"},
        )

    def _search() -> dict:
        try:
            hits = memory.search(query=query, limit=limit) if query else []
            return {"relationships": hits, "count": len(hits)}
        except _DASHBOARD_SURFACE_ERRORS as exc:
            return {"error": str(exc)}

    result = await asyncio.to_thread(_search)
    if "error" in result:
        return JSONResponse(
            status_code=500,
            content={"status": "error", "detail": result["error"]},
        )
    return JSONResponse(content={"status": "success", **result})


# ---------------------------------------------------------------------------
# User Control / Approval Queue Endpoints
# ---------------------------------------------------------------------------


@app.get("/api/voice/sessions")
async def api_voice_sessions(
    _user: dict = Depends(_get_current_user),
    session_id: str | None = None,
) -> JSONResponse:
    """Expose read-only voice session observability for dashboard operators."""
    sessions, error = await asyncio.to_thread(_read_voice_session_snapshots, session_id)
    if error is not None:
        return JSONResponse(
            status_code=503,
            content={"status": "error", "detail": error},
        )

    surface = dashboard_surface_contract(
        session_id=session_id or "voice-session-observability",
        metadata={
            "resource": "voice_sessions",
            "query_scope": "single" if session_id else "all",
        },
    )
    return JSONResponse(
        content={
            "status": "success",
            "surface": surface.to_dict(),
            "sessions": sessions,
            "count": len(sessions),
        }
    )


@app.get("/api/control/approvals")
async def api_control_approvals(
    _user: dict = Depends(_get_current_user),
) -> JSONResponse:
    """Get pending approval proposals from the control plane."""
    result = _daemon.get_pending_approvals()
    if result.get("status") == "error":
        detail = result.get("detail", "Pending approval surface unavailable")
        return JSONResponse(
            status_code=503,
            content={"status": "error", "detail": detail},
        )
    approvals = result.get("data", {}).get("approvals", result.get("approvals", []))
    if not isinstance(approvals, list):
        approvals = []
    approvals = [
        _normalize_dashboard_approval(approval)
        for approval in approvals
        if isinstance(approval, dict)
    ]
    return JSONResponse(content={"status": "success", "approvals": approvals, "count": len(approvals)})


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket) -> None:
    """WebSocket endpoint for real-time state updates."""
    await websocket.accept()
    conn_id = _ws_manager.connect(websocket)

    try:
        # Wait for auth message
        try:
            auth_msg = await asyncio.wait_for(websocket.receive_text(), timeout=10.0)
            auth_data = json.loads(auth_msg)
            token = auth_data.get("token", "")
            try:
                _validate_jwt(token)
                await websocket.send_text(json.dumps({"type": "auth_ok", "conn_id": conn_id}))
            except ValueError:
                await websocket.send_text(json.dumps({"type": "auth_error", "message": "Invalid token"}))
                await websocket.close(code=4001)
                return
        except TimeoutError:
            await websocket.close(code=4002, reason="Auth timeout")
            return

        # Send initial state
        health = _daemon.get_health()
        metrics = _daemon.get_metrics_snapshot()
        voice_sessions, voice_surface_error = _read_voice_session_snapshots()
        await websocket.send_text(
            json.dumps(
                {
                    "type": "state_update",
                    "data": {
                        "health": health,
                        "metrics": metrics,
                        "voice_sessions": voice_sessions,
                        "voice_session_surface_error": voice_surface_error,
                    },
                }
            )
        )

        # Keep connection alive and handle ping/pong
        while True:
            try:
                msg = await asyncio.wait_for(websocket.receive_text(), timeout=30.0)
                data = json.loads(msg)
                if data.get("type") == "ping":
                    await websocket.send_text(json.dumps({"type": "pong", "ts": time.time()}))
            except TimeoutError:
                # Send heartbeat
                await websocket.send_text(json.dumps({"type": "heartbeat", "ts": time.time()}))
    except WebSocketDisconnect:
        pass
    except (json.JSONDecodeError, OSError, RuntimeError, ValueError):
        pass
    finally:
        _ws_manager.disconnect(websocket)

# ---------------------------------------------------------------------------
# Entry Point
# ---------------------------------------------------------------------------

def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="B-OS Web Dashboard")
    parser.add_argument("--host", default=_DASHBOARD_HOST, help="Host to bind")
    parser.add_argument("--port", type=int, default=_DASHBOARD_PORT, help="Port to bind")
    parser.add_argument("--daemon-url", default=_DAEMON_URL, help="B-OS Daemon URL")
    parser.add_argument("--jwt-secret", default=_JWT_SECRET, help="JWT secret for validation")
    parser.add_argument("--reload", action="store_true", help="Enable auto-reload (uvicorn)")
    args = parser.parse_args()

    # Update module-level config
    g = globals()
    g["_DASHBOARD_HOST"] = args.host
    g["_DASHBOARD_PORT"] = args.port
    g["_DAEMON_URL"] = args.daemon_url
    if args.jwt_secret:
        g["_JWT_SECRET"] = args.jwt_secret

    # Replace the module-level _daemon variable
    import bin.bos_web_dashboard as _module
    _module._daemon = DaemonClient(base_url=args.daemon_url)

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [BOS-WebDashboard] %(levelname)s: %(message)s",
    )

    try:
        import uvicorn
        uvicorn.run(
            app,
            host=args.host,
            port=args.port,
            log_level="info",
        )
    except KeyboardInterrupt:
        print("\nDashboard stopped.")


if __name__ == "__main__":
    main()
