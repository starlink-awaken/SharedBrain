from __future__ import annotations

from collections import UserDict

from organs.D_Execution.organs.capability_matcher import (
    CapabilityMatcher,
    WorkerHandle,
    WorkerState,
)
from organs.D_Execution.organs.result_summarizer import ResultSummarizer


def _worker(worker_id: str, capabilities: list[object]) -> WorkerHandle:
    return WorkerHandle(
        worker_id=worker_id,
        spore_id=worker_id,
        pid=0,
        state=WorkerState.ACTIVE,
        eu_budget=20.0,
        capabilities=capabilities,
    )


def test_result_summarizer_treats_mapping_like_status_as_failure() -> None:
    summarizer = ResultSummarizer()
    results = [UserDict({"status": "failed"})]

    report = summarizer.summarize(results, "task-1")

    assert report.success_count == 0
    assert report.failure_count == 1


def test_capability_matcher_ignores_non_string_capabilities() -> None:
    matcher = CapabilityMatcher()
    workers = [
        _worker("bad-capability", [123, None]),
        _worker("good-capability", ["code.generation.*"]),
    ]

    matched = matcher.match("code.generation.python", workers)

    assert matched is not None
    assert matched.worker_id == "good-capability"
