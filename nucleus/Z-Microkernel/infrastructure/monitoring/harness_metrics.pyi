import types
from collections.abc import Callable
from typing import Any, TypeVar

from _typeshed import Incomplete

__all__ = [
    "RESHAPER_REQUESTS",
    "RESHAPER_LATENCY",
    "RESHAPER_TOKENS_SAVED",
    "SNAPSHOT_DURATION",
    "SNAPSHOT_TOTAL",
    "ROLLBACK_TOTAL",
    "ARENA_TEST_DURATION",
    "measure_latency",
    "count_requests",
    "record_reshaper_request",
    "record_reshaper_latency",
    "record_tokens_saved",
    "record_snapshot_duration",
    "update_snapshot_total",
    "increment_snapshot_total",
    "decrement_snapshot_total",
    "record_rollback",
    "record_arena_test_duration",
    "LatencyContext",
    "HarnessMetrics",
    "PROMETHEUS_AVAILABLE",
]

PROMETHEUS_AVAILABLE: bool

class _MockMetric:
    def __init__(self, *args, **kwargs) -> None: ...
    def inc(self, *args, **kwargs) -> None: ...
    def observe(self, *args, **kwargs) -> None: ...
    def set(self, *args, **kwargs) -> None: ...
    def labels(self, *args, **kwargs) -> _NullMetric: ...
    def time(self) -> _NullContextManager: ...

class _NullContextManager:
    def __enter__(self): ...
    def __exit__(self, *args) -> None: ...

class Counter(_MockMetric): ...
class Histogram(_MockMetric): ...
class Gauge(_MockMetric): ...

RESHAPER_REQUESTS: Incomplete
RESHAPER_LATENCY: Incomplete
RESHAPER_TOKENS_SAVED: Incomplete
SNAPSHOT_DURATION: Incomplete
SNAPSHOT_TOTAL: Incomplete
ROLLBACK_TOTAL: Incomplete
ARENA_TEST_DURATION: Incomplete
F = TypeVar("F", bound=Callable[..., Any])

def measure_latency(
    histogram: Histogram,
    label_value: str | None = None,
    label_getter: Callable[..., str] | None = None,
) -> Callable[[F], F]: ...
def count_requests(
    counter: Counter,
    label_values: dict[str, Any] | None = None,
    label_getter: Callable[..., dict[str, Any]] | None = None,
) -> Callable[[F], F]: ...
def record_reshaper_request(strategy: str, source_type: str) -> None: ...
def record_reshaper_latency(strategy: str, duration_seconds: float) -> None: ...
def record_tokens_saved(tokens: int) -> None: ...
def record_snapshot_duration(storage_type: str, duration_seconds: float) -> None: ...
def update_snapshot_total(count: int) -> None: ...
def increment_snapshot_total(delta: int = 1) -> None: ...
def decrement_snapshot_total(delta: int = 1) -> None: ...
def record_rollback(trigger: str, agent_id: str) -> None: ...
def record_arena_test_duration(duration_seconds: float) -> None: ...

class LatencyContext:
    histogram: Incomplete
    label: Incomplete
    start_time: float | None
    def __init__(self, histogram: Histogram, label: str | None = None) -> None: ...
    def __enter__(self): ...
    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: types.TracebackType | None,
    ) -> None: ...

class HarnessMetrics:
    namespace: Incomplete
    def __init__(self, namespace: str = "harness") -> None: ...
    def record_tool_call(
        self, tool_id: str, action: str, status: str, latency_ms: float
    ) -> None: ...
    def record_latency(self, operation: str, duration_seconds: float) -> None: ...
    def get_stats(self) -> dict[str, Any]: ...
