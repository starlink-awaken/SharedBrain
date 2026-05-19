from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Guardrails for public API documentation metadata quality.
Authority: docs/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Api Docs Quality ≡ Test
# 内涵 ≝ {Test, Api, Docs, Quality}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestApiDocsQuality)}
# 功能 ⊢ {Test_Api, Api_Docs, Docs_Init}
# =============================================================================



from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

API_DOCS = [
    "docs/60-api/60-bos-capabilities-catalog.md",
    "docs/60-api/64-tool-registry-and-tool-calling.md",
    "docs/60-api/65-monitoring-and-observability.md",
    "docs/60-api/66-mcp-resources-and-prompts.md",
    "docs/60-api/67-memory-api-reference.md",
]


def test_api_docs_do_not_ship_template_placeholders() -> None:
    for relative_path in API_DOCS:
        content = (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")
        assert "[待补充" not in content, relative_path
        assert "Type: Unknown" not in content, relative_path
        assert "Owner: '@Unassigned'" not in content, relative_path


def _assert_in_order(content: str, *snippets: str) -> None:
    cursor = -1
    for snippet in snippets:
        position = content.find(snippet)
        assert position != -1, snippet
        assert position > cursor, snippet
        cursor = position


def test_bos_uri_truth_pages_keep_structured_runtime_contract_guards() -> None:
    bos_uri_reference = (PROJECT_ROOT / "docs/60-api/bos-uri-v1-reference.md").read_text(
        encoding="utf-8"
    )
    contract_matrix = (
        PROJECT_ROOT / "docs/60-api/68-bos-execution-contract-matrix.md"
    ).read_text(encoding="utf-8")

    _assert_in_order(
        bos_uri_reference,
        "## 🗺️ 位置与职责",
        "## 📁 路由表",
        "## ✍️ 操作规范",
        "## ✅ 验证与测试",
        "## 1. 快速开始",
        "### 2.3 审批流程（Governance）",
    )
    assert "68-bos-execution-contract-matrix.md" in bos_uri_reference
    assert "session_auto_attach_and_gate" in bos_uri_reference
    assert "passthrough_only" in bos_uri_reference

    assert contract_matrix.startswith("---\n")
    assert "Status: FROZEN" in contract_matrix
    _assert_in_order(
        contract_matrix,
        "## Frozen control-plane matrix",
        "## Operator notes",
        "## Canonical operator journey",
    )
    assert "nucleus/Z-Microkernel/infrastructure/bos_daemon/execution_contract.py" in contract_matrix
    assert "bos://execution/swarm/governance_action" in contract_matrix
    assert "bos approval pending --limit 10" in contract_matrix
