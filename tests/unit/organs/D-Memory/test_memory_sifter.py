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
async def test_sifter_advanced_ranking_and_filtering(sifter, sample_nodes):
    # Mock response with explicit thinking and subset ranking
    mock_content = {
        "message": {
            "content": """
<think>
Task is about Python.
k1: Direct match for Python. High utility.
k3: Mentions Rust, which is a language but not Python. Medium utility.
k2: Mentions Paris, unrelated. Zero utility.
</think>
<ranking>k1, k3</ranking>
"""
        }
    }
    
    mock_res = MagicMock(spec=httpx.Response)
    mock_res.status_code = 200
    mock_res.json.return_value = mock_content
    
    with patch("httpx.AsyncClient.post", new_callable=AsyncMock) as mock_post:
        mock_post.return_value = mock_res
        
        ranked_nodes = await sifter.sift("Help me with Python", sample_nodes)
        
        assert len(ranked_nodes) == 2
        assert ranked_nodes[0].key == "k1"
        assert ranked_nodes[1].key == "k3"
        # k1 was ranked 1st, k3 ranked 2nd. 
        # Original importance was 0.5. 
        # k1 utility = 1.0 -> blended = (0.5 + 1.0)/2 = 0.75
        # k3 utility = 1.0 - 1/2 = 0.5 -> blended = (0.5 + 0.5)/2 = 0.5
        assert ranked_nodes[0].importance > 0.7
        assert ranked_nodes[1].importance == 0.5

def test_sifter_report_outcome(sifter, sample_nodes):
    node = sample_nodes[0]
    node.importance = 0.5
    
    # Success scenario
    sifter.report_outcome([node], success=True, reward=1.0)
    assert node.importance == 0.55
    
    # Failure scenario
    sifter.report_outcome([node], success=False, reward=1.0)
    # 0.55 * 0.9 = 0.495 -> 0.495
    assert node.importance == 0.495
