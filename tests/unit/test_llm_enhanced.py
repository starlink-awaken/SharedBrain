from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: '@Engineer-WS-F'
Layer: tests/unit
Summary: 'Unit tests for WS-F LLM enhanced features: summarizer, intent cache, prompt templates, OODA audit, EU cost tracking.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Llm Enhanced ≡ Test
# 内涵 ≝ {Test, Llm, Enhanced}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestLlmEnhanced)}
# 功能 ⊢ {Test_Llm, Llm_Enhanced, Enhanced_Init}
# =============================================================================

# =============================================================================
# Tests for Workstream F: LLM Enhanced Features
# Covers: ResultSummarizer, IntentCache, PromptTemplateRegistry, OODAAuditLog,
#         EnergyLedger.record_llm_cost / get_llm_cost_summary
# =============================================================================

import json
import os
import tempfile
import time

import pytest

# ---------------------------------------------------------------------------
# ResultSummarizer
# ---------------------------------------------------------------------------
from organs.D_Execution.organs.result_summarizer import ResultSummarizer


class TestResultSummarizer:
    """Tests for rule-based result aggregation."""

    def setup_method(self) -> None:
        self.summarizer = ResultSummarizer()

    # -- empty list --

    def test_summarize_empty_list(self) -> None:
        report = self.summarizer.summarize([], task_id="t-empty")
        assert report.total_workers == 0
        assert report.success_count == 0
        assert report.failure_count == 0
        assert report.confidence == 0.0
        assert "no results" in report.summary.lower()

    # -- single result --

    def test_summarize_single_success(self) -> None:
        results = [{"success": True, "output": "done"}]
        report = self.summarizer.summarize(results, task_id="t-single")
        assert report.total_workers == 1
        assert report.success_count == 1
        assert report.failure_count == 0
        assert report.confidence == 1.0

    def test_summarize_single_failure(self) -> None:
        results = [{"success": False, "error": "boom"}]
        report = self.summarizer.summarize(results, task_id="t-fail")
        assert report.failure_count == 1
        assert report.success_count == 0
        assert report.confidence == 0.0

    # -- multiple results --

    def test_summarize_multiple_mixed(self) -> None:
        results = [
            {"success": True, "output": "ok"},
            {"success": False, "error": "nope"},
            {"success": True, "output": "also ok"},
        ]
        report = self.summarizer.summarize(results, task_id="t-multi")
        assert report.total_workers == 3
        assert report.success_count == 2
        assert report.failure_count == 1
        assert abs(report.confidence - 2 / 3) < 0.01

    def test_summarize_all_success(self) -> None:
        results = [{"success": True} for _ in range(5)]
        report = self.summarizer.summarize(results, task_id="t-all-ok")
        assert report.success_count == 5
        assert report.confidence == 1.0

    # -- markdown output --

    def test_markdown_output_contains_headers(self) -> None:
        results = [{"success": True, "output": "result text"}]
        report = self.summarizer.summarize(results, task_id="t-md", output_format="markdown")
        md = self.summarizer.to_markdown(report)
        assert "# Task Summary" in md
        assert "## Statistics" in md
        assert "t-md" in md

    def test_markdown_key_findings_section(self) -> None:
        results = [{"success": True, "output": "finding A"}]
        report = self.summarizer.summarize(results, task_id="t-findings")
        md = self.summarizer.to_markdown(report)
        assert "## Key Findings" in md
        assert "finding A" in md

    # -- confidence from explicit field --

    def test_confidence_from_explicit_field(self) -> None:
        results = [
            {"success": True, "confidence": 0.8},
            {"success": True, "confidence": 0.6},
        ]
        report = self.summarizer.summarize(results, task_id="t-conf")
        assert abs(report.confidence - 0.7) < 0.01

    # -- output format variants --

    def test_render_json_format(self) -> None:
        results = [{"success": True}]
        report = self.summarizer.summarize(results, task_id="t-json", output_format="json")
        rendered = self.summarizer.render(report)
        parsed = json.loads(rendered)
        assert parsed["task_id"] == "t-json"

    def test_render_plain_format(self) -> None:
        results = [{"success": True}]
        report = self.summarizer.summarize(results, task_id="t-plain", output_format="plain")
        rendered = self.summarizer.render(report)
        assert "t-plain" in rendered
        assert "\n" in rendered


