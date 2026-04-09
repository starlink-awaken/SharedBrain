from collections.abc import Callable as Callable
from dataclasses import dataclass
from typing import Any, ParamSpec

_P = ParamSpec("_P")

@dataclass
class BenchmarkResult:
    name: str
    iterations: int
    total_time: float
    avg_time: float
    min_time: float
    max_time: float
    std_dev: float
    operations_per_sec: float
    def log_results(self) -> None: ...

def benchmark(
    name: str, iterations: int = 1000
) -> Callable[[Callable[_P, Any]], Callable[_P, BenchmarkResult]]: ...

class PerformanceBenchmark:
    results: list[BenchmarkResult]
    def __init__(self) -> None: ...
    def add_result(self, result: BenchmarkResult) -> None: ...
    def print_summary(self) -> None: ...
    def to_dict(self) -> list[dict[str, Any]]: ...
