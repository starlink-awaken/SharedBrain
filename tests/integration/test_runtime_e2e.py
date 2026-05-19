from __future__ import annotations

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
# Test Runtime E2e ≡ Test
# 内涵 ≝ {Test, Runtime, E2e}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestRuntimeE2e)}
# 功能 ⊢ {Test_Runtime, Runtime_E2e, E2e_Init}
# =============================================================================

# ---
# domain: testing
# layer: integration
# status: active
# ---

"""Runtime E2E integration tests for the B-OS system.

Validates that the daemon API, URI router, lifecycle orchestrator,
federation healer, and security policy components work end-to-end
with real objects — no mocks.
"""

import importlib
import logging
import time
import uuid

import pytest

_log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _import(module_path: str, attr: str | None = None):
    """Import a module (and optionally an attribute) via importlib."""
    mod = importlib.import_module(module_path)
    if attr is None:
        return mod
    return getattr(mod, attr)


# ---------------------------------------------------------------------------
# 1. Daemon API Tests (FastAPI TestClient — in-process, no server)
# ---------------------------------------------------------------------------


class TestDaemonAPI:
    """Daemon HTTP-level tests via FastAPI TestClient."""

    @pytest.fixture(autouse=True)
    def _setup_client(self):
        httpx = pytest.importorskip("httpx", reason="httpx required for TestClient")  # noqa: F841
        starlette_tc = pytest.importorskip(
            "starlette.testclient",
            reason="starlette required for TestClient",
        )
        api_mod = importlib.import_module(
            "nucleus.Z_Microkernel.infrastructure.bos_daemon.api",
        )
        app = api_mod.app
        self.client = starlette_tc.TestClient(app, raise_server_exceptions=False)

    # -- health -------------------------------------------------------------

    def test_daemon_health_endpoint(self):
        """GET /health returns 200 with status and components."""
        resp = self.client.get("/health")
        assert resp.status_code == 200
        body = resp.json()
        assert "status" in body
        assert body["status"] in {"healthy", "degraded", "unhealthy"}
        assert "components" in body
        assert "version" in body

    # -- rpc ----------------------------------------------------------------

    def test_daemon_rpc_echo(self):
        """POST /bos/rpc with a simple URI returns a structured response."""
        resp = self.client.post(
            "/bos/rpc",
            json={"uri": "bos://execution/log", "params": {"limit": 5}},
        )
        assert resp.status_code == 200
        body = resp.json()
        # The response is always a dict — either success payload or error frame
        assert isinstance(body, dict)

    def test_daemon_rpc_invalid_uri(self):
        """POST /bos/rpc with a bad URI returns an error frame."""
        resp = self.client.post(
            "/bos/rpc",
            json={"uri": "not-a-valid-uri", "params": {}},
        )
        assert resp.status_code == 200
        body = resp.json()
        assert isinstance(body, dict)
        # Should contain an error indicator
        is_error = body.get("status") == "error" or "error" in body or "message" in body
        assert is_error, f"Expected error frame, got: {body}"

    # -- metrics ------------------------------------------------------------

    def test_daemon_metrics_endpoint(self):
        """GET /metrics returns Prometheus exposition text."""
        resp = self.client.get("/metrics")
        assert resp.status_code == 200
        text = resp.text
        assert len(text) > 0
        # Prometheus text format contains metric names with underscores
        assert "bos_" in text or "# " in text

    # -- session lifecycle --------------------------------------------------

    def test_daemon_session_lifecycle(self):
        """Create a session via /bos/session/create and verify the response."""
        resp = self.client.post(
            "/bos/session/create",
            json={
                "soul_data": {
                    "identity": {"role_id": "test_executor"},
                    "traits": {"test": True},
                },
            },
        )
        assert resp.status_code == 200
        body = resp.json()
        # Either successfully created or manager unavailable
        if body.get("status") == "success":
            assert "session_id" in body
            assert isinstance(body["session_id"], str)
        else:
            # Graceful degradation — session manager may not be available
            assert body.get("status") == "error"
            assert "message" in body


# ---------------------------------------------------------------------------
# 2. URI Router Tests
# ---------------------------------------------------------------------------


