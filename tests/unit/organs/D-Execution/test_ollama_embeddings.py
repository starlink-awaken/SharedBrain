import os
import sys
import pytest
from pathlib import Path
from unittest.mock import MagicMock, patch

# --- B-OS 神经接驳 ---
BOS_ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent
sys.path.insert(0, str(BOS_ROOT / "nucleus" / "Z-Spore" / "init"))
sys.path.insert(0, str(BOS_ROOT / "organs" / "D-Execution" / "organs"))

from synapse_ollama import OllamaSynapse

@pytest.fixture
def synapse():
    return OllamaSynapse(host="http://localhost:11434")

def test_ollama_embeddings_success(synapse):
    """测试 Ollama 向量嵌入生成"""
    mock_res = {
        "embedding": [0.1, 0.2, 0.3]
    }
    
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
