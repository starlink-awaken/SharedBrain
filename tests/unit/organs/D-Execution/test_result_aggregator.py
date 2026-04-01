from __future__ import annotations

"""
---
Type: test
Status: active
Layer: D-Execution
Summary: Comprehensive unit tests for ResultAggregator — aggregation logic, markdown
  generation, key_findings extraction, rich panel rendering, and edge cases.
Owner: SharedBrain — Engineer-Gamma
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test_ResultAggregator ≡ Test
# 内涵 ≝ {Test, Aggregate, Report, Findings}
# 外延 ≝ {t | t ∈ TestSuite ∧ validates(t, ResultAggregator)}
# 功能 ⊢ {Test_Aggregation, Test_Markdown, Test_Extraction, Test_Panel}
# =============================================================================

import time
from dataclasses import dataclass

import pytest
from rich.console import Console

# ── Subject Under Test ────────────────────────────────────────────────────────
from organs.D_Execution.organs.result_aggregator import AggregatedReport, ResultAggregator

# ─── Minimal TaskResult stub (mirrors nucleus.Z_Spore.interfaces.swarm.TaskResult) ────


@dataclass
class _TR:
    """Lightweight TaskResult stub for unit tests."""

    task_id: str
    worker_id: str
    success: bool
    output: str = ""
    eu_consumed: float = 0.0
    duration_s: float = 0.0
    quality_score: float = 0.0
    error: str = ""


# ─── Fixtures ─────────────────────────────────────────────────────────────────


def _make_results(
    n_success: int,
    n_fail: int,
    *,
    eu: float = 1.0,
    dur: float = 2.0,
    quality: float = 0.8,
    output: str = "",
    error: str = "oops",
) -> list[_TR]:
    """Build a mixed list of success + failure TaskResults."""
    items: list[_TR] = []
    for i in range(n_success):
        items.append(
            _TR(
                task_id=f"task-{i}",
                worker_id=f"worker-{i}",
                success=True,
                output=output or f"Result: finding number {i}",
                eu_consumed=eu,
                duration_s=dur,
                quality_score=quality,
            )
        )
    for j in range(n_fail):
        items.append(
            _TR(
                task_id=f"task-fail-{j}",
                worker_id=f"worker-fail-{j}",
                success=False,
                output="",
                eu_consumed=eu * 0.5,
                duration_s=dur * 0.5,
                quality_score=0.0,
                error=f"{error} {j}",
            )
        )
    return items


# ═══════════════════════════════════════════════════════════════════════════════
# Tests — aggregate()
# ═══════════════════════════════════════════════════════════════════════════════


class TestAggregate:
    """Tests for ResultAggregator.aggregate()."""

    agg = ResultAggregator()

    # ── 1. All-success ────────────────────────────────────────────────────────

    def test_all_success_counts(self):
        """total_workers, successful, failed are correct for all-success input."""
        results = _make_results(3, 0)
        report = self.agg.aggregate(results, task_id="t1")
        assert report.total_workers == 3
        assert report.successful == 3
        assert report.failed == 0

    def test_all_success_rate_is_one(self):
        """success_rate == 1.0 when all workers succeed."""
        results = _make_results(4, 0)
        report = self.agg.aggregate(results, task_id="t2")
        assert report.success_rate == pytest.approx(1.0)

    def test_all_success_no_errors(self):
        """errors list is empty when all workers succeed."""
        results = _make_results(2, 0)
        report = self.agg.aggregate(results)
        assert report.errors == []

    # ── 2. All-failure ────────────────────────────────────────────────────────

    def test_all_failure_counts(self):
        """Counts reflect all-failure scenario."""
        results = _make_results(0, 3)
        report = self.agg.aggregate(results)
        assert report.total_workers == 3
        assert report.successful == 0
        assert report.failed == 3

    def test_all_failure_rate_is_zero(self):
        """success_rate == 0.0 when all workers fail."""
        results = _make_results(0, 3)
        report = self.agg.aggregate(results)
        assert report.success_rate == pytest.approx(0.0)

    def test_all_failure_errors_populated(self):
        """errors list contains error strings from failed workers."""
        results = _make_results(0, 2, error="timeout")
        report = self.agg.aggregate(results)
        assert len(report.errors) == 2
        assert all("timeout" in e for e in report.errors)

    # ── 3. Mixed ──────────────────────────────────────────────────────────────

    def test_mixed_success_rate(self):
        """success_rate == 0.5 for 2-success / 2-failure."""
        results = _make_results(2, 2)
        report = self.agg.aggregate(results)
        assert report.success_rate == pytest.approx(0.5)

    def test_mixed_counts(self):
        """successful + failed == total_workers in mixed case."""
        results = _make_results(3, 2)
        report = self.agg.aggregate(results)
        assert report.successful + report.failed == report.total_workers == 5

    def test_mixed_errors_only_from_failed(self):
        """errors list only contains error strings from failed workers."""
        results = _make_results(2, 2, error="ERR")
        report = self.agg.aggregate(results)
        assert len(report.errors) == 2

    # ── 4. Empty results ──────────────────────────────────────────────────────

    def test_empty_results(self):
        """aggregate() handles empty list gracefully."""
        report = self.agg.aggregate([])
        assert report.total_workers == 0
        assert report.successful == 0
        assert report.failed == 0
        assert report.success_rate == pytest.approx(0.0)
        assert report.avg_quality == pytest.approx(0.0)
        assert report.eu_consumed == pytest.approx(0.0)
        assert report.duration_s == pytest.approx(0.0)
        assert report.errors == []
        assert report.key_findings == []

    # ── 5. Single result ──────────────────────────────────────────────────────

    def test_single_success(self):
        """Single successful result produces expected report."""
        r = _TR(
            "t-1",
            "w-1",
            True,
            output="Key: great result",
            eu_consumed=5.0,
            duration_s=3.0,
            quality_score=0.9,
        )
        report = self.agg.aggregate([r], task_id="t-1")
        assert report.total_workers == 1
        assert report.successful == 1
        assert report.success_rate == pytest.approx(1.0)
        assert report.avg_quality == pytest.approx(0.9)

    def test_single_failure(self):
        """Single failed result — success_rate == 0, error captured."""
        r = _TR("t-2", "w-2", False, error="disk full")
        report = self.agg.aggregate([r])
        assert report.success_rate == pytest.approx(0.0)
        assert "disk full" in report.errors

    # ── 6. EU and duration calculations ───────────────────────────────────────

    def test_eu_consumed_is_sum(self):
        """eu_consumed equals the sum of all result eu_consumed values."""
        results = _make_results(3, 2, eu=2.0)
        # 3 success * 2.0 + 2 fail * 1.0 == 8.0
        report = self.agg.aggregate(results)
        assert report.eu_consumed == pytest.approx(8.0)

    def test_duration_is_max(self):
        """duration_s is the maximum across all worker durations."""
        r1 = _TR("t1", "w1", True, duration_s=1.0)
        r2 = _TR("t2", "w2", True, duration_s=5.0)
        r3 = _TR("t3", "w3", False, duration_s=3.0)
        report = self.agg.aggregate([r1, r2, r3])
        assert report.duration_s == pytest.approx(5.0)

    # ── 7. task_id resolution ─────────────────────────────────────────────────

    def test_task_id_override(self):
        """task_id argument takes precedence over result task_ids."""
        results = _make_results(2, 0)
        report = self.agg.aggregate(results, task_id="override-id")
        assert report.task_id == "override-id"

    def test_task_id_from_first_result(self):
        """task_id falls back to first result's task_id when not provided."""
        r = _TR("first-task", "w1", True)
        report = self.agg.aggregate([r])
        assert report.task_id == "first-task"

    # ── 8. created_at ─────────────────────────────────────────────────────────

    def test_created_at_is_recent(self):
        """created_at is set to a timestamp within the last second."""
        before = time.time()
        report = self.agg.aggregate([])
        after = time.time()
        assert before <= report.created_at <= after

    # ── 9. combined_output & markdown_report ─────────────────────────────────

    def test_combined_output_joins_outputs(self):
        """combined_output concatenates non-empty outputs with newlines."""
        r1 = _TR("t1", "w1", True, output="Alpha output")
        r2 = _TR("t2", "w2", True, output="Beta output")
        report = self.agg.aggregate([r1, r2])
        assert "Alpha output" in report.combined_output
        assert "Beta output" in report.combined_output

    def test_markdown_report_populated(self):
        """markdown_report is not empty after aggregate()."""
        results = _make_results(2, 1)
        report = self.agg.aggregate(results)
        assert len(report.markdown_report) > 0

    def test_avg_quality_calculation(self):
        """avg_quality averages quality_score across all workers."""
        r1 = _TR("t1", "w1", True, quality_score=0.6)
        r2 = _TR("t2", "w2", True, quality_score=1.0)
        report = self.agg.aggregate([r1, r2])
        assert report.avg_quality == pytest.approx(0.8)