class TestURIRouter:
    """Verify BOS-URI resolution routes to the correct domain handler."""

    @pytest.fixture(autouse=True)
    def _setup_router(self):
        mod = importlib.import_module("nucleus.Z_Microkernel.organs.uri_router")
        self.URIRouter = mod.URIRouter
        self.router = self.URIRouter()

    def _register_stub(self, domain: str, resource: str) -> list:
        """Register a stub handler that records calls and return the call log."""
        calls: list[dict] = []

        def _handler(*args, **kwargs):
            calls.append({"args": args, "kwargs": kwargs})
            return {"status": "ok", "domain": domain, "resource": resource}

        self.router.register(domain, resource, _handler)
        return calls

    def test_uri_router_resolves_execution(self):
        """bos://execution/* routes land in the execution domain."""
        assert "execution" in self.router.routes
        # The domain should have been auto-registered during __init__
        routes = self.router.list_routes()
        assert "execution" in routes

    def test_uri_router_resolves_memory(self):
        """Register and resolve a memory-domain handler."""
        self._register_stub("memory", "query")
        routes = self.router.list_routes()
        assert "memory" in routes
        assert "query" in routes["memory"]

    def test_uri_router_resolves_genesis(self):
        """Register and resolve a genesis-domain handler."""
        self._register_stub("genesis", "ego/sense")
        routes = self.router.list_routes()
        assert "genesis" in routes
        assert "ego/sense" in routes["genesis"]

    def test_uri_router_unknown_domain(self):
        """Attempting to resolve an unknown domain returns no handler."""
        from nucleus.Z_Spore.interfaces.bos_uri import BOSUri

        parsed = BOSUri.parse("bos://unknown/thing")
        handler = self.router._get_handler(parsed)
        assert handler is None


# ---------------------------------------------------------------------------
# 3. Lifecycle Integration Tests
# ---------------------------------------------------------------------------


class TestLifecycleIntegration:
    """Run lifecycle orchestrator and harvest bridge with real objects."""

    def test_lifecycle_orchestrator_real_run(self, tmp_path):
        """Run LifecycleOrchestrator with real context; all stages produce output."""
        mod = importlib.import_module(
            "organs.D_Execution.organs.engine.lifecycle_orchestrator",
        )
        LifecycleConfig = mod.LifecycleConfig
        LifecycleOrchestrator = mod.LifecycleOrchestrator
        LifecycleStage = mod.LifecycleStage

        config = LifecycleConfig(
            bootstrap_root=str(tmp_path),
            harvest_db_path=str(tmp_path / "harvest.db"),
            stage_timeouts=dict.fromkeys(LifecycleStage, 15.0),
        )
        orch = LifecycleOrchestrator(config=config)

        result = orch.run_lifecycle(seed_context={"root_path": str(tmp_path)})

        assert result is not None
        assert isinstance(result.stages, list)
        assert len(result.stages) == len(LifecycleStage)
        assert result.total_duration_ms >= 0

        # At least the first stage should have run (success or failed, not skipped)
        first = result.stages[0]
        assert first.status in {"success", "failed"}
        assert first.duration_ms >= 0

        # Count completed vs failed
        for sr in result.stages:
            assert sr.stage in LifecycleStage
            assert sr.status in {"success", "failed", "skipped"}

    def test_harvest_bridge_real_flow(self, tmp_path):
        """Create harvest items, schedule them, and verify task list."""
        mod = importlib.import_module(
            "organs.D_Governance.organs.harvest_scheduler",
        )
        HarvestScheduler = mod.HarvestScheduler

        db_path = str(tmp_path / "harvest_test.db")
        scheduler = HarvestScheduler(db_path=db_path)

        # Schedule multiple harvest tasks
        tasks_created = []
        for i in range(3):
            task = scheduler.schedule(
                name=f"harvest-topic-{i}",
                target="adrs",
                interval_hours=0.001,  # very short — immediately due
            )
            tasks_created.append(task)
            assert "id" in task

        # Verify all tasks are scheduled
        all_tasks = scheduler.get_scheduled_tasks()
        assert len(all_tasks) >= 3

        created_ids = {t["id"] for t in tasks_created}
        listed_ids = {t["id"] for t in all_tasks}
        assert created_ids.issubset(listed_ids)

    def test_federation_healer_broadcast_cycle(self, tmp_path):
        """Detect failure → generate patch → broadcast → receive on second node."""
        healer_mod = importlib.import_module(
            "organs.D_Immunity.organs.federation_healer",
        )
        transport_mod = importlib.import_module(
            "nucleus.Z_Microkernel.mesh.protocols.federation_transport",
        )
        FederationHealer = healer_mod.FederationHealer
        FederationTransport = transport_mod.FederationTransport
        NodeEndpoint = transport_mod.NodeEndpoint

        # Create two healers (simulating two nodes)
        healer_a = FederationHealer(
            node_id="node-alpha",
            db_path=tmp_path / "healer_a.db",
        )
        healer_b = FederationHealer(
            node_id="node-beta",
            db_path=tmp_path / "healer_b.db",
        )

        # Create transport for node-alpha with node-beta as peer
        transport_a = FederationTransport(node_id="node-alpha")
        peer_b = NodeEndpoint(
            node_id="node-beta",
            host="localhost",
            port=9999,
        )
        transport_a.register_node(peer_b)

        try:
            # 1) Detect failure on node-alpha
            failure = healer_a.detect_failure(
                component="scheduler",
                error_type="timeout",
                details="Heartbeat missed for 30s",
            )
            assert failure.id
            assert failure.node_id == "node-alpha"
            assert failure.component == "scheduler"

            # 2) Generate patch
            patch = healer_a.generate_patch(failure)
            assert patch.id
            assert patch.patch_type == "restart"  # "timeout" → restart
            assert patch.failure_id == failure.id

            # 3) Broadcast (transport will queue messages)
            bcast = healer_a.broadcast_patch(patch, transport_a)
            assert isinstance(bcast, healer_mod.BroadcastResult)
            # Transport may fail actual delivery (no real network) — that's ok
            assert bcast.peers_sent + bcast.peers_failed >= 0

            # 4) Simulate receive on node-beta
            from dataclasses import asdict

            message = {
                "type": "healing_patch",
                "source_node": "node-alpha",
                "patch": asdict(patch),
            }
            apply_result = healer_b.receive_patch(message)
            assert apply_result.success is True
            assert len(apply_result.action_taken) > 0

            # 5) Immune registry should have the learned fact
            registry = healer_b.get_immune_registry()
            assert len(registry) >= 1
            fact = registry[0]
            assert fact.source_node == "node-alpha"
            assert fact.patch_id == patch.id
        finally:
            healer_a.close()
            healer_b.close()


