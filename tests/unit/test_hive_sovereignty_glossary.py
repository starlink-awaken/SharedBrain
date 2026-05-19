from __future__ import annotations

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
# Test Hive Sovereignty Glossary ≡ Test
# 内涵 ≝ {Test, Hive, Sovereignty, Glossary}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestHiveSovereigntyGlossary)}
# 功能 ⊢ {Test_Hive, Hive_Sovereignty, Sovereignty_Init}
# =============================================================================


from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
GLOSSARY_PATH = (
    PROJECT_ROOT / "docs/25-implementation/active/20260325-hive-sovereignty-program/glossary.md"
)


def test_glossary_covers_core_hive_sovereignty_terms() -> None:
    content = GLOSSARY_PATH.read_text(encoding="utf-8")

    assert "Node Identity" in content
    assert "Cockpit Mode" in content
    assert "External Onboarding" in content
    assert "Collective Orchestration" in content
    assert "Node Assembly" in content
    assert "Lineage Record" in content


def test_glossary_freezes_key_runtime_field_names() -> None:
    content = GLOSSARY_PATH.read_text(encoding="utf-8")

    assert "controller_session_id" in content
    assert "controller_node_id" in content
    assert "onboarding_payload" in content
    assert "orchestration_payload" in content
    assert "governance_scope" in content
