from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Copilot"
Layer: tests/unit
Summary: Guardrails for the semantic-to-physical architecture mapping document packet.
Authority: docs/20-architecture/40-vnext-layer-model.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Semantic Physical Mapping Docs ≡ Test
# 内涵 ≝ {Test, Semantic, Physical, Mapping, Docs}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSemanticPhysicalMappingDocs)}
# 功能 ⊢ {Test_Semantic, Semantic_Physical, Physical_Init}
# =============================================================================



from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ARCHITECTURE_PATH = PROJECT_ROOT / "ARCHITECTURE.md"
LAYER_MODEL_PATH = PROJECT_ROOT / "docs/20-architecture/40-vnext-layer-model.md"
CONTRACT_MAP_PATH = PROJECT_ROOT / "docs/20-architecture/41-hive-continuum-contract-map.md"
MAPPING_MATRIX_PATH = PROJECT_ROOT / "docs/20-architecture/42-semantic-physical-mapping-matrix.md"
SIMPLIFIED_PATH = PROJECT_ROOT / "docs/50-reference/53-architecture-simplified.md"


def test_semantic_mapping_matrix_exists_and_covers_wave1_concerns() -> None:
    content = MAPPING_MATRIX_PATH.read_text(encoding="utf-8")

    required_snippets = (
        "Multimodal Surface Mesh",
        "Continuity Plane",
        "Federation & Collective Cognition Plane",
        "Legacy Continuity Subplane",
        "Approval control-plane journey",
        "surface != truth",
        "ingress != ownership",
        "owner unique",
        "truth unique",
    )
    for snippet in required_snippets:
        assert snippet in content


def test_architecture_packet_routes_to_semantic_mapping_matrix() -> None:
    for path in (
        ARCHITECTURE_PATH,
        LAYER_MODEL_PATH,
        CONTRACT_MAP_PATH,
        SIMPLIFIED_PATH,
    ):
        content = path.read_text(encoding="utf-8")
        assert "42-semantic-physical-mapping-matrix.md" in content, path.as_posix()


def test_simplified_architecture_guide_explains_non_bijective_mapping() -> None:
    content = SIMPLIFIED_PATH.read_text(encoding="utf-8")

    assert "one-to-one" in content
    assert "not a directory remap" in content


def test_semantic_mapping_matrix_includes_wave2_cross_domain_candidates() -> None:
    content = MAPPING_MATRIX_PATH.read_text(encoding="utf-8")

    required_snippets = (
        "Knowledge & Memory Retrieval",
        "Execution & Orchestration",
        "Intelligence & Reasoning",
        "Extension & Tooling",
    )
    for snippet in required_snippets:
        assert snippet in content
