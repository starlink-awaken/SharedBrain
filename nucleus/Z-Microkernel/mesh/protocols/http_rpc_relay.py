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
---
"""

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
        """
        import asyncio

        try:
            # 尝试在现有事件循环中运行或启动新的
            loop = asyncio.get_event_loop()
            if loop.is_running():
                # 注意: 在异步框架内调用同步代理可能会有问题，这里做简单处理
                # 后期应全面异步化 URIRouter.call
                return {
                    "status": "error",
                    "message": "Cannot call sync remote from running event loop",
                }
            return loop.run_until_complete(HttpRPCRelay.call_remote(endpoint, uri, params))
        except RuntimeError:
            return asyncio.run(HttpRPCRelay.call_remote(endpoint, uri, params))
