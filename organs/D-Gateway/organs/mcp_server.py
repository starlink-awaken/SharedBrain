"""
---
Type: Organ
Status: ACTIVE
Version: 2.0.0
Owner: '@Builder'
Layer: L3
Constraint: "Must provide cross-process JSON-RPC 2.0 communication hub"
Summary: "BOS MCP Server facade — re-exports from mcp_tools, mcp_protocol, mcp_transport."
Tags:
  - mcp
  - gateway
  - rpc
  - swarm
---

BOS MCP Server — thin facade over focused sub-modules.

Sub-modules:
  mcp_tools.py      — tool implementations + typed registry
  mcp_protocol.py   — MCP resource/prompt protocol handlers
  mcp_transport.py  — HTTP handler + JSON-RPC dispatch

All public symbols are re-exported here for backward compatibility.
"""

from __future__ import annotations

import json
import logging
import os
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from .mcp_auth import get_auth_middleware

# Re-export internal symbols that tests and other modules import from here
from .mcp_tools import _get_synapse_link, _ParamError, _require  # noqa: F401

# Re-export synapse_hello_handler for test patching compatibility
try:
    from .synapse_link import synapse_hello_handler  # noqa: F401
except ImportError:
    synapse_hello_handler = None  # type: ignore[assignment]

from .mcp_transport import (
    _MCPRequestHandler,  # noqa: F401
    _ThreadingHTTPServer,
)

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args, **kwargs) -> None:
            pass


_log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

DEFAULT_PORT = int(os.environ.get("BOS_MCP_PORT", "7421"))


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
        self._handler_class = _MCPRequestHandler

    def start(self, port: int = DEFAULT_PORT) -> None:
        """Start the MCP server in a background daemon thread."""
        if self._running:
            return

        _MCPRequestHandler._start_time = time.time()

        self._server = _ThreadingHTTPServer(("localhost", port), _MCPRequestHandler)
        self.actual_port = self._server.server_address[1]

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
        """Post a TaskResult to the orchestrator via the MCP server."""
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
        """Query the task assignment for a given worker."""
        return self._call("get_task_info", {"worker_id": worker_id})

    def broadcast_event(self, event_type: str, source_worker_id: str, payload: dict) -> dict:
        """Broadcast an event to all subscribers."""
        return self._call(
            "broadcast_event",
            {
                "event_type": event_type,
                "source_worker_id": source_worker_id,
                "payload": payload,
            },
        )

    def _call(self, method: str, params: dict) -> dict:
        with self._lock:
            self._id_counter += 1
            rpc_id = self._id_counter

        auth_token = get_auth_middleware().generate_token()
        payload = json.dumps(
            {"jsonrpc": "2.0", "id": rpc_id, "method": method, "params": params}
        ).encode("utf-8")

        req = urllib.request.Request(
            self.endpoint,
            data=payload,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {auth_token}",
            },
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
