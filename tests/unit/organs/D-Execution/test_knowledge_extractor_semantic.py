import os
import sys
import pytest
from pathlib import Path
from unittest.mock import MagicMock, patch

# --- B-OS 神经接驳 ---
BOS_ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent
sys.path.insert(0, str(BOS_ROOT / "nucleus" / "Z-Spore" / "init"))
sys.path.insert(0, str(BOS_ROOT / "organs" / "D-Execution" / "organs"))

from knowledge_extractor import KnowledgeExtractor

@pytest.fixture
def extractor(tmp_path):
    os.environ["BOS_ROOT"] = str(tmp_path)
    # 创建 data 目录
    (tmp_path / "organs" / "D-Execution" / "data").mkdir(parents=True, exist_ok=True)
    return KnowledgeExtractor(metadata_path="organs/D-Execution/organs/knowledge_extractor.py")

def test_extract_entities_semantic_similarity(extractor):
    """测试基于语义相似度的实体提取"""
    text = "The CEO of Google visited the new campus."
    entity_types = ["Organization"]
    
    # 模拟向量嵌入返回
    # 假设 "Google" 的嵌入与 "Organization" 模式高度相似
    mock_embeddings = {
        "status": "success",
        "embedding": [0.9, 0.1, 0.1]
    }
    
    with patch("synapse_ollama.OllamaSynapse.get_embeddings", return_value=mock_embeddings):
        # 暂时手动触发内部私有方法以便精确测试
        entities = extractor._extract_entities_semantic(text, entity_types)
        
        # 验证是否提取到了 Google (由于 Mock 逻辑还未写，目前会失败或走老逻辑)
        # 我们期望它不仅靠硬编码，还能识别出 Google
        assert any(e["name"] == "Google" for e in entities)
        assert all(e["confidence"] > 0.5 for e in entities)
