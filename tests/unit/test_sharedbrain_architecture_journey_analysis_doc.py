from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def test_analysis_doc_exists_with_required_sections() -> None:
    analysis_doc = (
        PROJECT_ROOT / "docs/20-architecture/54-sharedbrain-architecture-journey-scenario-analysis.md"
    ).read_text(encoding="utf-8").lower()

    assert "# sharedbrain architecture, journey, and scenario analysis" in analysis_doc
    assert "## current-state architecture analysis" in analysis_doc
    assert "## target-state convergence analysis" in analysis_doc
    assert "## user journey" in analysis_doc
    assert "## scenario map" in analysis_doc
    assert "## convergence recommendations" in analysis_doc


def test_analysis_doc_covers_runtime_home_result_home_and_continue_loop() -> None:
    analysis_doc = (
        PROJECT_ROOT / "docs/20-architecture/54-sharedbrain-architecture-journey-scenario-analysis.md"
    ).read_text(encoding="utf-8").lower()

    assert "runtime-home" in analysis_doc
    assert "result-home" in analysis_doc
    assert "continue loop" in analysis_doc
    assert "family umbrella" in analysis_doc
    assert "sharedbrain" in analysis_doc
    assert "sibling capability substrates" in analysis_doc


def test_analysis_doc_covers_required_scenarios_and_is_routed() -> None:
    analysis_doc = (
        PROJECT_ROOT / "docs/20-architecture/54-sharedbrain-architecture-journey-scenario-analysis.md"
    ).read_text(encoding="utf-8").lower()
    architecture_index = (PROJECT_ROOT / "docs/20-architecture/README.md").read_text(
        encoding="utf-8"
    ).lower()

    assert "s1 新用户 first-success" in analysis_doc
    assert "s2 研究任务主线" in analysis_doc
    assert "s3 治理审批场景" in analysis_doc
    assert "s4 运维 / 观察场景" in analysis_doc
    assert "s5 生态扩展场景" in analysis_doc
    assert "s6 mcp / agent tool 场景" in analysis_doc
    assert "54-sharedbrain-architecture-journey-scenario-analysis.md" in architecture_index


def test_analysis_doc_remains_a_synthesis_companion() -> None:
    analysis_doc = (
        PROJECT_ROOT / "docs/20-architecture/54-sharedbrain-architecture-journey-scenario-analysis.md"
    ).read_text(encoding="utf-8").lower()

    assert "current-state architecture analysis" in analysis_doc
    assert "scenario map" in analysis_doc
    assert "convergence recommendations" in analysis_doc
    assert "result-home object truth" not in analysis_doc
