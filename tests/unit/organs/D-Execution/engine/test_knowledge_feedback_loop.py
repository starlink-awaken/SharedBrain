# ---
# domain: D-Execution
# layer: test
# status: active
# ---
from __future__ import annotations

import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../../../.."))

from organs.D_Execution.organs.engine.knowledge_feedback_loop import TaskResult, KnowledgeFeedbackLoop


class TestTaskResult:
    def test_defaults(self):
        r = TaskResult(task_id="build:1", success=True)
        assert r.output == {}
        assert r.lessons == []
        assert r.duration_ms == 0.0

    def test_custom_fields(self):
        r = TaskResult(task_id="deploy:5", success=False, lessons=["check config"], duration_ms=1200.0)
        assert r.lessons == ["check config"]
        assert r.duration_ms == 1200.0


class TestKnowledgeFeedbackLoop:
    def _make_loop(self) -> KnowledgeFeedbackLoop:
        loop = KnowledgeFeedbackLoop()
        loop.record_result(TaskResult(task_id="build:1", success=True, duration_ms=100.0, lessons=["fast"]))
        loop.record_result(TaskResult(task_id="build:2", success=False, duration_ms=500.0, lessons=["timeout"]))
        loop.record_result(TaskResult(task_id="build:3", success=True, duration_ms=120.0))
        return loop

    def test_record_and_get_lessons(self):
        loop = self._make_loop()
        lessons = loop.get_lessons_for("build")
        assert "fast" in lessons
        assert "timeout" in lessons

    def test_get_lessons_empty(self):
        loop = KnowledgeFeedbackLoop()
        assert loop.get_lessons_for("unknown") == []

    def test_get_success_rate(self):
        loop = self._make_loop()
        rate = loop.get_success_rate("build")
        assert abs(rate - 2 / 3) < 0.01

    def test_get_success_rate_empty(self):
        loop = KnowledgeFeedbackLoop()
        assert loop.get_success_rate("x") == 0.0

    def test_get_avg_duration(self):
        loop = self._make_loop()
        avg = loop.get_avg_duration("build")
        expected = (100 + 500 + 120) / 3
        assert abs(avg - expected) < 0.01

    def test_get_avg_duration_empty(self):
        loop = KnowledgeFeedbackLoop()
        assert loop.get_avg_duration("x") == 0.0

    def test_suggest_improvements_no_failures(self):
        loop = KnowledgeFeedbackLoop()
        loop.record_result(TaskResult(task_id="ok:1", success=True, duration_ms=50.0))
        suggestions = loop.suggest_improvements("ok")
        assert any("working well" in s for s in suggestions)

    def test_suggest_improvements_high_failure(self):
        loop = KnowledgeFeedbackLoop()
        for i in range(5):
            loop.record_result(TaskResult(task_id=f"bad:{i}", success=False, duration_ms=200.0, lessons=["retry"]))
        suggestions = loop.suggest_improvements("bad")
        assert any("failure rate" in s.lower() for s in suggestions)

    def test_suggest_improvements_empty(self):
        loop = KnowledgeFeedbackLoop()
        assert loop.suggest_improvements("nothing") == []

    def test_enrich_context(self):
        loop = self._make_loop()
        enriched = loop.enrich_context("build", {"input": "data"})
        assert "input" in enriched
        assert "_feedback" in enriched
        fb = enriched["_feedback"]
        assert "success_rate" in fb
        assert "avg_duration_ms" in fb
        assert "sample_count" in fb
        assert fb["sample_count"] == 3

    def test_enrich_context_empty(self):
        loop = KnowledgeFeedbackLoop()
        enriched = loop.enrich_context("unknown", {"x": 1})
        assert "_feedback" not in enriched
        assert enriched["x"] == 1

    def test_extract_type_with_colon(self):
        assert KnowledgeFeedbackLoop._extract_type("build:123") == "build"

    def test_extract_type_without_colon(self):
        assert KnowledgeFeedbackLoop._extract_type("simple_task") == "simple_task"

    def test_suggest_improvements_slow_failures(self):
        loop = KnowledgeFeedbackLoop()
        loop.record_result(TaskResult(task_id="mixed:1", success=True, duration_ms=50.0))
        loop.record_result(TaskResult(task_id="mixed:2", success=False, duration_ms=500.0, lessons=["slow"]))
        suggestions = loop.suggest_improvements("mixed")
        assert any("timeout" in s.lower() or "longer" in s.lower() for s in suggestions)
