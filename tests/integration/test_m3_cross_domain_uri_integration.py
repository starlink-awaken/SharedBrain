from __future__ import annotations

# ---
# domain: tests
# layer: integration
# status: active
# ---
"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Layer: tests/integration
Summary: M3 cross-domain BOS-URI integration coverage using real router registrations.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-14_holographic_routing_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test M3 Cross Domain Uri Integration ≡ Test
# 内涵 ≝ {Test, M3, Cross, Domain, Uri, Integration}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM3CrossDomainUriIntegration)}
# 功能 ⊢ {Test_M3, M3_Cross, Cross_Init}
# =============================================================================



import uuid

import pytest

from nucleus.Z_Microkernel.organs.uri_router import get_router
from organs.D_Immunity.organs import trace_analyzer

pytestmark = pytest.mark.asyncio


def _router():
    return get_router()


def _assert_success(result: dict, allowed: tuple[str, ...] = ("success", "ok")) -> None:
    assert isinstance(result, dict)
    assert result.get("status") in allowed, result


async def test_get_router_registers_m3_domains() -> None:
    routes = _router().list_routes()

    for domain in (
        "gateway",
        "memory",
        "immunity",
        "economy",
        "genesis",
        "governance",
        "monitoring",
        "logos",
    ):
        assert domain in routes, f"Missing M3 domain: {domain}"


async def test_get_router_registers_representative_m3_routes() -> None:
    routes = _router().list_routes()

    assert "amm/status" in routes["economy"]
    assert "swarm/heal" in routes["gateway"]
    assert "fact" in routes["memory"]
    assert "status" in routes["immunity"]
    assert "spore" in routes["genesis"]
    assert "committee/status" in routes["governance"]
    assert "topology/snapshot" in routes["monitoring"]
    assert "fault_tolerance/status" in routes["logos"]


async def test_economy_amm_status_returns_pool_snapshot() -> None:
    result = await _router().call("bos://economy/amm/status", {})

    _assert_success(result)
    assert "data" in result
    assert "reputation" in result["data"]


async def test_economy_ledger_balance_returns_numeric_balance() -> None:
    result = await _router().call("bos://economy/ledger/balance", {"account": "system"})

    _assert_success(result)
    assert isinstance(result["balance"], (int, float))


async def test_gateway_swarm_heal_returns_success_payload() -> None:
    result = await _router().call(
        "bos://gateway/swarm/heal",
        {
            "source_node": "m3-test-node",
            "failure_pattern": "RuntimeError in test harness",
            "context": {"file": "m3.py", "line": 42},
        },
    )

    _assert_success(result)
    assert result["healing_initiated"] is True
    assert result["source"] == "m3-test-node"


async def test_gateway_p2p_status_returns_runtime_snapshot() -> None:
    result = await _router().call("bos://gateway/p2p/status", {})

    _assert_success(result)
    assert "node_id" in result
    assert "dht_running" in result


async def test_governance_committee_status_returns_nullable_rfc() -> None:
    result = await _router().call("bos://governance/committee/status", {})

    _assert_success(result)
    assert "rfc" in result


async def test_monitoring_topology_snapshot_route_returns_snapshot() -> None:
    result = await _router().call("bos://monitoring/topology/snapshot", {})

    assert "error" not in result, result
    assert "nodes" in result
    assert "edges" in result


async def test_logos_fault_tolerance_status_route_returns_summary() -> None:
    result = await _router().call("bos://logos/fault_tolerance/status", {})

    _assert_success(result)
    assert "default_mode" in result
    assert "system_health" in result


async def test_logos_fault_tolerance_evaluate_returns_decision() -> None:
    result = await _router().call(
        "bos://logos/fault_tolerance/evaluate",
        {
            "operation": "m3-route-check",
            "severity": "medium",
            "system_health": 1.0,
            "retry_count": 0,
        },
    )

    _assert_success(result, allowed=("ok",))
    assert "allow" in result
    assert "reason" in result


async def test_immunity_status_returns_health_snapshot() -> None:
    result = await _router().call("bos://immunity/status", {})

    assert result["status"] in ("healthy", "safe_mode", "degraded")
    assert "quarantined_count" in result


async def test_immunity_check_trace_returns_health_verdict() -> None:
    result = await _router().call("bos://immunity/check_trace", {"trace_id": "m3-trace"})

    assert result["status"] == "success"
    assert result["trace_id"] == "m3-trace"
    assert isinstance(result["is_healthy"], bool)
    assert isinstance(result["is_quarantined"], bool)


async def test_immunity_check_trace_requires_trace_id() -> None:
    result = await _router().call("bos://immunity/check_trace", {})

    assert result["status"] == "error"
    assert result["is_healthy"] is False
    assert "trace_id" in result["message"]


async def test_immunity_check_trace_reports_degraded_when_analyzer_unavailable(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(trace_analyzer, "analyzer", None)

    result = await _router().call("bos://immunity/check_trace", {"trace_id": "m3-trace"})

    assert result["status"] == "degraded"
    assert result["trace_id"] == "m3-trace"
    assert result["is_healthy"] is False
    assert result["is_quarantined"] is False


async def test_memory_fact_query_returns_results() -> None:
    result = await _router().call("bos://memory/fact/query", {"pred": "implements"})

    _assert_success(result)
    assert "results" in result
    assert result["count"] >= 0


async def test_memory_fact_digest_returns_digest_metadata() -> None:
    result = await _router().call("bos://memory/fact/digest", {})

    _assert_success(result)
    assert "fingerprint" in result
    assert "stats" in result


async def test_memory_workspace_write_accepts_payload() -> None:
    key = f"m3:workspace:{uuid.uuid4().hex}"
    result = await _router().call(
        "bos://memory/workspace",
        {"action": "write", "key": key, "value": "m3-value"},
    )

    _assert_success(result)
    assert result["key"] == key


async def test_memory_gateway_invalid_token_returns_controlled_error() -> None:
    result = await _router().call(
        "bos://memory/gateway",
        {
            "uri": "bos://memory/researcher",
            "token": "invalid",
            "content": "m3",
        },
    )

    assert result["status"] == "error"
    assert "Invalid or forged memory token" in result["message"]


async def test_genesis_ego_status_returns_registered_stub_payload() -> None:
    result = await _router().call("bos://genesis/ego/status", {})

    _assert_success(result)
    assert "genesis/ego/status" in result["message"]


async def test_genesis_spore_distill_respects_high_threshold() -> None:
    result = await _router().call(
        "bos://genesis/spore/distill",
        {"eu_threshold": 10**18},
    )

    assert result["status"] == "skipped"
    assert "Insufficient EU" in result["reason"]
