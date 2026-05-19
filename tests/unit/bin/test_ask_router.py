from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Authority: bin/AGENTS.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Ask Router ≡ Test
# 内涵 ≝ {Test, Ask, Router}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestAskRouter)}
# 功能 ⊢ {Test_Ask, Ask_Router, Router_Init}
# =============================================================================



from bin.bos_cli.ask import NLRouter


class TestNLRouterCurrentProtocol:
    def setup_method(self) -> None:
        self.router = NLRouter()

    def test_health_query_uses_health_endpoint(self) -> None:
        assert self.router.route("How is the system running?") == ("GET", "/health")

    def test_balance_query_uses_bos_uri(self) -> None:
        assert self.router.route("What is my EU balance?") == (
            "POST",
            "bos://economy/ledger/balance",
        )

    def test_swarm_query_uses_bos_uri(self) -> None:
        assert self.router.route("Show me the swarm radar") == (
            "POST",
            "bos://execution/swarm/radar",
        )

    def test_task_submit_uses_bos_uri(self) -> None:
        assert self.router.route("submit task: analyze logs") == (
            "POST",
            "bos://execution/intent/digest",
        )

    def test_memory_query_uses_bos_uri(self) -> None:
        assert self.router.route("remember this fact for later") == (
            "POST",
            "bos://memory/fact_graph/query",
        )

    def test_log_query_uses_execution_log_bos_uri(self) -> None:
        assert self.router.route("show recent logs") == ("POST", "bos://execution/log")

    def test_unknown_falls_back_to_health(self) -> None:
        assert self.router.route("xyzzy plugh") == ("GET", "/health")
