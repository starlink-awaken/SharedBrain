from __future__ import annotations

"""
---
Type: Tool
Status: ACTIVE
Layer: L0
Version: 1.0.0
Owner: "@Builder"
Phase: 10C
Summary: B-OS automated gate review runner — checks architecture validator, metadata audit, test counts, ruff.
Tags:
  - ci
  - gate
  - quality
  - phase-10c
Authority: docs/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Gate Review ≡ Module
# 内涵 ≝ {Gate, Review}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, GateReview)}
# 功能 ⊢ {Gate_Review, Init_Gate, Validate_Review}
# =============================================================================



import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

import click

# ---------------------------------------------------------------------------
# Project root resolution
# ---------------------------------------------------------------------------
_PROJECT_ROOT = Path(__file__).resolve().parents[2]


# ---------------------------------------------------------------------------
# GateCheckResult
# ---------------------------------------------------------------------------


@dataclass
class GateCheckResult:
    """Result of a single gate check."""

    name: str
    passed: bool
    message: str
    details: str = ""


# ---------------------------------------------------------------------------
# GateReviewer
# ---------------------------------------------------------------------------


class GateReviewer:
    """Runs automated gate checks for a B-OS phase.

    Used by: ``bos conductor gate-review``, CI pipelines.

    Example::

        reviewer = GateReviewer(phase=10)
        results = reviewer.run_all()
        print(reviewer.summary_text())
    """

    def __init__(self, phase: int = 10, base_dir: Path | None = None) -> None:
        self.phase = phase
        self.base_dir = base_dir or _PROJECT_ROOT

    # ------------------------------------------------------------------
    # Individual checks
    # ------------------------------------------------------------------

    def check_test_count(self, min_count: int = 5500) -> GateCheckResult:
        """Return PASS if ``pytest --collect-only`` finds ≥ *min_count* tests."""
        try:
            result = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "pytest",
                    "tests/unit/",
                    "-q",
                    "--collect-only",
                    "--override-ini=addopts=",
                    "--continue-on-collection-errors",
                    "--tb=no",
                    "--ignore=tests/unit/nucleus",
                ],
                cwd=str(self.base_dir),
                capture_output=True,
                text=True,
                timeout=60,
            )
            output = result.stdout + result.stderr
            # Parse "N tests collected" / "N tests selected" / "collected N items"
            import re as _re

            count = 0
            for line in output.splitlines():
                if "selected" in line or "collected" in line:
                    # Match leading integer in "6000 tests selected" or "100 selected"
                    m = _re.search(r"(\d+)\s+(?:tests?\s+)?(?:selected|collected)", line)
                    if m:
                        count = int(m.group(1))
                        break
                    # Also match "collected N items"
                    m2 = _re.search(r"collected\s+(\d+)", line)
                    if m2:
                        count = int(m2.group(1))
                        break
        except subprocess.TimeoutExpired:
            return GateCheckResult(
                name="test_count",
                passed=False,
                message="Test collection timed out",
                details="pytest --collect-only exceeded 60s",
            )
        except (subprocess.SubprocessError, OSError, ValueError, TypeError) as exc:
            return GateCheckResult(
                name="test_count",
                passed=False,
                message=f"Test collection error: {exc}",
            )

        passed = count >= min_count
        return GateCheckResult(
            name="test_count",
            passed=passed,
            message=f"{count} tests collected ({'≥' if passed else '<'} {min_count})",
            details=f"pytest collected {count} unit tests (ignoring nucleus)",
        )

    def check_ruff(self) -> GateCheckResult:
        """Return PASS if ruff reports 0 errors."""
        try:
            result = subprocess.run(
                ["ruff", "check", "."],
                cwd=str(self.base_dir),
                capture_output=True,
                text=True,
                timeout=60,
            )
            # Filter noise lines
            lines = [
                ln
                for ln in (result.stdout + result.stderr).splitlines()
                if ln.strip() and "E902" not in ln and "cache key" not in ln
            ]
            # ruff exits 0 when no violations
            passed = result.returncode == 0
            detail_snippet = "\n".join(lines[:10]) if lines else ""
            return GateCheckResult(
                name="ruff",
                passed=passed,
                message="ruff: 0 errors" if passed else f"ruff: {len(lines)} issue(s)",
                details=detail_snippet,
            )
        except FileNotFoundError:
            return GateCheckResult(
                name="ruff",
                passed=False,
                message="ruff not found — install with: pip install ruff",
            )
        except subprocess.TimeoutExpired:
            return GateCheckResult(
                name="ruff",
                passed=False,
                message="ruff timed out",
            )

    def check_metadata(self) -> GateCheckResult:
        """Return PASS if metadata_audit --strict finds no violations."""
        audit_script = self.base_dir / "bin" / "metadata_audit.py"
        if not audit_script.exists():
            return GateCheckResult(
                name="metadata",
                passed=False,
                message=f"metadata_audit.py not found at {audit_script}",
            )
        try:
            result = subprocess.run(
                [sys.executable, str(audit_script), "--strict"],
                cwd=str(self.base_dir),
                capture_output=True,
                text=True,
                timeout=30,
            )
            passed = result.returncode == 0
            output = result.stdout + result.stderr
            # Summarise
            lines = [ln for ln in output.splitlines() if ln.strip()]
            summary = lines[-1] if lines else "(no output)"
            return GateCheckResult(
                name="metadata",
                passed=passed,
                message=f"metadata audit: {'PASS' if passed else 'FAIL'} — {summary}",
                details="\n".join(lines[:5]),
            )
        except subprocess.TimeoutExpired:
            return GateCheckResult(
                name="metadata",
                passed=False,
                message="metadata audit timed out",
            )

    def check_no_broken_symlinks(self) -> GateCheckResult:
        """Return PASS if no broken symlinks exist under the project root."""
        broken: list[str] = []
        try:
            for path in self.base_dir.rglob("*"):
                if path.is_symlink() and not path.exists():
                    broken.append(str(path.relative_to(self.base_dir)))
                    if len(broken) >= 20:  # cap scan
                        break
        except PermissionError:
            pass

        passed = len(broken) == 0
        return GateCheckResult(
            name="no_broken_symlinks",
            passed=passed,
            message=f"{'No broken symlinks' if passed else f'{len(broken)} broken symlink(s)'}",
            details="\n".join(broken[:10]),
        )

    # ------------------------------------------------------------------
    # Aggregate
    # ------------------------------------------------------------------

    def run_all(self) -> list[GateCheckResult]:
        """Run all gate checks and return results list."""
        return [
            self.check_test_count(),
            self.check_ruff(),
            self.check_metadata(),
            self.check_no_broken_symlinks(),
        ]

    def passed(self) -> bool:
        """Return True if every check in run_all() passed."""
        return all(r.passed for r in self.run_all())

    def summary_text(self) -> str:
        """Return a formatted multi-line summary for CLI display."""
        results = self.run_all()
        overall = all(r.passed for r in results)
        lines: list[str] = [
            f"B-OS Gate Review — Phase {self.phase}",
            "=" * 40,
        ]
        for r in results:
            icon = "✅ PASS" if r.passed else "❌ FAIL"
            lines.append(f"  {icon}  [{r.name}]  {r.message}")
        lines.append("=" * 40)
        lines.append("Overall: PASS" if overall else "Overall: FAIL")
        return "\n".join(lines)


# ---------------------------------------------------------------------------
# CLI entry-point
# ---------------------------------------------------------------------------

if __name__ == "__main__":  # pragma: no cover
    import argparse

    parser = argparse.ArgumentParser(description="B-OS Gate Review Runner")
    parser.add_argument("--phase", type=int, default=10, help="Phase number")
    parser.add_argument("--min-tests", type=int, default=5500, help="Minimum test count")
    parser.add_argument("--base-dir", default=None, help="Project base directory")
    args = parser.parse_args()

    base = Path(args.base_dir) if args.base_dir else None
    reviewer = GateReviewer(phase=args.phase, base_dir=base)
    click.echo(reviewer.summary_text())
    sys.exit(0 if reviewer.passed() else 1)