# ---------------------------------------------------------------------------
# IntentCache
# ---------------------------------------------------------------------------

from nucleus.Z_Spore.interfaces.intent_cache import IntentCache


class TestIntentCache:
    """Tests for thread-safe LRU cache with TTL."""

    def setup_method(self) -> None:
        self.cache = IntentCache(max_size=5, ttl_seconds=60.0)

    # -- put / get hit --

    def test_put_get_returns_value(self) -> None:
        self.cache.put("hello world", {"intent": "greeting"})
        result = self.cache.get("hello world")
        assert result == {"intent": "greeting"}

    def test_get_miss_returns_none(self) -> None:
        assert self.cache.get("nonexistent key") is None

    # -- TTL expiry --

    def test_ttl_expiry_returns_none(self) -> None:
        cache = IntentCache(max_size=10, ttl_seconds=0.05)
        cache.put("expire me", "value")
        time.sleep(0.1)
        assert cache.get("expire me") is None

    # -- LRU eviction --

    def test_lru_eviction_on_full_cache(self) -> None:
        cache = IntentCache(max_size=3, ttl_seconds=60.0)
        cache.put("a", 1)
        cache.put("b", 2)
        cache.put("c", 3)
        # Access 'a' to make 'b' the LRU
        cache.get("a")
        # Insert 'd' — should evict 'b'
        cache.put("d", 4)
        assert cache.get("b") is None
        assert cache.get("a") == 1
        assert cache.get("d") == 4

    # -- stats --

    def test_stats_hits_misses(self) -> None:
        self.cache.put("x", 99)
        self.cache.get("x")  # hit
        self.cache.get("y")  # miss
        s = self.cache.stats()
        assert s["hits"] >= 1
        assert s["misses"] >= 1

    def test_stats_evictions_tracked(self) -> None:
        cache = IntentCache(max_size=2, ttl_seconds=60.0)
        cache.put("k1", 1)
        cache.put("k2", 2)
        cache.put("k3", 3)  # forces eviction
        assert cache.stats()["evictions"] >= 1

    # -- key normalisation --

    def test_key_normalisation_case_insensitive(self) -> None:
        self.cache.put("Hello World", "v1")
        assert self.cache.get("hello world") == "v1"
        assert self.cache.get("HELLO WORLD") == "v1"

    def test_key_normalisation_whitespace(self) -> None:
        self.cache.put("foo   bar", "v2")
        assert self.cache.get("foo bar") == "v2"

    # -- invalidate --

    def test_invalidate_removes_entry(self) -> None:
        self.cache.put("bye", "cya")
        self.cache.invalidate("bye")
        assert self.cache.get("bye") is None


# ---------------------------------------------------------------------------
# PromptTemplateRegistry
# ---------------------------------------------------------------------------

from nucleus.Z_Spore.interfaces.prompt_templates import (
    BUILTIN_TEMPLATES,
    PromptTemplate,
    PromptTemplateRegistry,
    TemplateRenderError,
)


