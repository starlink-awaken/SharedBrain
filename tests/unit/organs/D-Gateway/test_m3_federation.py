"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test M3 Federation ≡ Test
# 内涵 ≝ {Test, M3, Federation}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, TestM3Federation)}
# 功能 ⊢ {Test_M3, M3_Federation, Federation_Init}
# =============================================================================

"""M3 Federation & Distributed Memory acceptance tests.

Covers:
  - M3-T1: FederationRouter node registry + circuit breaker + routing
  - M3-T2: RemoteSynapseProxy describe/accept/heartbeat
  - M3-T3: CrossNodeURIRouter bos://node-X/... routing
  - M3-T4: UnifiedMemoryAPI parallel query + dedup + merge
"""
import importlib.util
from importlib import import_module
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

if __package__ in {None, ""}:
    bootstrap_path = Path(__file__).with_name("bootstrap.py")
    spec = importlib.util.spec_from_file_location(
        "tests_unit_organs_bootstrap",
        bootstrap_path,
    )
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load bootstrap helper from {bootstrap_path}")
    bootstrap_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bootstrap_module)
    ensure_project_root_on_sys_path = bootstrap_module.ensure_project_root_on_sys_path
else:
    ensure_project_root_on_sys_path = import_module(
        f"{__package__}.bootstrap"
    ).ensure_project_root_on_sys_path

ensure_project_root_on_sys_path(Path(__file__).resolve().parents[4])

import pytest

# =============================================================================
# M3-T1: FederationRouter
# =============================================================================
from organs.D_Gateway.organs.federation_router import FederationRouter, _CircuitBreaker


def test_federation_router_register_and_list():
    router = FederationRouter()
    router.register_node("node-B", "http://host-b:8080", ["nlp", "vision"])
    nodes = router.list_nodes()
    assert len(nodes) == 1
    assert nodes[0].node_id == "node-B"
    assert nodes[0].endpoint == "http://host-b:8080"


def test_federation_router_unregister():
    router = FederationRouter()
    router.register_node("node-X", "http://x:9000")
    assert router.unregister_node("node-X") is True
    assert router.unregister_node("node-X") is False
    assert len(router.list_nodes()) == 0


def test_circuit_breaker_opens_after_threshold():
    cb = _CircuitBreaker()
    for _ in range(cb.FAILURE_THRESHOLD):
        cb.record_failure()
    assert cb.can_execute() is False


def test_circuit_breaker_success_resets():
    cb = _CircuitBreaker()
    for _ in range(cb.FAILURE_THRESHOLD):
        cb.record_failure()
    cb.record_success()
    assert cb.can_execute() is True


@pytest.mark.asyncio
async def test_federation_router_routes_to_node():
    """Mock HTTP client returns a receipt; verify router forwards correctly."""
    mock_client = MagicMock()
    mock_resp = MagicMock()
    mock_resp.json.return_value = {"status": "success", "receipt_id": "r-001"}
    mock_client.post = AsyncMock(return_value=mock_resp)

    router = FederationRouter(http_client=mock_client)
    router.register_node("node-B", "http://host-b:8080")

    envelope = {"payload": {"task": "test"}, "source": "node-A"}
    result = await router.route_to_node("node-B", envelope)

    assert result["status"] == "success"
    mock_client.post.assert_called_once()


@pytest.mark.asyncio
async def test_federation_router_unknown_node():
    router = FederationRouter()
    result = await router.route_to_node("ghost-node", {})
    assert result["status"] == "error"
    assert "Unknown node" in result["error"]


@pytest.mark.asyncio
async def test_federation_router_circuit_breaker_blocks():
    """After FAILURE_THRESHOLD failures, circuit breaker prevents further calls."""
    mock_client = MagicMock()
    mock_client.post = AsyncMock(side_effect=ConnectionError("refused"))

    router = FederationRouter(http_client=mock_client)
    router.register_node("flaky", "http://flaky:1")

    # Drive failures to threshold
    for _ in range(_CircuitBreaker.FAILURE_THRESHOLD):
        await router.route_to_node("flaky", {})

    # Now circuit should be open — no HTTP call
    mock_client.post.reset_mock()
    result = await router.route_to_node("flaky", {})
    assert result["status"] == "error"
    assert "Circuit breaker" in result["error"]
    mock_client.post.assert_not_called()


# =============================================================================
# M3-T2: RemoteSynapseProxy
# =============================================================================

from organs.D_Gateway.organs.cross_node_synapse import RemoteSynapseProxy


def test_remote_synapse_proxy_describe():
    router = MagicMock()
    proxy = RemoteSynapseProxy("node-B", router, cached_agent_card={"capabilities": ["nlp"]})
    card = proxy.describe()
    assert card["capabilities"] == ["nlp"]


def test_remote_synapse_proxy_accept_delegates():
    router = MagicMock()
    router.route_to_node_sync.return_value = {"status": "success", "receipt_id": "r-99"}
    proxy = RemoteSynapseProxy("node-B", router)

    envelope = {"payload": {"task": "do it"}}
    result = proxy.accept(envelope)
    assert result["status"] == "success"
    router.route_to_node_sync.assert_called_once_with("node-B", envelope)


def test_remote_synapse_proxy_synapse_id():
    proxy = RemoteSynapseProxy("node-C", MagicMock())
    assert proxy.synapse_id == "remote:node-C"


