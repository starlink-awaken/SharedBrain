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
# Test Mapping Engine Semantic ≡ Test
# 内涵 ≝ {Test, Mapping, Engine, Semantic}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestMappingEngineSemantic)}
# 功能 ⊢ {Test_Mapping, Mapping_Engine, Engine_Init}
# =============================================================================
import os
from unittest.mock import patch

import pytest

from tests.unit.organs._compat_loader import resolve_local_bootstrap_helper

ensure_project_root_on_sys_path = resolve_local_bootstrap_helper(__file__, __package__)

from organs.D_Execution.organs.mapping_engine import MappingEngine


@pytest.fixture
def mapper(tmp_path):
    os.environ["BOS_ROOT"] = str(tmp_path)
    # 创建 data 目录
    (tmp_path / "organs" / "D-Execution" / "data").mkdir(parents=True, exist_ok=True)
    return MappingEngine(metadata_path="organs/D-Execution/organs/mapping_engine.py")


def test_mapping_semantic_similarity(mapper):
    """测试跨域实体的语义映射"""
    source_entities = [{"entity_id": "U1", "name": "User", "type": "Entity"}]
    target_entities = [{"entity_id": "A1", "name": "Account", "type": "Entity"}]

    # 模拟向量嵌入返回
    # 假设 User 和 Account 的相似度为 0.85
    def mock_get_embeddings(model, prompt):
        if "User" in prompt:
            return {"status": "success", "embedding": [1.0, 0.0]}
        if "Account" in prompt:
            return {"status": "success", "embedding": [0.85, 0.15]}
        return {"status": "error"}

    with patch(
        "organs.D_Execution.organs.synapse_ollama.OllamaSynapse.get_embeddings",
        side_effect=mock_get_embeddings,
    ):
        mappings = mapper._map_entities_context_aware(
            source_entities, target_entities, "semantic", {}
        )

        assert len(mappings) == 1
        assert mappings[0].confidence > 0.8
        assert mappings[0].source_entity_id == "U1"
        assert mappings[0].target_entity_id == "A1"


def test_create_mapping_rejects_invalid_entities_contract(mapper):
    with pytest.raises(TypeError):
        mapper.create_mapping(
            source_domain="A",
            target_domain="B",
            source_knowledge={"entities": "not-a-list"},
            target_knowledge={"entities": []},
            mapping_type="structural",
            context={},
        )


def test_create_mapping_accepts_empty_knowledge_payloads(mapper):
    result = mapper.create_mapping(
        source_domain="A",
        target_domain="B",
        source_knowledge={"entities": [], "relations": []},
        target_knowledge={"entities": [], "relations": []},
        mapping_type="structural",
        context={},
    )
    assert result.entity_mappings == 0
    assert result.relation_mappings == 0