# ═══════════════════════════════════════════════════════════════════════════════
# Tests — extract_key_findings()
# ═══════════════════════════════════════════════════════════════════════════════


class TestExtractKeyFindings:
    """Tests for ResultAggregator.extract_key_findings()."""

    agg = ResultAggregator()

    def test_bullet_dot(self):
        """Extracts lines starting with • bullet character."""
        out = "• Finding one\n• Finding two"
        assert "Finding one" in self.agg.extract_key_findings([out])
        assert "Finding two" in self.agg.extract_key_findings([out])

    def test_bullet_dash(self):
        """Extracts lines starting with - dash."""
        out = "- Alpha\n- Beta"
        findings = self.agg.extract_key_findings([out])
        assert "Alpha" in findings
        assert "Beta" in findings

    def test_bullet_asterisk(self):
        """Extracts lines starting with * asterisk."""
        out = "* Item A\n* Item B"
        findings = self.agg.extract_key_findings([out])
        assert "Item A" in findings

    def test_numbered_list(self):
        """Extracts lines matching numbered-list pattern."""
        out = "1. First finding\n2. Second finding"
        findings = self.agg.extract_key_findings([out])
        assert "First finding" in findings
        assert "Second finding" in findings

    def test_key_prefix(self):
        """Extracts lines starting with 'Key:'."""
        out = "Key: Important insight"
        findings = self.agg.extract_key_findings([out])
        assert "Important insight" in findings

    def test_finding_prefix(self):
        """Extracts lines starting with 'Finding:'."""
        out = "Finding: Something notable"
        findings = self.agg.extract_key_findings([out])
        assert "Something notable" in findings

    def test_result_prefix(self):
        """Extracts lines starting with 'Result:'."""
        out = "Result: Task completed"
        findings = self.agg.extract_key_findings([out])
        assert "Task completed" in findings

    def test_case_insensitive_keywords(self):
        """Keyword extraction is case-insensitive."""
        out = "key: Lower case key"
        findings = self.agg.extract_key_findings([out])
        assert "Lower case key" in findings

    def test_deduplication(self):
        """Duplicate findings are returned only once."""
        out1 = "- Same finding"
        out2 = "- Same finding"
        findings = self.agg.extract_key_findings([out1, out2])
        assert findings.count("Same finding") == 1

    def test_max_ten_items(self):
        """Returns at most 10 findings."""
        lines = "\n".join(f"- Item {i}" for i in range(20))
        findings = self.agg.extract_key_findings([lines])
        assert len(findings) <= 10

    def test_empty_outputs(self):
        """Returns empty list for empty outputs."""
        assert self.agg.extract_key_findings([]) == []

    def test_plain_text_not_extracted(self):
        """Plain text lines (not matching patterns) are ignored."""
        out = "This is just plain prose with no bullets."
        findings = self.agg.extract_key_findings([out])
        assert findings == []


