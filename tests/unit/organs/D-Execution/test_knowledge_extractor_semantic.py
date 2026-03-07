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
# Test Knowledge Extractor Semantic ≡ Test
# 内涵 ≝ {Test, Knowledge, Extractor, Semantic}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestKnowledgeExtractorSemantic)}
# 功能 ⊢ {Test_Knowledge, Knowledge_Extractor, Extractor_Init}
# =============================================================================

import importlib.util
import os
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

# ── 强制加载模块 (解决路径冲突) ──────────────────────────────────


def load_module_from_path(name, path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load module {name} from {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


root_path = Path.cwd()
ke_path = root_path / "organs/D-Execution/organs/knowledge_extractor.py"

if ke_path.exists():
    KnowledgeExtractor = load_module_from_path("knowledge_extractor", ke_path).KnowledgeExtractor
else:
    # Fallback to standard import if file not found (e.g. environment difference)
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
    mock_embeddings = {"status": "success", "embedding": [0.9, 0.1, 0.1]}

    with patch("synapse_ollama.OllamaSynapse.get_embeddings", return_value=mock_embeddings):
        # 暂时手动触发内部私有方法以便精确测试
        entities = extractor._extract_entities_semantic(text, entity_types)

        # 验证是否提取到了 Google (由于 Mock 逻辑还未写，目前会失败或走老逻辑)
        # 我们期望它不仅靠硬编码，还能识别出 Google
        assert any(e["name"] == "Google" for e in entities)
        assert all(e["confidence"] > 0.5 for e in entities)
