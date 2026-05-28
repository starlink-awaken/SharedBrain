from __future__ import annotations

from pathlib import Path

from organs.D_Logos.organs.context_compiler import validate_agents_file

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PRODUCT_ARCHITECTURE = PROJECT_ROOT / "PRODUCT_ARCHITECTURE.md"


def test_product_architecture_matches_context_compiler_contract() -> None:
    result = validate_agents_file(PRODUCT_ARCHITECTURE)

    assert result.is_valid, [issue.message for issue in result.issues]
    assert not any(
        "Missing frontmatter key" in issue.message or "Missing required section" in issue.message
        for issue in result.issues
    )


def test_product_architecture_preserves_runtime_truth_sections() -> None:
    content = PRODUCT_ARCHITECTURE.read_text(encoding="utf-8")

    assert "## ✅ Runtime truth seams（当前默认真相）" in content
    assert "### runtime core default path" in content
    assert "### Memory default wiring" in content
    assert "### BOS-URI `_control_plane` / fallback matrix" in content


def test_product_architecture_stays_on_runtime_control_plane_truth() -> None:
    content = PRODUCT_ARCHITECTURE.read_text(encoding="utf-8").lower()

    assert "workspace ecosystem control plane" in content
    assert "operator home" in content
    assert "bos mcp start" in content
    assert "growth surfaces" in content
    assert "7-chakra 架构" not in content
