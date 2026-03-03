import os
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

# --- B-OS 神经接驳 ---
BOS_ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent
sys.path.insert(0, str(BOS_ROOT / "nucleus" / "Z-Spore" / "init"))
sys.path.insert(0, str(BOS_ROOT / "organs" / "D-Execution" / "organs"))

from mapping_engine import MappingEngine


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

    with patch("synapse_ollama.OllamaSynapse.get_embeddings", side_effect=mock_get_embeddings):
        mappings = mapper._map_entities_context_aware(
            source_entities, target_entities, "semantic", {}
        )

        assert len(mappings) == 1
        assert mappings[0].confidence > 0.8
        assert mappings[0].source_entity_id == "U1"
        assert mappings[0].target_entity_id == "A1"
