from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Metrics Collector Contracts ≡ Test
# 内涵 ≝ {Test, Metrics, Collector, Contracts}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestMetricsCollectorContracts)}
# 功能 ⊢ {Test_Metrics, Metrics_Collector, Collector_Init}
# =============================================================================


from nucleus.Z_Microkernel.infrastructure.monitoring.metrics_collector import (
    count_requests,
    measure_latency,
)


class _Observed:
    def __init__(self) -> None:
        self.values: list[float] = []

    def observe(self, value: float) -> None:
        self.values.append(value)


class _HistogramWithLabels:
    _labelnames = ("component",)

    def __init__(self) -> None:
        self.seen_labels: list[str] = []
        self.observed = _Observed()

    def labels(self, label: str) -> _Observed:
        self.seen_labels.append(label)
        return self.observed

    def observe(self, value: float) -> None:
        self.observed.observe(value)


class _HistogramNoLabels:
    _labelnames: tuple[str, ...] = ()

    def __init__(self) -> None:
        self.values: list[float] = []

    def observe(self, value: float) -> None:
        self.values.append(value)


class _CounterWithLabels:
    _labelnames = ("component",)

    def __init__(self) -> None:
        self.seen_labels: list[dict[str, str]] = []
        self.count = 0

    def labels(self, **kwargs: str) -> _CounterWithLabels:
        self.seen_labels.append(kwargs)
        return self

    def inc(self, amount: float = 1) -> None:
        self.count += int(amount)


def test_measure_latency_uses_unknown_label_when_getter_returns_non_string() -> None:
    histogram = _HistogramWithLabels()

    @measure_latency(histogram=histogram, label_getter=lambda *_args, **_kwargs: 123)  # type: ignore[arg-type]
    def _do_work() -> str:
        return "ok"

    assert _do_work() == "ok"
    assert histogram.seen_labels == ["unknown"]
    assert len(histogram.observed.values) == 1


def test_measure_latency_without_labelnames_observes_directly() -> None:
    histogram = _HistogramNoLabels()

    @measure_latency(histogram=histogram)  # type: ignore[arg-type]
    def _do_work() -> None:
        return None

    _do_work()
    assert len(histogram.values) == 1


def test_count_requests_falls_back_to_empty_labels_on_invalid_label_getter() -> None:
    counter = _CounterWithLabels()

    @count_requests(counter=counter, label_getter=lambda *_args, **_kwargs: ["bad"])  # type: ignore[arg-type]
    def _do_work() -> int:
        return 7

    assert _do_work() == 7
    assert counter.count == 1
    assert counter.seen_labels == [{}]
