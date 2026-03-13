from __future__ import annotations

import importlib
import logging
import os
import sqlite3
import sys
import threading
import time
import uuid
from typing import Any, Callable

from nucleus.interfaces.bos_uri import _TRACE_CONTEXT, BOSUri

_log = logging.getLogger(__name__)

# --- [RFC-004/009/012] 物理沙盒 Hook 与特权旁路 ---
_SACRED_PATTERNS: list[str] = [r"\.env$", r"/\.git/", r"/bin/", r"/nucleus/", r"/config/", r"pyproject\.toml$"]
_PRIME_TOKEN = os.environ.get("BOS_PRIME_TOKEN", str(uuid.uuid4()))

def _is_sacred(path: str) -> bool:
    import re
    p = str(path).replace("\\", "/")
    if not p.startswith("/"): p = "/" + p
    return any(re.search(pat, p) for pat in _SACRED_PATTERNS)

def _has_prime_privilege() -> bool:
    ctx = _TRACE_CONTEXT.get()
    if ctx is not None:
        if ctx.get("prime_token") == _PRIME_TOKEN: return True
    return False

def _membrane_audit_hook(event: str, args: tuple[Any, ...]) -> None:
    if event in ("subprocess.Popen", "os.system", "os.exec", "os.posix_spawn"):
        if _has_prime_privilege(): return
        import traceback
        is_authorized = False
        stack = traceback.extract_stack()
        for frame in stack:
            if any(p in frame.filename for p in ("Z-Microkernel", "D-Execution", "Z-Spore")):
                is_authorized = True
                break
        if not is_authorized:
            raise PermissionError(f"Unauthorized execution of {event}. Membrane active.")
    elif event == "open":
        try:
            file_path, mode = args[0], args[1]
            if mode and isinstance(mode, str) and any(m in mode for m in "wax+") and _is_sacred(str(file_path)):
                if _has_prime_privilege(): return
                raise PermissionError(f"Security Shield: Writing to sacred path {file_path} is forbidden.")
        except (IndexError, TypeError): pass

if not hasattr(sys, "_pulse_hook_installed"):
    try:
        sys.addaudithook(_membrane_audit_hook)
        sys._pulse_hook_installed = True
    except (RuntimeError, AttributeError): pass

def _load_coordinator_class():
    try:
        module = importlib.import_module("organs.D_Execution.organs.execution_coordinator")
        return module.Coordinator
    except ImportError: return None

from nucleus.interfaces import IOrgan
from nucleus.Z_Spore.init.lifecycle_mixin import LifecycleMixin
from nucleus.Z_Spore.init.metadata_mixin import MetadataLoaderMixin
from nucleus.Z_Spore.init.registry_mixin import RegistryClientMixin

class BaseMembrane(LifecycleMixin, MetadataLoaderMixin, RegistryClientMixin, IOrgan):
    def __init__(self, metadata_path: str = "unknown"):
        self.metadata_path = metadata_path
        self.organ_name = metadata_path.split("/")[-1].replace(".py", "")
        self.organ_id = str(uuid.uuid4())
        self.status = "INITIALIZING"
        self.energy_consumed = 0.0

    def get_trace_id(self) -> str | None:
        ctx = _TRACE_CONTEXT.get()
        return ctx.get("trace_id") if ctx else None

    async def spawn_subtask(self, intent: str, **kwargs) -> dict[str, Any]:
        Coordinator = _load_coordinator_class()
        params = {"intent": intent, "parent_id": self.organ_id}
        params.update(kwargs)
        return await Coordinator.call("bos://execution/task/spawn", params)

    def call(self, action: str, params: dict[str, Any] = None) -> dict[str, Any]:
        token = None
        if params and isinstance(params, dict) and "_trace_context" in params:
            token = _TRACE_CONTEXT.set(params["_trace_context"])
        try:
            handler_name = f"_handle_{action}"
            if hasattr(self, handler_name):
                handler = getattr(self, handler_name)
                return handler(params or {})
            return {"status": "error", "message": f"Action '{action}' not implemented"}
        finally:
            if token: _TRACE_CONTEXT.reset(token)


# --- Test compatibility exports ---
# These classes/functions are used by unit tests for internal testing of membrane functionality

membrane_audit_hook = _membrane_audit_hook

class _SandboxManager:
    """Internal sandbox manager for testing membrane isolation behavior."""

    def __init__(self) -> None:
        self._active_sandboxes: dict[str, Any] = {}
        self._lock = threading.Lock()

    def create_sandbox(self, sandbox_id: str) -> dict[str, Any]:
        """Create a new sandbox context."""
        with self._lock:
            self._active_sandboxes[sandbox_id] = {"id": sandbox_id, "status": "active"}
            return self._active_sandboxes[sandbox_id]

    def get_sandbox(self, sandbox_id: str) -> dict[str, Any] | None:
        """Get sandbox by ID."""
        with self._lock:
            return self._active_sandboxes.get(sandbox_id)

    def destroy_sandbox(self, sandbox_id: str) -> bool:
        """Destroy sandbox and cleanup resources."""
        with self._lock:
            if sandbox_id in self._active_sandboxes:
                del self._active_sandboxes[sandbox_id]
                return True
            return False


class _AuditCacheManager:
    """Internal audit cache manager for testing audit trail functionality."""

    def __init__(self) -> None:
        self._cache: dict[str, Any] = {}
        self._lock = threading.Lock()

    def record(self, event_type: str, data: dict[str, Any]) -> str:
        """Record an audit event."""
        with self._lock:
            event_id = str(uuid.uuid4())
            self._cache[event_id] = {"type": event_type, "data": data, "timestamp": time.time()}
            return event_id

    def get(self, event_id: str) -> dict[str, Any] | None:
        """Get audit event by ID."""
        with self._lock:
            return self._cache.get(event_id)

    def clear(self) -> None:
        """Clear all cached audit events."""
        with self._lock:
            self._cache.clear()
