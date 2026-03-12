"""
---
Type: Kernel
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for http_rpc_relay.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Http Rpc Relay ≡ Module
# 内涵 ≝ {Http, Rpc, Relay}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, HttpRpcRelay)}
# 功能 ⊢ {Http_Rpc, Rpc_Relay, Relay_Init}
# =============================================================================
# http_rpc_relay.py
import logging
from typing import Any

try:
    import httpx
    HTTPX_AVAILABLE = True
except ImportError:
    HTTPX_AVAILABLE = False
    httpx = None

_log = logging.getLogger(__name__)

class HttpRPCRelay:
    """
    负责跨节点的 HTTP RPC 转发。
    """

    @staticmethod
    async def call_remote(endpoint: str, uri: str, params: dict[str, Any] = None) -> dict[str, Any]:
        """
        向远端节点发起调用。
        endpoint 格式: http://host:port/
        """
        if not HTTPX_AVAILABLE:
            return {"status": "error", "message": "httpx module not available"}

        rpc_url = f"{endpoint.rstrip('/')}/bos/rpc"
        payload = {"uri": uri, "params": params or {}}

        _log.info("🌐 [RPC Relay] Forwarding {uri} to {rpc_url}")

        async with httpx.AsyncClient(timeout=10.0) as client:
            try:
                response = await client.post(rpc_url, json=payload)
                if response.status_code == 200:
                    return response.json()
                else:
                    return {
                        "status": "error",
                        "message": f"Remote node returned status {response.status_code}: {response.text}",
                    }
            except Exception as e:
                return {"status": "error", "message": f"HTTP RPC failed: {str(e)}"}

    @staticmethod
    def call_remote_sync(endpoint: str, uri: str, params: dict[str, Any] = None) -> dict[str, Any]:
        """
        同步版本的 RPC 转发（包装异步调用）。

        Uses ``async_utils.run_sync()`` which safely handles both cases:
        - No running event loop: calls ``asyncio.run()`` directly.
        - Running event loop (framework/nested call): dispatches to a
          background thread with its own loop to avoid "nested loop" errors.
        """
        try:
            # Prefer the shared async_utils helper for safe loop detection.
            import os as _os
            import sys
            _root = _os.environ.get("BOS_ROOT", _os.getcwd())
            sys.path.insert(0, _os.path.join(_root, "nucleus/Z-Microkernel/organs"))
            from async_utils import run_sync
            return run_sync(HttpRPCRelay.call_remote(endpoint, uri, params))
        except ImportError:
            # Fallback: safe manual detection without async_utils
            import asyncio as _asyncio
            try:
                loop = _asyncio.get_running_loop()
                if loop.is_running():
                    return {
                        "status": "error",
                        "message": "Cannot call sync remote from running event loop; use call_remote() directly",
                    }
            except RuntimeError:
                pass
            return _asyncio.run(HttpRPCRelay.call_remote(endpoint, uri, params))
