from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Engineer-Gamma'
Layer: L3
Constraint: '[!!] RESULT_AGGREGATOR'
Summary: 'Aggregates TaskResult objects from swarm execution into structured AggregatedReport with markdown and rich rendering.'
Authority: organs/D-Execution/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# ResultAggregator ≡ Module
# 内涵 ≝ {Aggregate, Report, Render}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, ResultAggregator)}
# 功能 ⊢ {Aggregate_Results, Generate_Markdown, Extract_Findings, Render_Panel}
# =============================================================================

import logging
import re
import time
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

if TYPE_CHECKING:
    from rich.panel import Panel

_log = logging.getLogger(__name__)

# Lazy import so rich is optional at module load time
try:
    from rich.panel import Panel as _RichPanel
    from rich.text import Text as _RichText

    _RICH_AVAILABLE = True
except ImportError:  # pragma: no cover
    _RICH_AVAILABLE = False


# ─── Data Transfer Objects ────────────────────────────────────────────────────


@dataclass
class AggregatedReport:
    """Structured synthesis of all TaskResult objects from a swarm execution."""

    task_id: str
    total_workers: int
    successful: int
    failed: int
    success_rate: float
    avg_quality: float
    combined_output: str  # concatenated/merged output
    markdown_report: str  # full formatted report
    key_findings: list[str] = field(default_factory=list)  # bullet points extracted
    errors: list[str] = field(default_factory=list)  # error messages from failed workers
    eu_consumed: float = 0.0  # total energy units
    duration_s: float = 0.0  # max duration across workers
    orchestration_metadata: dict[str, dict[str, str]] = field(default_factory=dict)
    created_at: float = field(default_factory=time.time)


# ─── Aggregator ───────────────────────────────────────────────────────────────


