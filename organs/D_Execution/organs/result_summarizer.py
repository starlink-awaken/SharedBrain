from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Engineer-WS-F'
Layer: L3
Constraint: '[!!] RESULT_SUMMARIZER'
Summary: 'Aggregates and summarizes multi-worker task results into structured reports (rule-based, no LLM).'
Authority: organs/D-Execution/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# ResultSummarizer ≡ Module
# 内涵 ≝ {Summarize, Report, Extract, Confidence}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, ResultSummarizer)}
# 功能 ⊢ {Summarize_Results, Extract_Findings, Calculate_Confidence, Render_Markdown}
# =============================================================================

import json
import logging
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Literal, TypeAlias, TypedDict

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

_log = logging.getLogger(__name__)

OutputFormat: TypeAlias = Literal["markdown", "plain", "json"]


class ResultRecord(TypedDict, total=False):
    success: object
    status: object
    error: object
    exception: object
    output: object
    findings: object
    message: object
    result: object
    data: object
    content: object
    confidence: object
    quality: object
    score: object


ResultLike: TypeAlias = Mapping[str, object] | object


@dataclass
class SummaryReport:
    """Structured synthesis of multi-worker task results."""

    task_id: str
    summary: str
    success_count: int
    failure_count: int
    total_workers: int
    key_findings: list[str] = field(default_factory=list)
    confidence: float = 0.0
    output_format: OutputFormat = "markdown"
    generated_at: datetime = field(default_factory=lambda: datetime.now(UTC))


