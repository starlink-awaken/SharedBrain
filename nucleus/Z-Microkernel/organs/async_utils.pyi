import concurrent.futures
from collections.abc import Callable, Coroutine
from typing import Any

__all__ = ["run_sync", "run_async", "with_timeout"]

def run_sync[T](coro: Coroutine[Any, Any, T]) -> T: ...
async def run_async[T](
    sync_fn: Callable[..., T],
    *args: Any,
    executor: concurrent.futures.Executor | None = None,
    **kwargs: Any,
) -> T: ...
async def with_timeout[T](
    coro: Coroutine[Any, Any, T],
    timeout_seconds: float,
    *,
    timeout_result: Any = None,
    raise_on_timeout: bool = False,
) -> T | Any: ...