def test_remote_synapse_proxy_heartbeat_success():
    router = MagicMock()

    # health_check is a coroutine
    async def mock_health(node_id):
        return True

    router.health_check = mock_health

    proxy = RemoteSynapseProxy("node-D", router)
    ok = proxy.heartbeat()
    assert ok is True
    assert proxy.last_heartbeat > 0


def test_remote_synapse_proxy_heartbeat_failure():
    router = MagicMock()

    async def mock_health(node_id):
        return False

    router.health_check = mock_health

    proxy = RemoteSynapseProxy("node-E", router)
    ok = proxy.heartbeat()
    assert ok is False


# =============================================================================
# M3-T3: CrossNodeURIRouter
# =============================================================================

from organs.D_Execution.organs.uri_router import BosURIRouter, CrossNodeURIRouter


def test_cross_node_router_is_subclass():
    assert issubclass(CrossNodeURIRouter, BosURIRouter)


def test_cross_node_router_detects_node_prefix():
    router = CrossNodeURIRouter(federation_router=MagicMock())
    result = router.resolve_uri("bos://node-B/agent/kiro/start")
    assert result == "node:B"


def test_cross_node_router_local_uri_falls_through():
    router = CrossNodeURIRouter()
    router.register_route("agent/*/start", "worker-local")
    result = router.resolve_uri("bos://agent/foo/start")
    assert result == "worker-local"


def test_cross_node_router_no_federation_returns_none():
    router = CrossNodeURIRouter(federation_router=None)
    result = router.resolve_uri("bos://node-B/agent/x/y")
    assert result is None


def test_cross_node_router_route_cross_node():
    mock_fed = MagicMock()
    mock_fed.route_to_node_sync.return_value = {"status": "success"}
    router = CrossNodeURIRouter(federation_router=mock_fed)

    receipt = router.route_cross_node("bos://node-B/agent/kiro/start", envelope={"payload": {}})
    assert receipt["status"] == "success"
    mock_fed.route_to_node_sync.assert_called_once_with("B", {"payload": {}})


def test_cross_node_router_invalid_uri():
    router = CrossNodeURIRouter(federation_router=MagicMock())
    result = router.route_cross_node("bos://local-uri/x/y", {})
    assert result["status"] == "error"


# =============================================================================
# M3-T4: UnifiedMemoryAPI
# =============================================================================

from organs.D_Memory.organs.unified_memory_api import MemoryItem, QueryResult, UnifiedMemoryAPI


def _make_holo(items):
    holo = MagicMock()
    holo.keyword_search.return_value = items
    return holo


def _make_fact(items):
    fact = MagicMock()
    fact.query.return_value = items
    return fact


@pytest.mark.asyncio
async def test_unified_memory_api_parallel_query():
    holo = _make_holo([{"content": "holo result", "score": 0.9}])
    fact = _make_fact([{"content": "fact result", "score": 0.7}])
    api = UnifiedMemoryAPI(holo_memory=holo, fact_graph=fact)

    result = await api.query("test query")
    assert result.total == 2
    assert "holo" in result.sources
    assert "factgraph" in result.sources
    assert result.items[0].score >= result.items[1].score  # sorted by score


@pytest.mark.asyncio
async def test_unified_memory_api_deduplication():
    duplicate = {"content": "same content", "score": 0.8}
    holo = _make_holo([duplicate])
    fact = _make_fact([duplicate])
    api = UnifiedMemoryAPI(holo_memory=holo, fact_graph=fact)

    result = await api.query("q")
    assert result.total == 1  # deduplicated


@pytest.mark.asyncio
async def test_unified_memory_api_filter_by_type():
    holo = _make_holo([{"content": "holo", "score": 0.8}])
    fact = _make_fact([{"content": "fact", "score": 0.6}])
    api = UnifiedMemoryAPI(holo_memory=holo, fact_graph=fact)

    result = await api.query("q", memory_types=["holo"])
    assert all(item.source == "holo" for item in result.items)
    assert "factgraph" not in result.sources


@pytest.mark.asyncio
async def test_unified_memory_api_missing_subsystem_graceful():
    """A missing subsystem should not prevent other subsystems from returning results."""
    holo = _make_holo([{"content": "holo only", "score": 0.9}])
    api = UnifiedMemoryAPI(holo_memory=holo, fact_graph=None, nks_query_engine=None)

    result = await api.query("q")
    assert result.total == 1
    assert result.sources == ["holo"]


@pytest.mark.asyncio
async def test_unified_memory_api_subsystem_exception_skipped():
    """A subsystem that raises should not crash the entire query."""
    holo = MagicMock()
    holo.keyword_search.side_effect = RuntimeError("DB down")
    fact = _make_fact([{"content": "fact ok", "score": 0.7}])
    api = UnifiedMemoryAPI(holo_memory=holo, fact_graph=fact)

    result = await api.query("q")
    assert result.total >= 1
    # factgraph should still work
    assert "factgraph" in result.sources


def test_unified_memory_api_query_sync():
    holo = _make_holo([{"content": "sync result", "score": 0.5}])
    api = UnifiedMemoryAPI(holo_memory=holo)
    result = api.query_sync("q")
    assert isinstance(result, QueryResult)
    assert result.total >= 1


def test_memory_item_dedup_key():
    item = MemoryItem(content="  Hello World  ", source="holo")
    assert item.dedup_key() == "hello world"