class ResultSummarizer(BaseMembrane):
    def __init__(self) -> None:
        super().__init__(metadata_path="organs/D-Execution/organs/result_summarizer.py")

    """Aggregates TaskResult list → SummaryReport without LLM (rule-based)."""

    def summarize(
        self,
        results: list[ResultLike],
        task_id: str,
        *,
        output_format: str = "markdown",
    ) -> SummaryReport:
        """Aggregate a list of task results into a SummaryReport.

        Args:
            results: List of result objects or dicts from workers.
            task_id: Identifier for the originating task.
            output_format: One of 'markdown', 'plain', 'json'.

        Returns:
            SummaryReport with aggregated statistics and findings.
        """
        total = len(results)
        success_count = 0
        failure_count = 0

        for r in results:
            ok = self._is_success(r)
            if ok:
                success_count += 1
            else:
                failure_count += 1

        confidence = self._calculate_confidence(results)
        findings = self._extract_key_findings(results)

        if total == 0:
            summary = f"Task '{task_id}' produced no results."
        elif failure_count == 0:
            summary = (
                f"Task '{task_id}' completed successfully across all {total} worker(s). "
                f"All results passed quality checks. "
                f"Confidence: {confidence:.0%}."
            )
        elif success_count == 0:
            summary = (
                f"Task '{task_id}' failed across all {total} worker(s). "
                f"No successful results were produced. "
                f"Confidence: {confidence:.0%}."
            )
        else:
            rate = success_count / total
            summary = (
                f"Task '{task_id}' completed with {success_count}/{total} workers succeeding "
                f"({rate:.0%} success rate). "
                f"{failure_count} worker(s) reported failures. "
                f"Confidence: {confidence:.0%}."
            )

        fmt: OutputFormat = (
            output_format if output_format in ("markdown", "plain", "json") else "markdown"
        )

        return SummaryReport(
            task_id=task_id,
            summary=summary,
            success_count=success_count,
            failure_count=failure_count,
            total_workers=total,
            key_findings=findings,
            confidence=confidence,
            output_format=fmt,
            generated_at=datetime.now(UTC),
        )

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _is_success(result: ResultLike) -> bool:
        """Determine whether a single result represents success."""
        if isinstance(result, Mapping):
            # Accept explicit success/status keys
            if "success" in result:
                return bool(result["success"])
            if "status" in result:
                return str(result["status"]).lower() in ("success", "ok", "done", "completed")
            # Absence of 'error'/'exception' keys counts as success
            return "error" not in result and "exception" not in result
        # For objects with a success or status attribute
        if hasattr(result, "success"):
            return bool(result.success)
        if hasattr(result, "status"):
            return str(result.status).lower() in ("success", "ok", "done", "completed")
        # Default: treat unknown objects as successful
        return True

    def _extract_key_findings(self, results: list[ResultLike]) -> list[str]:
        """Extract bullet-point findings from results.

        Looks for 'output', 'findings', 'message', 'result', 'data' keys/attrs.
        """
        findings: list[str] = []
        for i, r in enumerate(results, start=1):
            finding = self._extract_finding_from(r, worker_index=i)
            if finding:
                findings.append(finding)
        return findings

    @staticmethod
    def _extract_finding_from(result: ResultLike, *, worker_index: int) -> str | None:
        """Return a single finding string from one result object."""
        candidate_keys = ("output", "findings", "message", "result", "data", "content")
        if isinstance(result, Mapping):
            for key in candidate_keys:
                val = result.get(key)
                if val and isinstance(val, str) and val.strip():
                    return f"Worker {worker_index}: {val.strip()[:200]}"
            # Fallback: note success/failure
            status = "success" if ResultSummarizer._is_success(result) else "failure"
            return f"Worker {worker_index}: {status} (no output captured)"
        for attr in candidate_keys:
            val = getattr(result, attr, None)
            if val and isinstance(val, str) and val.strip():
                return f"Worker {worker_index}: {val.strip()[:200]}"
        return f"Worker {worker_index}: result received (type={type(result).__name__})"

    def _calculate_confidence(self, results: list[ResultLike]) -> float:
        """Compute a weighted average confidence score (0.0–1.0).

        Uses explicit 'confidence' or 'quality' fields when available,
        falls back to binary success/failure weighting.
        """
        if not results:
            return 0.0

        scores: list[float] = []
        for r in results:
            score = self._get_score(r)
            scores.append(score)

        return sum(scores) / len(scores)

    @staticmethod
    def _get_score(result: ResultLike) -> float:
        """Extract a numeric confidence/quality score from a result."""
        if isinstance(result, Mapping):
            for key in ("confidence", "quality", "score"):
                val = result.get(key)
                if isinstance(val, (int, float)):
                    return max(0.0, min(1.0, float(val)))
        else:
            for attr in ("confidence", "quality", "score"):
                val = getattr(result, attr, None)
                if isinstance(val, (int, float)):
                    return max(0.0, min(1.0, float(val)))
        # Binary fallback
        return 1.0 if ResultSummarizer._is_success(result) else 0.0

    # ------------------------------------------------------------------
    # Rendering
    # ------------------------------------------------------------------

    def to_markdown(self, report: SummaryReport) -> str:
        """Render a SummaryReport as a Markdown string."""
        lines: list[str] = [
            f"# Task Summary: `{report.task_id}`",
            "",
            f"> {report.summary}",
            "",
            "## Statistics",
            "",
            "| Metric | Value |",
            "|--------|-------|",
            f"| Total Workers | {report.total_workers} |",
            f"| Successful | {report.success_count} |",
            f"| Failed | {report.failure_count} |",
            f"| Confidence | {report.confidence:.1%} |",
            f"| Generated At | {report.generated_at.isoformat()} |",
            "",
        ]
        if report.key_findings:
            lines.append("## Key Findings")
            lines.append("")
            for finding in report.key_findings:
                lines.append(f"- {finding}")
            lines.append("")
        return "\n".join(lines)

    def to_plain(self, report: SummaryReport) -> str:
        """Render a SummaryReport as plain text."""
        lines: list[str] = [
            f"Task Summary: {report.task_id}",
            report.summary,
            "",
            f"Workers: {report.total_workers} total, "
            f"{report.success_count} success, "
            f"{report.failure_count} failed",
            f"Confidence: {report.confidence:.1%}",
        ]
        if report.key_findings:
            lines.append("\nKey Findings:")
            for finding in report.key_findings:
                lines.append(f"  • {finding}")
        return "\n".join(lines)

    def to_json(self, report: SummaryReport) -> str:
        """Render a SummaryReport as a JSON string."""
        return json.dumps(
            {
                "task_id": report.task_id,
                "summary": report.summary,
                "success_count": report.success_count,
                "failure_count": report.failure_count,
                "total_workers": report.total_workers,
                "key_findings": report.key_findings,
                "confidence": report.confidence,
                "output_format": report.output_format,
                "generated_at": report.generated_at.isoformat(),
            },
            indent=2,
        )

    def render(self, report: SummaryReport) -> str:
        """Render report according to its output_format field."""
        if report.output_format == "json":
            return self.to_json(report)
        if report.output_format == "plain":
            return self.to_plain(report)
        return self.to_markdown(report)
