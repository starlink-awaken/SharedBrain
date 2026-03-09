import pytest
import httpx
import json
from unittest.mock import AsyncMock, patch, MagicMock
from organs.D_Memory.organs.services.memory_sifter import MemorySifter
from organs.D_Memory.organs.holo_memory import MNode

@pytest.fixture
def sifter():
    return MemorySifter(proxy_model="qwen3.5:4b")

@pytest.fixture
def sample_nodes():
    return [
        MNode(key="k1", value="The user likes Python."),
        MNode(key="k2", value="The capital of France is Paris."),
        MNode(key="k3", value="The user is learning Rust."),
    ]

@pytest.mark.asyncio
async def test_sifter_think_and_rank_success(sifter, sample_nodes):
    # Mock Ollama response
    mock_content = {
        "message": {
            "content": "<think>\nAnalyzing node k1, k2, k3\n</think>\n<ranking>k1, k3</ranking>"
        }
    }
    
    # Create a mock response object
    mock_res = MagicMock(spec=httpx.Response)
    mock_res.status_code = 200
    mock_res.json.return_value = mock_content
    
    with patch("httpx.AsyncClient.post", new_callable=AsyncMock) as mock_post:
        mock_post.return_value = mock_res
        
        query = "What languages does the user know?"
        ranked_nodes = await sifter.sift(query, sample_nodes)
        
        assert len(ranked_nodes) == 2
        assert ranked_nodes[0].key == "k1"
        # Verify prompt contains nodes
        call_args = mock_post.call_args
        messages = call_args.kwargs["json"]["messages"]
        assert messages[0]["role"] == "system"
        assert "Cognitive Sifter" in messages[0]["content"]
        assert "k1" in messages[1]["content"]

@pytest.mark.asyncio
async def test_sifter_fallback_on_malformed_response(sifter, sample_nodes):
    mock_content = {
        "message": {
            "content": "No tags here."
        }
    }
    mock_res = MagicMock(spec=httpx.Response)
    mock_res.status_code = 200
    mock_res.json.return_value = mock_content
    
    with patch("httpx.AsyncClient.post", new_callable=AsyncMock) as mock_post:
        mock_post.return_value = mock_res
        
        ranked_nodes = await sifter.sift("test", sample_nodes)
        assert len(ranked_nodes) == len(sample_nodes)

@pytest.mark.asyncio
async def test_sifter_http_error_handling(sifter, sample_nodes):
    mock_res = MagicMock(spec=httpx.Response)
    mock_res.status_code = 500
    mock_res.text = "Internal Server Error"
    
    with patch("httpx.AsyncClient.post", new_callable=AsyncMock) as mock_post:
        mock_post.return_value = mock_res
        
        ranked_nodes = await sifter.sift("query", sample_nodes)
        assert len(ranked_nodes) == len(sample_nodes)