# ═══════════════════════════════════════════════════════════════════════════════
# Tests — to_markdown()
# ═══════════════════════════════════════════════════════════════════════════════


class TestToMarkdown:
    """Tests for ResultAggregator.to_markdown()."""

    agg = ResultAggregator()

    def _report(self, **kw) -> AggregatedReport:
        defaults = {
            "task_id": "test-task",
            "total_workers": 3,
            "successful": 2,
            "failed": 1,
            "success_rate": 2 / 3,
            "avg_quality": 0.75,
            "combined_output": "some output",
            "markdown_report": "",
            "key_findings": ["Finding A", "Finding B"],
            "errors": ["worker failed: timeout"],
            "eu_consumed": 6.0,
            "duration_s": 4.5,
            "orchestration_metadata": {},
            "created_at": time.time(),
        }
        defaults.update(kw)
        return AggregatedReport(**defaults)

    def test_contains_header(self):
        """Markdown includes a top-level heading."""
        md = self.agg.to_markdown(self._report())
        assert "# " in md

    def test_contains_task_id(self):
        """Markdown includes the task_id."""
        md = self.agg.to_markdown(self._report(task_id="my-task"))
        assert "my-task" in md

    def test_contains_worker_counts(self):
        """Markdown includes total workers, successful, failed counts."""
        report = self._report(total_workers=5, successful=3, failed=2)
        md = self.agg.to_markdown(report)
        assert "5" in md
        assert "3" in md
        assert "2" in md

    def test_success_rate_formatted(self):
        """Markdown includes formatted success rate percentage."""
        md = self.agg.to_markdown(self._report(success_rate=0.8))
        assert "80.0%" in md

    def test_key_findings_section(self):
        """Markdown includes key findings when present."""
        md = self.agg.to_markdown(self._report(key_findings=["Alpha", "Beta"]))
        assert "Alpha" in md
        assert "Beta" in md

    def test_no_findings_section_when_empty(self):
        """No 'Key Findings' section when list is empty."""
        md = self.agg.to_markdown(self._report(key_findings=[]))
        assert "Key Findings" not in md

    def test_failed_workers_section_present(self):
        """Markdown includes failed workers section when errors exist."""
        md = self.agg.to_markdown(self._report(errors=["Error 1"]))
        assert "Failed Workers" in md
        assert "Error 1" in md

    def test_no_failed_section_when_none(self):
        """No 'Failed Workers' section when no errors."""
        md = self.agg.to_markdown(self._report(errors=[]))
        assert "Failed Workers" not in md

    def test_quality_metrics_table(self):
        """Markdown includes quality metrics table."""
        md = self.agg.to_markdown(self._report(avg_quality=0.9, eu_consumed=3.0))
        assert "Quality Metrics" in md
        assert "0.900" in md
        assert "3.00" in md

    def test_orchestration_metadata_section_when_present(self):
        """Markdown includes orchestration metadata table when provided."""
        md = self.agg.to_markdown(
            self._report(
                orchestration_metadata={
                    "worker-a": {
                        "orchestration_id": "orch-123",
                        "orchestration_target": "agent_cli:research",
                        "control_plane": "cockpit",
                    }
                }
            )
        )
        assert "## Orchestration Metadata" in md
        assert "worker-a" in md
        assert "orch-123" in md
        assert "agent_cli:research" in md
        assert "cockpit" in md

    def test_no_orchestration_metadata_section_when_empty(self):
        """Markdown omits orchestration metadata section when no data exists."""
        md = self.agg.to_markdown(self._report(orchestration_metadata={}))
        assert "## Orchestration Metadata" not in md


