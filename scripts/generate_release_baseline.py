from __future__ import annotations

#!/usr/bin/env python3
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
# Generate Release Baseline ≡ Module
# 内涵 ≝ {Generate, Release, Baseline}
# 外延 ≝ {e | e ∈ Scripts ∧ implements(e, GenerateReleaseBaseline)}
# 功能 ⊢ {Generate_Release, Release_Baseline, Baseline_Init}
# =============================================================================

"""
generate_release_baseline.py

Generate release baseline reports in JSON and Markdown.
"""


import argparse
import json
import subprocess
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path


@dataclass
class CheckResult:
    name: str
    status: str
    detail: str


@dataclass
class ReleaseBaseline:
    version: str
    timestamp: str
    checks: list[CheckResult]
    risks: list[str]
    rollback_points: list[str]
    overall_status: str


def _repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def _load_version(repo_root: Path) -> str:
    version_file = repo_root / "version.json"
    if not version_file.exists():
        return "unknown"
    try:
        payload = json.loads(version_file.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return "unknown"
    version = payload.get("version")
    return str(version) if version else "unknown"


def _check_exists(name: str, path: Path) -> CheckResult:
    if path.exists():
        return CheckResult(name=name, status="pass", detail=f"Found: {path}")
    return CheckResult(name=name, status="fail", detail=f"Missing: {path}")


def _check_git_worktree_clean(repo_root: Path) -> CheckResult:
    try:
        result = subprocess.run(
            ["git", "--no-pager", "status", "--porcelain"],
            cwd=repo_root,
            check=False,
            capture_output=True,
            text=True,
        )
    except OSError as exc:
        return CheckResult(
            name="git-worktree-clean",
            status="warn",
            detail=f"Failed to run git status: {exc}",
        )

    if result.returncode != 0:
        detail = result.stderr.strip() or "git status returned non-zero exit code"
        return CheckResult(name="git-worktree-clean", status="warn", detail=detail)

    if result.stdout.strip():
        return CheckResult(
            name="git-worktree-clean",
            status="warn",
            detail="Working tree has uncommitted changes",
        )

    return CheckResult(
        name="git-worktree-clean",
        status="pass",
        detail="Working tree is clean",
    )


def _collect_checks(repo_root: Path) -> list[CheckResult]:
    checks = [
        _check_exists("version-file", repo_root / "version.json"),
        _check_exists("core-ci-workflow", repo_root / ".github/workflows/ci.yml"),
        _check_exists("release-workflow", repo_root / ".github/workflows/release.yml"),
        _check_exists("tests-directory", repo_root / "tests"),
        _check_git_worktree_clean(repo_root),
    ]
    return checks


def _overall_status(checks: list[CheckResult]) -> str:
    statuses = {check.status for check in checks}
    if "fail" in statuses:
        return "failed"
    if "warn" in statuses:
        return "warning"
    return "passed"


def _risks_from_checks(checks: list[CheckResult]) -> list[str]:
    risks: list[str] = []
    for check in checks:
        if check.status == "fail":
            risks.append(f"[HIGH] {check.name}: {check.detail}")
        elif check.status == "warn":
            risks.append(f"[MEDIUM] {check.name}: {check.detail}")
    if not risks:
        risks.append("No critical baseline risks detected.")
    return risks


def _rollback_points(version: str) -> list[str]:
    return [
        f"Rollback to previous stable tag before v{version} if runtime checks fail.",
        "Disable release-baseline workflow and rerun core CI for emergency stabilization.",
        "Restore last known-good release metadata from version.json in main branch.",
    ]


def _generate_report(repo_root: Path) -> ReleaseBaseline:
    version = _load_version(repo_root)
    checks = _collect_checks(repo_root)
    return ReleaseBaseline(
        version=version,
        timestamp=datetime.now(UTC).isoformat(),
        checks=checks,
        risks=_risks_from_checks(checks),
        rollback_points=_rollback_points(version),
        overall_status=_overall_status(checks),
    )


def _write_json(report: ReleaseBaseline, json_path: Path) -> None:
    payload = asdict(report)
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def _write_markdown(report: ReleaseBaseline, markdown_path: Path) -> None:
    markdown_path.parent.mkdir(parents=True, exist_ok=True)
    lines: list[str] = [
        "# Release Baseline Report",
        "",
        f"- Version: `{report.version}`",
        f"- Timestamp: `{report.timestamp}`",
        f"- Overall Status: `{report.overall_status}`",
        "",
        "## 检查结果",
        "",
        "| 检查项 | 状态 | 说明 |",
        "|---|---|---|",
    ]
    for check in report.checks:
        lines.append(f"| {check.name} | {check.status} | {check.detail} |")

    lines.extend(["", "## 风险", ""])
    for risk in report.risks:
        lines.append(f"- {risk}")

    lines.extend(["", "## 回滚建议", ""])
    for point in report.rollback_points:
        lines.append(f"- {point}")

    markdown_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate release baseline JSON and Markdown artifacts.")
    parser.add_argument(
        "--output-dir",
        default="artifacts",
        help="Output directory for generated report files (default: artifacts).",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    repo_root = _repo_root()
    output_dir = repo_root / args.output_dir

    report = _generate_report(repo_root)
    json_path = output_dir / "release-baseline.json"
    markdown_path = output_dir / "release-baseline.md"

    _write_json(report, json_path)
    _write_markdown(report, markdown_path)

    print(f"Generated JSON: {json_path}")
    print(f"Generated Markdown: {markdown_path}")
    print(f"Overall status: {report.overall_status}")


if __name__ == "__main__":
    main()
