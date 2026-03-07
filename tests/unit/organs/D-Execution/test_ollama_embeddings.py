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
# Test Ollama Embeddings ≡ Test
# 内涵 ≝ {Test, Ollama, Embeddings}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestOllamaEmbeddings)}
# 功能 ⊢ {Test_Ollama, Ollama_Embeddings, Embeddings_Init}
# =============================================================================

import sys
from pathlib import Path
from unittest.mock import patch

import pytest

# --- B-OS 神经接驳 ---
BOS_ROOT = Path.cwd()
sys.path.insert(0, str(BOS_ROOT / "nucleus" / "Z-Spore" / "init"))
sys.path.insert(0, str(BOS_ROOT / "organs" / "D-Execution" / "organs"))

from synapse_ollama import OllamaSynapse


@pytest.fixture
def synapse():
    return OllamaSynapse(host="http://localhost:11434")


def test_ollama_embeddings_success(synapse):
    """测试 Ollama 向量嵌入生成"""
    mock_res = {"embedding": [0.1, 0.2, 0.3]}

    with patch.object(synapse, "_http_request", return_value=mock_res) as mock_http:
        result = synapse.get_embeddings("bge-m3", "test text")

        assert result["status"] == "success"
        assert result["embedding"] == [0.1, 0.2, 0.3]
        mock_http.assert_called_once()
        # 验证 URL
        args, _ = mock_http.call_args
        assert "/api/embeddings" in args[0]


def test_ollama_embeddings_error(synapse):
    """测试 Ollama 向量嵌入失败"""
    mock_res = {"status": "error", "message": "model not found"}

    with patch.object(synapse, "_http_request", return_value=mock_res):
        result = synapse.get_embeddings("invalid-model", "test")
        assert result["status"] == "error"
