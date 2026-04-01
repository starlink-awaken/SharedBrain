from typing import Any

from nucleus.Z_Microkernel.organs.async_utils import run_sync as run_sync

HTTPX_AVAILABLE: bool

class HttpRPCRelay:
    @staticmethod
    async def call_remote(
        endpoint: str, uri: str, params: dict[str, Any] = None
    ) -> dict[str, Any]: ...
    @staticmethod
    def call_remote_sync(
        endpoint: str, uri: str, params: dict[str, Any] = None
    ) -> dict[str, Any]: ...