# ═══════════════════════════════════════════════════════════════════════════════
# Tests — to_rich_panel()
# ═══════════════════════════════════════════════════════════════════════════════


class TestToRichPanel:
    """Tests for ResultAggregator.to_rich_panel() — verifies structure."""

    agg = ResultAggregator()

    def _report(self, **kw) -> AggregatedReport:
        defaults = {
            "task_id": "panel-task",
            "total_workers": 4,
            "successful": 3,
            "failed": 1,
            "success_rate": 0.75,
            "avg_quality": 0.8,
            "combined_output": "output",
            "markdown_report": "",
            "key_findings": ["Fast result", "Clean output"],
            "errors": ["one error"],
            "eu_consumed": 8.0,
            "duration_s": 5.0,
            "orchestration_metadata": {},
            "created_at": time.time(),
        }
        defaults.update(kw)
        return AggregatedReport(**defaults)

    def test_returns_panel_instance(self):
        """to_rich_panel() returns a rich.panel.Panel."""
        from rich.panel import Panel

        panel = self.agg.to_rich_panel(self._report())
        assert isinstance(panel, Panel)

    def test_panel_title_contains_report_keyword(self):
        """Panel title contains 'Report' or 'Execution'."""
        panel = self.agg.to_rich_panel(self._report())
        title_str = str(panel.title)
        assert "Report" in title_str or "Execution" in title_str

    def test_panel_all_success_green_border(self):
        """Panel uses green border style when no failures."""
        panel = self.agg.to_rich_panel(self._report(failed=0, successful=4, success_rate=1.0))
        assert panel.border_style == "green"

    def test_panel_all_failure_red_border(self):
        """Panel uses red border style when all workers fail."""
        panel = self.agg.to_rich_panel(self._report(failed=4, successful=0, success_rate=0.0))
        assert panel.border_style == "red"

    def test_panel_mixed_yellow_border(self):
        """Panel uses yellow border when some workers fail but not all."""
        panel = self.agg.to_rich_panel(self._report(failed=1, successful=3, success_rate=0.75))
        assert panel.border_style == "yellow"

    def test_panel_renders_orchestration_metadata_summary(self):
        """Panel body includes orchestration summary for the first workers."""
        panel = self.agg.to_rich_panel(
            self._report(
                orchestration_metadata={
                    "worker-a": {
                        "orchestration_id": "orch-123",
                        "orchestration_target": "agent_cli:research",
                        "control_plane": "cockpit",
                    }
                }
            )
        )
        console = Console(record=True, width=120)
        console.print(panel)
        rendered = console.export_text()
        assert "Orchestration:" in rendered
        assert "worker-a" in rendered
        assert "agent_cli:research" in rendered
        assert "cockpit" in rendered
