from __future__ import annotations

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Kiro'
Layer: L0
Summary: AsyncIPCGateway — High-performance IPC via Unix Domain Sockets.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Gateway ≡ Module
# 内涵 ≝ {Gateway}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Gateway)}
# 功能 ⊢ {Init_Gateway, Execute_Gateway, Validate_Gateway}
# =============================================================================



import asyncio
import json
import logging
import os
from collections.abc import Callable
from typing import Any

_log = logging.getLogger(__name__)


class AsyncIPCGateway:
    """[PB-5] 异步 IPC 网关，支持微内核与多进程 Worker 的双向通信。"""

    def __init__(self, socket_path: str = "/tmp/bos_ipc.sock"):
        self.socket_path = socket_path
        self._server: asyncio.AbstractServer | None = None
        self._connections: dict[str, asyncio.StreamWriter] = {}
        self._handlers: dict[str, Callable] = {"ping": self._handle_ping}

    async def start(self) -> None:
        """启动 Unix Socket 服务端。"""
        if os.path.exists(self.socket_path):
            os.unlink(self.socket_path)

        self._server = await asyncio.start_unix_server(self._handle_client, path=self.socket_path)
        _log.info(f"[*] AsyncIPCGateway started on {self.socket_path}")
        asyncio.create_task(self._server.serve_forever())

    async def stop(self) -> None:
        """停止服务端并清理 Socket。"""
        if self._server:
            self._server.close()
            await self._server.wait_closed()

        if os.path.exists(self.socket_path):
            os.unlink(self.socket_path)
        _log.info("[*] AsyncIPCGateway stopped")

    async def _handle_client(
        self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter
    ) -> None:
        """处理 Worker 的 Socket 连接。"""
        _log.debug("New connection received on IPC gateway")
        try:
            while True:
                data = await reader.read(4096)
                if not data:
                    break

                message = json.loads(data.decode())
                method = message.get("method")
                params = message.get("params", {})
                msg_id = message.get("id")

                handler = self._handlers.get(method)
                if handler:
                    result = await handler(params)
                    response = {"jsonrpc": "2.0", "result": result, "id": msg_id}
                else:
                    response = {
                        "jsonrpc": "2.0",
                        "error": {"code": -32601, "message": "Method not found"},
                        "id": msg_id,
                    }

                writer.write(json.dumps(response).encode())
                await writer.drain()
        except (ConnectionError, OSError, ValueError, TypeError, json.JSONDecodeError) as e:
            _log.error(f"Error handling IPC client: {e}")
        finally:
            writer.close()
            await writer.wait_closed()

    async def call(self, method: str, params: dict = None) -> Any:
        """[Mockable for tests] 本地或跨进程调用接口。

        由于真正的跨进程调度需要 Worker 已经连上，这里暂时提供一个本地 Mock 实现，
        待 Phase 1 下一任务实装时扩展为真实的进程间派发。
        """
        if method == "ping":
            return "pong"

        # 预留给真实进程调度的入口
        return {"status": "error", "message": "Real cross-process call not fully implemented"}

    async def _handle_ping(self, params: dict) -> str:
        return "pong"

    def register_handler(self, method: str, handler: Callable) -> None:
        """注册新的 IPC 指令处理器。"""
        self._handlers[method] = handler
