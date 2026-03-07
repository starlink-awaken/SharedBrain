from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: bos_daemon/AGENTS.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Api ≡ API
# 内涵 ≝ {Api}
# 外延 ≝ {e | e ∈ Bos_daemon ∧ implements(e, Api)}
# 功能 ⊢ {Init_Api, Execute_Api, Validate_Api}
# =============================================================================

"""B-OS Daemon FastAPI application layer.

Exposes the RPC and session-management HTTP endpoints used by the B-OS CLI and
other internal consumers.  The canonical listening port is resolved from the
``BOS_API_PORT`` environment variable (default **7420**) so it aligns with
``bin/bos_cli/api_client.py``.

Nucleus imports (Discovery, SessionManager, Router) are loaded lazily and
guarded with ``try/except`` so the module can be imported — and its
TestClient exercised — even in environments where the full nucleus tree is
not present.
"""

import asyncio
import os
import sys
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

import psutil
from fastapi import FastAPI
from pydantic import BaseModel

# ---------------------------------------------------------------------------
# Ensure the repository root is on sys.path so nucleus sub-packages resolve
# regardless of how this module is imported.
# ---------------------------------------------------------------------------
_REPO_ROOT = Path(__file__).parent.parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

# ---------------------------------------------------------------------------
# Nucleus imports — guarded so the module degrades gracefully when the full
# SharedBrain nucleus tree is unavailable (e.g. lightweight test environments).
# ---------------------------------------------------------------------------
try:
    from nucleus.Z_Microkernel.engine.distributed_discovery import Discovery as _Discovery

    _discovery_available = True
except ImportError:
    _Discovery = None  # type: ignore[assignment,misc]
    _discovery_available = False

try:
    from nucleus.Z_Microkernel.engine.session_manager import (
        SessionManager as _SessionManager,
    )

    _session_manager_available = True
except ImportError:
    _SessionManager = None  # type: ignore[assignment,misc]
    _session_manager_available = False

try:
    from nucleus.Z_Microkernel.organs.uri_router import Router as _Router

    _router_available = True
except ImportError:
    _Router = None  # type: ignore[assignment,misc]
    _router_available = False

# ---------------------------------------------------------------------------
# Module-level singletons (only instantiated when the underlying class loaded)
# ---------------------------------------------------------------------------
_session_manager: Any = _SessionManager() if _session_manager_available else None

# ---------------------------------------------------------------------------
# Port configuration
# ---------------------------------------------------------------------------
BOS_API_PORT: int = int(os.environ.get("BOS_API_PORT", "7420"))

# ---------------------------------------------------------------------------
# Lifespan
# ---------------------------------------------------------------------------

async def heartbeat_loop() -> None:
    """Periodically register this node with the local Discovery DB."""
    while True:
        try:
            cpu = psutil.cpu_percent()
            mem = psutil.virtual_memory().percent
            load = (cpu + mem) / 200.0  # normalise to 0.0–1.0

            caps: dict[str, Any] = {"arch": "mac", "llm_capable": True}

            if _discovery_available and _Discovery is not None:
                _Discovery.register(
                    "bos://test/remote",
                    f"http://localhost:{BOS_API_PORT}",
                    caps,
                    load,
                )
        except Exception as exc:  # noqa: BLE001
            print(f"⚠️ [Daemon Heartbeat] {exc}")
        await asyncio.sleep(15)

@asynccontextmanager
async def _lifespan(application: FastAPI):  # noqa: ARG001
    """FastAPI lifespan context — starts the heartbeat task on startup."""
    task = asyncio.create_task(heartbeat_loop())
    print("🚀 [Daemon] B-OS Heartbeat activated.")
    try:
        yield
    finally:
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass

# ---------------------------------------------------------------------------
# Application
# ---------------------------------------------------------------------------

app = FastAPI(title="SharedBrain B-OS Daemon", lifespan=_lifespan)

# ---------------------------------------------------------------------------
# Request / response models
# ---------------------------------------------------------------------------

class RpcRequest(BaseModel):
    uri: str
    params: dict[str, Any] = {}

class SessionCreateRequest(BaseModel):
    soul_data: dict[str, Any]

# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@app.post("/bos/rpc")
async def rpc_endpoint(req: RpcRequest) -> dict[str, Any]:
    """Forward a ``bos://`` URI call through the organ router."""
    print(f"📥 [Daemon] Received RPC: {req.uri}")
    try:
        if not _router_available or _Router is None:
            return {"status": "error", "message": "Router subsystem unavailable"}
        result: Any = await _Router.call(req.uri, req.params)
        return result  # type: ignore[return-value]
    except Exception as exc:  # noqa: BLE001
        return {"status": "error", "message": str(exc)}

@app.post("/bos/session/create")
async def create_session(req: SessionCreateRequest) -> dict[str, Any]:
    """Inject a soul and create a new agent session."""
    role_id = req.soul_data.get("identity", {}).get("role_id")
    print(f"🎭 [Daemon] Creating session for role: {role_id}")
    try:
        if _session_manager is None:
            return {"status": "error", "message": "SessionManager unavailable"}
        session_id: str = _session_manager.create_session(req.soul_data)
        return {"status": "success", "session_id": session_id}
    except Exception as exc:  # noqa: BLE001
        return {"status": "error", "message": str(exc)}

@app.get("/bos/session/{session_id}")
async def get_session(session_id: str) -> dict[str, Any]:
    """Return information about an existing agent session."""
    if _session_manager is None:
        return {"status": "error", "message": "SessionManager unavailable"}
    role = _session_manager.get_current_role(session_id)
    if role:
        return {"status": "success", "soul": role.soul.__dict__}
    return {"status": "error", "message": "Session not found"}

# ---------------------------------------------------------------------------
# Entry-point (development only — use uvicorn in production)
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=BOS_API_PORT)