class TestPromptTemplateRegistry:
    """Tests for versioned template registry."""

    def setup_method(self) -> None:
        self.registry = PromptTemplateRegistry()

    def _make_template(
        self,
        name: str = "test_tmpl",
        version: str = "1.0.0",
        template: str = "Hello {name}!",
        variables: list[str] | None = None,
    ) -> PromptTemplate:
        return PromptTemplate(
            name=name,
            version=version,
            template=template,
            variables=variables or ["name"],
            tags=["test"],
        )

    # -- register + get --

    def test_register_and_get_by_name(self) -> None:
        t = self._make_template()
        self.registry.register(t)
        found = self.registry.get("test_tmpl")
        assert found is not None
        assert found.name == "test_tmpl"

    def test_get_by_name_and_version(self) -> None:
        t = self._make_template(version="2.0.0")
        self.registry.register(t)
        found = self.registry.get("test_tmpl", version="2.0.0")
        assert found is not None
        assert found.version == "2.0.0"

    def test_get_unknown_returns_none(self) -> None:
        assert self.registry.get("does_not_exist") is None

    # -- render --

    def test_render_with_variables(self) -> None:
        self.registry.register(self._make_template())
        result = self.registry.render("test_tmpl", {"name": "World"})
        assert result == "Hello World!"

    def test_render_missing_variable_raises(self) -> None:
        self.registry.register(self._make_template())
        with pytest.raises(TemplateRenderError):
            self.registry.render("test_tmpl", {})

    def test_render_unknown_template_raises(self) -> None:
        with pytest.raises(KeyError):
            self.registry.render("ghost", {"x": "y"})

    # -- list_templates --

    def test_list_templates_returns_all(self) -> None:
        self.registry.register(self._make_template("t1", "1.0.0"))
        self.registry.register(self._make_template("t2", "1.0.0"))
        templates = self.registry.list_templates()
        names = [t.name for t in templates]
        assert "t1" in names
        assert "t2" in names

    # -- get_active: latest version --

    def test_get_active_returns_latest_version(self) -> None:
        self.registry.register(self._make_template("versioned", "1.0.0"))
        self.registry.register(self._make_template("versioned", "2.0.0"))
        active = self.registry.get_active("versioned")
        assert active is not None
        assert active.version == "2.0.0"

    def test_get_active_skips_inactive(self) -> None:
        t = self._make_template("inactive_tmpl", "1.0.0")
        t.active = False
        self.registry.register(t)
        assert self.registry.get_active("inactive_tmpl") is None


# -- BUILTIN_TEMPLATES --


class TestBuiltinTemplates:
    """Verify built-in templates are correctly defined."""

    def _by_name(self, name: str) -> PromptTemplate:
        matches = [t for t in BUILTIN_TEMPLATES if t.name == name]
        assert matches, f"Template '{name}' not found in BUILTIN_TEMPLATES"
        return matches[0]

    def test_all_three_templates_present(self) -> None:
        names = {t.name for t in BUILTIN_TEMPLATES}
        assert "intent_classify" in names
        assert "result_summarize" in names
        assert "nl_route" in names

    def test_intent_classify_variables(self) -> None:
        t = self._by_name("intent_classify")
        assert "user_input" in t.variables

    def test_result_summarize_variables(self) -> None:
        t = self._by_name("result_summarize")
        assert "results_json" in t.variables
        assert "task_id" in t.variables

    def test_nl_route_variables(self) -> None:
        t = self._by_name("nl_route")
        assert "query" in t.variables
        assert "available_endpoints" in t.variables

    def test_all_templates_active(self) -> None:
        for t in BUILTIN_TEMPLATES:
            assert t.active, f"Built-in template '{t.name}' should be active"


# ---------------------------------------------------------------------------
# OODAAuditLog
# ---------------------------------------------------------------------------

from organs.D_Execution.organs.engine.ooda_loop import OODAAuditLog, OODAEntry, OODAPhase