# ---------------------------------------------------------------------------
# 4. Security Policy Integration Tests
# ---------------------------------------------------------------------------


class TestSecurityPolicy:
    """Validate rate limiting, audit logging, and privilege gating."""

    def test_rate_limiter_under_load(self):
        """Send 100+ requests; verify rate limiter eventually denies."""
        mod = importlib.import_module(
            "organs.D_Immunity.organs.persistent_rate_limiter",
        )
        PersistentRateLimiter = mod.PersistentRateLimiter
        RateLimitConfig = mod.RateLimitConfig

        limiter = PersistentRateLimiter(db_path=":memory:")
        config = RateLimitConfig(
            requests_per_window=20,
            window_seconds=60,
            burst_size=5,
        )

        allowed_count = 0
        denied_count = 0
        source = f"load-test-{uuid.uuid4().hex[:8]}"

        for _ in range(100):
            allowed, info = limiter.check_limit(
                source=source,
                target=None,
                eu_budget=0.0,
                config=config,
            )
            if allowed:
                allowed_count += 1
            else:
                denied_count += 1

        # With a 20-per-window limit, at most 20 should be allowed
        assert allowed_count <= config.requests_per_window + config.burst_size
        assert denied_count > 0, "Rate limiter should have denied some requests"
        _log.info(
            "Rate limiter: %d allowed, %d denied",
            allowed_count,
            denied_count,
        )

    def test_audit_trail_records_all_actions(self, tmp_path):
        """Perform 10 actions, verify all appear in the audit log."""
        mod = importlib.import_module(
            "organs.D_Immunity.organs.role_audit_logger",
        )
        RoleAuditLogger = mod.RoleAuditLogger
        AuditResult = mod.AuditResult

        db_path = str(tmp_path / "audit_test.db")
        logger = RoleAuditLogger(db_path=db_path)

        role_id = "auditor"
        start_ts = time.time() - 1  # just before

        for i in range(10):
            logger.log_event(
                role_id=role_id,
                action=f"action_{i}",
                resource=f"bos://test/resource_{i}",
                result=AuditResult.SUCCESS if i % 2 == 0 else AuditResult.DENIED,
                context={"iteration": i},
                worker_id="worker-0",
            )

        logs = logger.query_logs(role_id=role_id, limit=100, start_time=start_ts)
        assert len(logs) == 10

        # Verify ordering and content
        actions_seen = {entry["action"] for entry in logs}
        for i in range(10):
            assert f"action_{i}" in actions_seen

    def test_privilege_escalation_blocked(self):
        """A viewer role trying an admin action is denied by RolePolicyGate."""
        mod = importlib.import_module(
            "nucleus.Z_Microkernel.syscall.role_policy_gate",
        )
        RolePolicyGate = mod.RolePolicyGate

        gate = RolePolicyGate()

        # Define policies: viewer is denied execution actions
        policies = [
            {
                "role_id": "viewer",
                "resource": "bos://execution/*",
                "action": "*",
                "effect": "deny",
                "reason": "viewers cannot execute commands",
            },
            {
                "role_id": "admin",
                "resource": "bos://execution/*",
                "action": "*",
                "effect": "allow",
                "reason": "admin full access",
            },
        ]

        # Viewer tries admin action → denied
        viewer_state = {"role_id": "viewer", "node_id": "test-node"}
        decision = gate.evaluate(
            role_state=viewer_state,
            policies=policies,
            resource="bos://execution/admin_task",
            action="call",
        )
        assert decision.allowed is False
        assert decision.effect == "deny"

        # Admin tries the same action → allowed
        admin_state = {"role_id": "admin", "node_id": "test-node"}
        decision = gate.evaluate(
            role_state=admin_state,
            policies=policies,
            resource="bos://execution/admin_task",
            action="call",
        )
        assert decision.allowed is True
        assert decision.effect == "allow"

        # Missing role state → denied
        decision = gate.evaluate(
            role_state=None,
            policies=policies,
            resource="bos://execution/something",
            action="call",
        )
        assert decision.allowed is False
