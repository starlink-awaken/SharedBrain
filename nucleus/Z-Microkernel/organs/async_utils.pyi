import concurrent.futures
from collections.abc import Callable, Coroutine
from typing import Any, TypeVar

__all__ = ["run_sync", "run_async", "with_timeout"]

T = TypeVar('T')

def run_sync(coro: Coroutine[Any, Any, T]) -> T: ...
async def run_async(
    sync_fn: Callable[..., T],
    *args: Any,
    executor: concurrent.futures.Executor | None = None,
    **kwargs: Any,
) -> T: ...
async def with_timeout(
    coro: Coroutine[Any, Any, T],
    timeout_seconds: float,
    *,
    timeout_result: Any = None,
    raise_on_timeout: bool = False,
) -> T | Any: ...