class TestOODAAuditLog:
    """Tests for the OODA phase audit trail."""

    def _entry(
        self,
        task_id: str = "task-1",
        phase: OODAPhase = OODAPhase.OBSERVE,
        iteration: int = 0,
        data: dict | None = None,
    ) -> OODAEntry:
        return OODAEntry(
            phase=phase,
            task_id=task_id,
            iteration=iteration,
            data=data or {},
        )

    def test_record_and_get_trace(self) -> None:
        log = OODAAuditLog()
        log.record(self._entry("t1", OODAPhase.OBSERVE))
        log.record(self._entry("t1", OODAPhase.ORIENT))
        trace = log.get_trace("t1")
        assert len(trace) == 2
        assert trace[0].phase == OODAPhase.OBSERVE
        assert trace[1].phase == OODAPhase.ORIENT

    def test_get_trace_returns_correct_phases(self) -> None:
        log = OODAAuditLog()
        for phase in OODAPhase:
            log.record(self._entry("task-full", phase=phase))
        trace = log.get_trace("task-full")
        phases = [e.phase for e in trace]
        assert OODAPhase.OBSERVE in phases
        assert OODAPhase.ORIENT in phases
        assert OODAPhase.DECIDE in phases
        assert OODAPhase.ACT in phases

    def test_get_trace_unknown_task_returns_empty(self) -> None:
        log = OODAAuditLog()
        assert log.get_trace("nonexistent") == []

    def test_clear_removes_entries(self) -> None:
        log = OODAAuditLog()
        log.record(self._entry("t-clear"))
        log.clear("t-clear")
        assert log.get_trace("t-clear") == []

    def test_flush_writes_jsonl_file(self) -> None:
        with tempfile.NamedTemporaryFile(suffix=".jsonl", delete=False, mode="w") as f:
            path = f.name
        try:
            log = OODAAuditLog(log_file=path)
            log.record(self._entry("t-flush", OODAPhase.DECIDE, data={"key": "val"}))
            log.flush()
            with open(path, encoding="utf-8") as fh:
                lines = [ln for ln in fh.readlines() if ln.strip()]
            assert len(lines) == 1
            parsed = json.loads(lines[0])
            assert parsed["phase"] == "decide"
            assert parsed["task_id"] == "t-flush"
        finally:
            os.unlink(path)

    def test_flush_noop_without_log_file(self) -> None:
        log = OODAAuditLog()
        log.record(self._entry())
        log.flush()  # should not raise

    def test_entry_json_round_trip(self) -> None:
        entry = self._entry("rtt", OODAPhase.ACT, data={"x": 1})
        line = entry.to_json_line()
        raw = json.loads(line)
        restored = OODAEntry.from_dict(raw)
        assert restored.phase == OODAPhase.ACT
        assert restored.task_id == "rtt"
        assert restored.data == {"x": 1}


# ---------------------------------------------------------------------------
# EnergyLedger LLM cost tracking
# ---------------------------------------------------------------------------


class TestEnergyLedgerLLMCost:
    """Tests for record_llm_cost and get_llm_cost_summary."""

    def _make_ledger(self) -> object:
        """Return a fresh in-memory EnergyLedger."""
        from organs.D_Economy.organs.energy_ledger import EnergyLedger

        with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
            db_path = f.name
        ledger = EnergyLedger(db_path=db_path)
        return ledger, db_path

    def test_record_llm_cost_returns_success(self) -> None:
        ledger, db_path = self._make_ledger()
        try:
            result = ledger.record_llm_cost(
                provider="anthropic",
                model="claude-3-5-sonnet",
                tokens_used=500,
                cost_eu=0.5,
            )
            assert result.get("success") is True
        finally:
            os.unlink(db_path)

    def test_record_llm_cost_debits_ledger(self) -> None:
        ledger, db_path = self._make_ledger()
        try:
            before = ledger.get_balance()
            ledger.record_llm_cost(
                provider="openai",
                model="gpt-4o",
                tokens_used=100,
                cost_eu=1.0,
            )
            after = ledger.get_balance()
            assert after < before
        finally:
            os.unlink(db_path)

    def test_get_llm_cost_summary_returns_dict(self) -> None:
        ledger, db_path = self._make_ledger()
        try:
            ledger.record_llm_cost("anthropic", "claude-3", 200, 0.2)
            summary = ledger.get_llm_cost_summary(since_hours=24)
            assert isinstance(summary, dict)
            assert summary.get("success") is True
            assert "total_eu" in summary
            assert "by_provider" in summary
        finally:
            os.unlink(db_path)

    def test_get_llm_cost_summary_by_provider(self) -> None:
        ledger, db_path = self._make_ledger()
        try:
            ledger.record_llm_cost("anthropic", "claude-3", 100, 0.1)
            ledger.record_llm_cost("openai", "gpt-4o", 200, 0.2)
            summary = ledger.get_llm_cost_summary()
            by_provider = summary.get("by_provider", {})
            assert "anthropic" in by_provider or "openai" in by_provider
        finally:
            os.unlink(db_path)