class ResultAggregator(BaseMembrane):
    def __init__(self) -> None:
        super().__init__(metadata_path="organs/D-Execution/organs/result_aggregator.py")

    """Converts a flat list of :class:`~nucleus.Z_Spore.interfaces.swarm.TaskResult`
    objects into a rich :class:`AggregatedReport`.

    Designed to be stateless — create once and call :meth:`aggregate` as many
    times as needed.
    """

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def aggregate(self, results: list, task_id: str = "") -> AggregatedReport:
        """Aggregate *results* into a single :class:`AggregatedReport`.

        Args:
            results:  List of :class:`~nucleus.Z_Spore.interfaces.swarm.TaskResult`
                      objects (may be empty).
            task_id:  Optional override for the report's ``task_id`` field.
                      When empty, the ``task_id`` from the first result is used.

        Returns:
            A fully-populated :class:`AggregatedReport`.
        """
        total = len(results)
        successful_items = [r for r in results if getattr(r, "success", False)]
        failed_items = [r for r in results if not getattr(r, "success", False)]

        successful = len(successful_items)
        failed = len(failed_items)
        success_rate = (successful / total) if total > 0 else 0.0

        # Quality average over *all* results that have a quality score
        quality_scores = [getattr(r, "quality_score", 0.0) for r in results]
        avg_quality = (sum(quality_scores) / total) if total > 0 else 0.0

        # Energy & timing
        eu_consumed = sum(getattr(r, "eu_consumed", 0.0) for r in results)
        duration_s = max((getattr(r, "duration_s", 0.0) for r in results), default=0.0)

        # Outputs & errors
        outputs = [
            getattr(r, "output_text", "") or getattr(r, "output", "")
            for r in results
            if getattr(r, "output_text", "") or getattr(r, "output", "")
        ]
        combined_output = "\n\n".join(outputs)

        errors = [getattr(r, "error", "") for r in failed_items if getattr(r, "error", "")]

        # Key findings extracted from all successful outputs
        key_findings = self.extract_key_findings(outputs)

        # Resolve task_id
        resolved_task_id = task_id or (getattr(results[0], "task_id", "") if results else "")

        report = AggregatedReport(
            task_id=resolved_task_id,
            total_workers=total,
            successful=successful,
            failed=failed,
            success_rate=success_rate,
            avg_quality=avg_quality,
            combined_output=combined_output,
            markdown_report="",  # filled below
            key_findings=key_findings,
            errors=errors,
            eu_consumed=eu_consumed,
            duration_s=duration_s,
            created_at=time.time(),
        )
        report.markdown_report = self.to_markdown(report)
        return report

    # ------------------------------------------------------------------

    def to_markdown(self, report: AggregatedReport) -> str:
        """Render *report* as a formatted Markdown string.

        Structure:
        - Header with task summary stats
        - Success / failure badges
        - Combined findings as bullet list
        - Failed workers section (if any)
        - Quality metrics table

        Args:
            report: The :class:`AggregatedReport` to render.

        Returns:
            A multi-line Markdown string.
        """
        lines: list[str] = []

        # ── Header ────────────────────────────────────────────────────
        lines.append("# Swarm Execution Report")
        if report.task_id:
            lines.append(f"\n**Task ID:** `{report.task_id}`")
        lines.append("")

        # ── Success / failure badges ──────────────────────────────────
        success_badge = (
            f"![success](https://img.shields.io/badge/success-{report.successful}-brightgreen)"
        )
        failure_badge = f"![failed](https://img.shields.io/badge/failed-{report.failed}-red)"
        rate_pct = f"{report.success_rate * 100:.1f}%"
        lines.append(f"{success_badge}  {failure_badge}")
        lines.append("")
        lines.append("| Workers | Successful | Failed | Success Rate |")
        lines.append("|---------|------------|--------|--------------|")
        lines.append(
            f"| {report.total_workers} | {report.successful} | {report.failed} | {rate_pct} |"
        )
        lines.append("")

        # ── Key Findings ──────────────────────────────────────────────
        if report.key_findings:
            lines.append("## Key Findings")
            lines.append("")
            for finding in report.key_findings:
                # Normalise to a markdown bullet
                clean = finding.lstrip("•-* \t")
                lines.append(f"- {clean}")
            lines.append("")

        # ── Combined Output ───────────────────────────────────────────
        if report.combined_output and report.combined_output.strip():
            lines.append("## Worker Output")
            lines.append("")
            lines.append(report.combined_output.strip())
            lines.append("")

        # ── Failed Workers ────────────────────────────────────────────
        if report.errors:
            lines.append("## Failed Workers")
            lines.append("")
            for i, error in enumerate(report.errors, start=1):
                lines.append(f"{i}. ❌ `{error}`")
            lines.append("")

        if report.orchestration_metadata:
            lines.append("## Orchestration Metadata")
            lines.append("")
            lines.append("| Worker | Orchestration ID | Target | Control Plane |")
            lines.append("|--------|------------------|--------|---------------|")
            for worker_id, metadata in report.orchestration_metadata.items():
                lines.append(
                    "| "
                    f"`{worker_id}` | "
                    f"`{metadata.get('orchestration_id', '')}` | "
                    f"`{metadata.get('orchestration_target', '')}` | "
                    f"`{metadata.get('control_plane', '')}` |"
                )
            lines.append("")

        # ── Quality Metrics Table ─────────────────────────────────────
        lines.append("## Quality Metrics")
        lines.append("")
        lines.append("| Metric | Value |")
        lines.append("|--------|-------|")
        lines.append(f"| Avg Quality Score | {report.avg_quality:.3f} |")
        lines.append(f"| Total EU Consumed | {report.eu_consumed:.2f} |")
        lines.append(f"| Max Duration (s) | {report.duration_s:.2f} |")
        lines.append("")

        return "\n".join(lines)

    # ------------------------------------------------------------------

    def extract_key_findings(self, outputs: list[str]) -> list[str]:
        """Heuristic extraction of key findings from a list of output strings.

        Extracts lines that:
        - Start with ``•``, ``-``, ``*`` (bullet-style)
        - Are part of a numbered list (``1.``, ``2.`` …)
        - Begin with ``Key:``, ``Finding:``, or ``Result:``

        Returns a deduplicated list capped at **10 items**.

        Args:
            outputs: List of raw output strings from workers.

        Returns:
            List of finding strings (at most 10, deduplicated).
        """
        _BULLET_RE = re.compile(r"^[•\-\*]\s+(.+)")
        _NUMBERED_RE = re.compile(r"^\d+\.\s+(.+)")
        _KEYWORD_RE = re.compile(r"^(?:Key|Finding|Result)\s*:\s*(.+)", re.IGNORECASE)

        seen: set[str] = set()
        findings: list[str] = []

        for output in outputs:
            for raw_line in output.splitlines():
                line = raw_line.strip()
                if not line:
                    continue

                match = (
                    _BULLET_RE.match(line) or _NUMBERED_RE.match(line) or _KEYWORD_RE.match(line)
                )
                if match:
                    text = match.group(1).strip()
                    if text and text not in seen:
                        seen.add(text)
                        findings.append(text)
                        if len(findings) >= 10:
                            return findings

        return findings

    # ------------------------------------------------------------------

    def to_rich_panel(self, report: AggregatedReport) -> Panel:
        """Build a :class:`rich.panel.Panel` suitable for terminal display.

        Falls back to a plain-text string wrapper when ``rich`` is not
        installed (test-friendly).

        Args:
            report: The :class:`AggregatedReport` to render.

        Returns:
            A :class:`rich.panel.Panel` instance.
        """
        if not _RICH_AVAILABLE:  # pragma: no cover
            raise ImportError(
                "The 'rich' library is required for to_rich_panel(). "
                "Install it with: pip install rich"
            )

        # Build content
        rate_pct = f"{report.success_rate * 100:.1f}%"
        status_color = (
            "green" if report.failed == 0 else ("yellow" if report.successful > 0 else "red")
        )

        content_lines: list[str] = [
            f"[bold]Task:[/bold] {report.task_id or '(no task id)'}",
            f"[bold]Workers:[/bold] {report.total_workers}  "
            f"[green]✓ {report.successful}[/green]  "
            f"[red]✗ {report.failed}[/red]  "
            f"Rate: [{status_color}]{rate_pct}[/{status_color}]",
            f"[bold]Avg Quality:[/bold] {report.avg_quality:.3f}  "
            f"[bold]EU Consumed:[/bold] {report.eu_consumed:.2f}  "
            f"[bold]Max Duration:[/bold] {report.duration_s:.2f}s",
        ]

        if report.key_findings:
            content_lines.append("")
            content_lines.append("[bold cyan]Key Findings:[/bold cyan]")
            for finding in report.key_findings[:5]:
                content_lines.append(f"  • {finding}")

        if report.errors:
            content_lines.append("")
            content_lines.append("[bold red]Errors:[/bold red]")
            for err in report.errors[:3]:
                content_lines.append(f"  ✗ {err}")

        if report.orchestration_metadata:
            content_lines.append("")
            content_lines.append("[bold magenta]Orchestration:[/bold magenta]")
            for worker_id, metadata in list(report.orchestration_metadata.items())[:3]:
                content_lines.append(
                    "  "
                    f"{worker_id} → "
                    f"{metadata.get('orchestration_target', '')} "
                    f"({metadata.get('control_plane', 'passive')})"
                )

        text = _RichText.from_markup("\n".join(content_lines))

        title_color = (
            "green" if report.failed == 0 else ("yellow" if report.successful > 0 else "red")
        )
        title = f"[bold {title_color}]Swarm Execution Report[/bold {title_color}]"

        return _RichPanel(
            text,
            title=title,
            border_style=title_color,
            padding=(1, 2),
        )
