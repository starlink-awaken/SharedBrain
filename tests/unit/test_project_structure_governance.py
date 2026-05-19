from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Copilot"
Layer: tests/unit
Summary: Guard repository structure governance for docs, analysis, and runtime logs.
Authority: AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Project Structure Governance ≡ Test
# 内涵 ≝ {Test, Project, Structure, Governance}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestProjectStructureGovernance)}
# 功能 ⊢ {Test_Project, Project_Structure, Structure_Init}
# =============================================================================



import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _docs_routes() -> set[str]:
    agents = (PROJECT_ROOT / "docs" / "AGENTS.md").read_text(encoding="utf-8")
    routes = set()
    for line in agents.splitlines():
        match = re.match(r"\|\s*`([^`]+/)`\s*\|", line)
        if match:
            routes.add(match.group(1).rstrip("/"))
    return routes


def test_docs_route_table_matches_top_level_directories() -> None:
    """docs/AGENTS.md should route to real top-level docs directories only."""
    exempt = {".omc", "_assets"}
    actual = {
        path.name
        for path in (PROJECT_ROOT / "docs").iterdir()
        if path.is_dir() and path.name not in exempt
    }

    documented = _docs_routes()

    assert documented == actual


def test_nested_reports_navigators_reference_existing_docs_path() -> None:
    """Nested docs navigators must not point at removed historical route names."""
    navigator_paths = [
        PROJECT_ROOT / "docs" / "99-internal" / "01-reports" / "AGENTS.md",
        PROJECT_ROOT / "docs" / "99-internal" / "01-reports" / "README.md",
    ]
    navigator = "\n".join(path.read_text(encoding="utf-8") for path in navigator_paths)

    assert "docs/15-research" not in navigator
    assert "docs/99-internal/01-reports" in navigator


def test_analysis_root_only_contains_domain_index_reports() -> None:
    """analysis/ root should not accumulate uppercase report snapshots."""
    disallowed = [
        "COMPREHENSIVE_ANALYSIS_SUMMARY.md",
        "PART1_ARCHITECTURE_DEEP_ANALYSIS.md",
        "PART2_SCENARIOS_DEEP_ANALYSIS.md",
        "PART3_BUSINESS_PROCESS_DEEP_ANALYSIS.md",
        "SYSTEM_FUNCTION_ANALYSIS_REPORT.md",
        "longevity_first_principles.md",
    ]

    present = [name for name in disallowed if (PROJECT_ROOT / "analysis" / name).exists()]

    assert not present, "Move analysis root reports into analysis/reports/: " + ", ".join(present)


def test_analysis_deliverables_do_not_shadow_root_canonical_docs() -> None:
    """Root canonical docs should not be duplicated under analysis/deliverables."""
    shadow_copies = [
        PROJECT_ROOT / "analysis" / "deliverables" / "docs/archive/root_cleanup_20260428/FEATURES_OVERVIEW.md",
        PROJECT_ROOT / "analysis" / "deliverables" / "docs/archive/root_cleanup_20260428/PRODUCT_ARCHITECTURE.md",
    ]

    present = [path.as_posix() for path in shadow_copies if path.exists()]

    assert not present, "Remove shadow copies of root canonical docs: " + ", ".join(present)


def test_dead_log_placeholders_are_removed() -> None:
    """Empty one-off scan placeholders should not stay in analysis/analysis/logs/."""
    dead_files = [
        PROJECT_ROOT / "logs" / "global_debt_scan.txt",
    ]

    present = [path.as_posix() for path in dead_files if path.exists()]

    assert not present, "Remove dead log placeholders: " + ", ".join(present)


def test_historical_work_dirs_are_not_kept_at_repository_root() -> None:
    """Historical reviews, week-one artifacts, and duplicate conductor plans are archived."""
    disallowed_root_paths = [
        PROJECT_ROOT / "reviews",
        PROJECT_ROOT / "week1",
        PROJECT_ROOT / "plan" / "conductor",
    ]
    expected_archive_paths = [
        PROJECT_ROOT / "analysis" / "reviews" / "architecture-layer-review.md",
        PROJECT_ROOT / "docs" / "99-internal" / "04-archive" / "week1" / "progress_tracker.md",
        PROJECT_ROOT / "conductor" / "tracks" / "complex_scenario_fixes_20260426" / "plan.md",
        PROJECT_ROOT / "conductor" / "tracks" / "product_architecture_reorg_20260427" / "plan.md",
    ]

    present = [path.as_posix() for path in disallowed_root_paths if path.exists()]
    missing = [path.as_posix() for path in expected_archive_paths if not path.exists()]

    assert not present, "Move historical work dirs out of root: " + ", ".join(present)
    assert not missing, "Expected archived work assets are missing: " + ", ".join(missing)
