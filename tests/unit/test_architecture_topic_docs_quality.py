from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Guardrails for topic architecture documents under docs/20-architecture.
Authority: docs/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Architecture Topic Docs Quality ≡ Test
# 内涵 ≝ {Test, Architecture, Topic, Docs, Quality}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestArchitectureTopicDocsQuality)}
# 功能 ⊢ {Test_Architecture, Architecture_Topic, Topic_Init}
# =============================================================================



from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

TOPIC_DOCS = [
    "docs/20-architecture/23-cognitive-injection-pipeline.md",
    "docs/20-architecture/24-autonomous-phagocytosis-loop.md",
    "docs/20-architecture/25-functional-architecture.md",
    "docs/20-architecture/26-universal-synapse-analysis.md",
    "docs/20-architecture/27-microkernel-decoupling-design.md",
    "docs/20-architecture/28-rule-matrix-architecture.md",
    "docs/20-architecture/29-universal-synapse-architecture.md",
    "docs/20-architecture/30-bos-uri-contract-protocol.md",
]


def test_architecture_topic_docs_have_real_metadata() -> None:
    for relative_path in TOPIC_DOCS:
        content = (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")
        assert "[待补充" not in content, relative_path
        assert "Type: Unknown" not in content, relative_path
        assert "Owner: '@Unassigned'" not in content, relative_path
        assert "AUTO_ADDED_METADATA" not in content, relative_path
