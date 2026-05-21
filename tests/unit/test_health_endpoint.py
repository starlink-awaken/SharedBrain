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
# Test Health Endpoint ≡ Test
# 内涵 ≝ {Test, Health, Endpoint}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestHealthEndpoint)}
# 功能 ⊢ {Test_Health, Health_Endpoint, Endpoint_Init}
# =============================================================================

"""
Unit tests for /health, /health/simple, and /metrics endpoints.

Phase 1 Workstream B — B4
"""


import asyncio
import importlib
import time
from typing import Any

import pytest
from fastapi.testclient import TestClient

from nucleus.Z_Microkernel.infrastructure.bos_daemon.api import app
from nucleus.Z_Microkernel.infrastructure.bos_daemon.metrics import get_metrics_collector
from nucleus.Z_Microkernel.organs.event_store import EventStore
from nucleus.Z_Microkernel.syscall.durable_message_bridge import DurableMessageBridge

health_router = importlib.import_module(
    "nucleus.Z_Microkernel.infrastructure.bos_daemon.health.router"
)
health_heartbeat = importlib.import_module(
    "nucleus.Z_Microkernel.infrastructure.bos_daemon.health.heartbeat"
)
client = TestClient(app)

VALID_STATUSES = {"healthy", "degraded", "unhealthy"}


class _DiscoveryStub:
    def __init__(self, side_effects: list[BaseException | None] | None = None) -> None:
        self._side_effects = list(side_effects or [])
        self.calls = 0

    def register(
        self,
        bos_uri: str,
        endpoint: str,
        capabilities: dict[str, Any],
        load_score: float,
    ) -> None:
        del bos_uri, endpoint, capabilities, load_score
        self.calls += 1
        if self._side_effects:
            outcome = self._side_effects.pop(0)
            if outcome is not None:
                raise outcome


class _RouterStub:
    def __init__(
        self, status_side_effects: list[BaseException | dict[str, Any]] | None = None
    ) -> None:
        self._status_side_effects = list(status_side_effects or [])
        self.uris: list[str] = []

    def call(self, uri: str, params: dict[str, Any] | None = None):
        self.uris.append(uri)

        async def _result() -> dict[str, Any]:
            if uri == "bos://gateway/p2p/status":
                if self._status_side_effects:
                    outcome = self._status_side_effects.pop(0)
                    if isinstance(outcome, BaseException):
                        raise outcome
                    return outcome
                return {"node_count": 1}
            return {"status": "queued"}

        return _result()


class _SleepController:
    def __init__(self, *, cancel_after: int | None) -> None:
        self.calls = 0
        self.cancel_after = cancel_after

    async def __call__(self, delay: float) -> None:
        del delay
        self.calls += 1
        if self.cancel_after is not None and self.calls >= self.cancel_after:
            raise asyncio.CancelledError


class _CreateTaskRecorder:
    def __init__(self, error: BaseException | None = None) -> None:
        self.calls = 0
        self.error = error

    def __call__(self, coro: Any) -> object:
        self.calls += 1
        coro.close()
        if self.error is not None:
            raise self.error
        return object()


class _CustomDiscoveryError(Exception):
    pass


class _CustomPulseError(Exception):
    pass


def _control_plane_envelope(effect: str) -> dict[str, Any]:
    envelope: dict[str, Any] = {
        "role_state": {
            "role_id": "execution-operator",
            "binding_strategy": "on_demand",
            "current_worker": "worker-1",
            "current_task_id": "task-1",
            "session_id": "session-1",
            "last_active": "2026-03-16T00:00:00Z",
            "accumulated_load": 0.1,
            "version": 1,
        },
        "policies": [
            {
                "role_id": "execution-operator",
                "resource": "bos://execution/*",
                "action": "call",
                "effect": effect,
                "reason": "runtime policy decision",
            }
        ],
    }
    if effect == "require_approval":
        envelope["policies"][0]["required_approval_type"] = "operations"
    return envelope


def _patch_heartbeat_dependencies(
    monkeypatch: pytest.MonkeyPatch,
    *,
    discovery: _DiscoveryStub | None,
    router: _RouterStub | None,
    sleep: _SleepController,
    create_task: _CreateTaskRecorder,
) -> None:
    monkeypatch.setattr(health_heartbeat._api(), "_get_discovery", lambda: discovery)
    monkeypatch.setattr(health_heartbeat._api(), "_get_router", lambda: router)
    monkeypatch.setattr(health_heartbeat.asyncio, "sleep", sleep)
    monkeypatch.setattr(health_heartbeat.asyncio, "create_task", create_task)


# ---------------------------------------------------------------------------
# /health
# ---------------------------------------------------------------------------


def test_health_returns_200() -> None:
    """GET /health must return HTTP 200."""
    response = client.get("/health")
    assert response.status_code == 200


def test_health_has_required_fields() -> None:
    """Response must contain status, version, timestamp, and components."""
    response = client.get("/health")
    body = response.json()
    for field in ("status", "version", "timestamp", "components"):
        assert field in body, f"Missing field: {field}"


def test_health_status_values() -> None:
    """Overall status must be one of healthy / degraded / unhealthy."""
    response = client.get("/health")
    body = response.json()
    assert body["status"] in VALID_STATUSES, f"Unexpected status value: {body['status']!r}"


def test_health_components_structure() -> None:
    """components must include daemon, mcp_server, database, workers."""
    response = client.get("/health")
    components = response.json()["components"]
    for key in ("daemon", "mcp_server", "database", "workers"):
        assert key in components, f"Missing component: {key}"


def test_health_reports_event_stream_backpressure() -> None:
    """GET /health must expose event stream lag when listener queues back up."""
    from organs.D_Execution.organs.engine.event_bus import EventBus, make_event

    EventBus.reset_instance()
    try:
        bus = EventBus.get_instance()
        bus.add_listener()
        degraded_depth = int(EventBus.MAX_QUEUE_SIZE * 0.8)
        for i in range(degraded_depth):
            bus.publish(make_event("agent_started", "test", {"seq": i}))

        response = client.get("/health")
        event_stream = response.json()["components"]["event_stream"]

        assert event_stream["status"] == "degraded"
        assert event_stream["listeners"] == 1
        assert event_stream["pending_events"] == degraded_depth
        assert event_stream["max_queue_depth"] == degraded_depth
        assert event_stream["max_queue_size"] == EventBus.MAX_QUEUE_SIZE
        assert event_stream["max_queue_fill_ratio"] == pytest.approx(
            degraded_depth / EventBus.MAX_QUEUE_SIZE
        )
        assert event_stream["dropped_events_total"] == 0
    finally:
        EventBus.reset_instance()


def test_health_daemon_always_healthy() -> None:
    """daemon component must always report healthy."""
    response = client.get("/health")
    daemon = response.json()["components"]["daemon"]
    assert daemon["status"] == "healthy"


def test_health_has_metadata() -> None:
    """Response must include metadata with python_version and host."""
    response = client.get("/health")
    body = response.json()
    assert "metadata" in body
    meta = body["metadata"]
    assert "python_version" in meta
    assert "host" in meta


# ---------------------------------------------------------------------------
# /health/simple
# ---------------------------------------------------------------------------


def test_health_simple_returns_ok() -> None:
    """GET /health/simple must return 200 with {status: ok}."""
    response = client.get("/health/simple")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_health_simple_is_fast(request: pytest.FixtureRequest) -> None:
    """GET /health/simple must respond quickly, with or without pytest-benchmark."""
    if request.config.pluginmanager.hasplugin("benchmark"):
        benchmark = request.getfixturevalue("benchmark")
        result = benchmark(lambda: client.get("/health/simple"))
        assert result.status_code == 200
        return

    start = time.perf_counter()
    result = client.get("/health/simple")
    elapsed = time.perf_counter() - start
    assert result.status_code == 200
    assert elapsed < 0.5, f"/health/simple took {elapsed:.3f}s without benchmark plugin"


# ---------------------------------------------------------------------------
# /metrics
# ---------------------------------------------------------------------------


def test_metrics_placeholder() -> None:
    """GET /metrics must return 200 and contain Prometheus format text."""
    response = client.get("/metrics")
    assert response.status_code == 200
    # M3: full Prometheus format — must contain HELP/TYPE lines
    assert "# HELP" in response.text or "# TYPE" in response.text or "bos_" in response.text


def test_metrics_report_event_stream_backpressure_gauges() -> None:
    """GET /metrics must surface event stream queue depth and delivery loss."""
    from organs.D_Execution.organs.engine.event_bus import EventBus, make_event

    EventBus.reset_instance()
    try:
        bus = EventBus.get_instance()
        bus.add_listener()
        overflow = EventBus.MAX_QUEUE_SIZE + 10
        for i in range(overflow):
            bus.publish(make_event("agent_failed", "test", {"seq": i}))

        response = client.get("/metrics")

        assert response.status_code == 200
        assert "bos_event_stream_listeners 1" in response.text
        assert f"bos_event_stream_pending_events {EventBus.MAX_QUEUE_SIZE}" in response.text
        assert "bos_event_stream_saturated_listeners 1" in response.text
        assert "bos_event_stream_dropped_events_total 10" in response.text
        assert "bos_health_status 1" in response.text
    finally:
        EventBus.reset_instance()


def test_metrics_snapshot_health_degrades_when_event_stream_is_backed_up() -> None:
    """GET /bos/metrics_snapshot must reflect degraded health under queue pressure."""
    from organs.D_Execution.organs.engine.event_bus import EventBus, make_event

    EventBus.reset_instance()
    try:
        bus = EventBus.get_instance()
        bus.add_listener()
        degraded_depth = int(EventBus.MAX_QUEUE_SIZE * 0.8)
        for i in range(degraded_depth):
            bus.publish(make_event("agent_started", "test", {"seq": i}))

        response = client.get("/bos/metrics_snapshot")
        body = response.json()

        assert response.status_code == 200
        assert body["health"]["status"] == "degraded"
        assert body["event_stream"]["max_queue_depth"] == degraded_depth
        assert body["event_stream"]["max_queue_fill_ratio"] == pytest.approx(
            degraded_depth / EventBus.MAX_QUEUE_SIZE
        )
    finally:
        EventBus.reset_instance()


def test_metrics_snapshot_reports_control_plane_block_rate(monkeypatch: pytest.MonkeyPatch) -> None:
    import nucleus.Z_Microkernel.infrastructure.bos_daemon.api as daemon_api
    import nucleus.Z_Microkernel.infrastructure.bos_daemon.control_plane as daemon_control_plane

    class _RouterStub:
        @classmethod
        async def call(cls, uri: str, params: dict | None = None):
            return {"status": "success", "uri": uri, "params": params or {}}

    collector = daemon_control_plane._api.get_metrics_collector()
    baseline_gate_total = collector.get_counter_sum("bos_control_plane_gate_decisions_total")
    baseline_blocked_total = collector.get_counter_sum("bos_control_plane_governance_blocks_total")
    baseline_allow = collector.get_value(
        "bos_control_plane_gate_decisions_total",
        labels={"outcome": "allowed"},
    )
    baseline_approval = collector.get_value(
        "bos_control_plane_governance_blocks_total",
        labels={"block_type": "approval_required"},
    )

    monkeypatch.setattr(daemon_api, "_get_router", lambda: _RouterStub)

    allow_response = client.post(
        "/bos/rpc",
        json={
            "uri": "bos://execution/task/list",
            "params": {"_control_plane": _control_plane_envelope("allow")},
        },
    )
    approval_response = client.post(
        "/bos/rpc",
        json={
            "uri": "bos://execution/task/list",
            "params": {"_control_plane": _control_plane_envelope("require_approval")},
        },
    )

    assert allow_response.status_code == 200
    assert approval_response.status_code == 202

    metrics_snapshot = client.get("/bos/metrics_snapshot")
    body = metrics_snapshot.json()
    gate = body["control_plane"]["gate"]

    delta_decisions = gate["decisions_total"] - baseline_gate_total
    delta_blocked = gate["blocked_total"] - baseline_blocked_total
    assert delta_decisions >= 2.0
    assert delta_blocked >= 1.0
    assert delta_blocked <= delta_decisions
    assert (
        collector.get_value("bos_control_plane_gate_decisions_total", labels={"outcome": "allowed"})
        - baseline_allow
    ) >= 1.0
    assert (
        collector.get_value(
            "bos_control_plane_governance_blocks_total",
            labels={"block_type": "approval_required"},
        )
        - baseline_approval
    ) >= 1.0
    assert 0.0 <= gate["block_rate"] <= 1.0


def test_status_reports_control_plane_queue_retry_and_failure_classes(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import nucleus.Z_Microkernel.infrastructure.bos_daemon.api as daemon_api

    bridge = DurableMessageBridge(EventStore())
    monkeypatch.setattr(daemon_api, "_get_control_plane_bridge", lambda: bridge)

    bridge.stage_delivery(
        source_id="control-plane:daemon-gate",
        target_id="governance:approval-router",
        topic="control_plane.proposals",
        payload={"proposal_id": "queued-proposal"},
    )
    retry_outbox, _ = bridge.stage_delivery(
        source_id="control-plane:daemon-gate",
        target_id="governance:approval-router",
        topic="control_plane.proposals",
        payload={"proposal_id": "retry-proposal"},
    )
    bridge.retry_delivery(
        message_id=retry_outbox["message_id"],
        target_id="governance:approval-router",
        reason="transient timeout",
        attempt_count=2,
        max_attempts=5,
        retry_after_s=30.0,
    )
    bridge.move_to_dead_letter(
        message_id=retry_outbox["message_id"],
        target_id="governance:approval-router",
        reason="policy_timeout",
    )

    status_response = client.get("/status")
    assert status_response.status_code == 200
    status_payload = status_response.json()
    observability = status_payload["components"]["control_plane"]["observability"]

    assert observability["queue"]["pending_proposals"] == 1
    assert observability["queue"]["oldest_pending_age_seconds"] >= 0
    assert observability["retries"]["total"] == 1
    assert observability["retries"]["max_attempt_count"] == 2
    assert observability["failures"]["total_dead_letters"] == 1
    assert observability["failures"]["classes"]["policy_timeout"] == 1

    metrics_snapshot = client.get("/bos/metrics_snapshot").json()
    control_plane_metrics = metrics_snapshot["control_plane"]
    assert control_plane_metrics["queue"]["pending_proposals"] == pytest.approx(1.0)
    assert control_plane_metrics["retries"]["total"] == pytest.approx(1.0)
    assert control_plane_metrics["failures"]["total_dead_letters"] == pytest.approx(1.0)
    assert control_plane_metrics["failures"]["classes"]["policy_timeout"] == 1


def test_update_live_gauges_resets_missing_failure_class_labels(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    collector = get_metrics_collector()
    monkeypatch.setattr(
        health_router,
        "_check_workers",
        lambda: {"status": "healthy", "active_count": 0},
    )
    monkeypatch.setattr(
        health_router,
        "_load_event_stream_snapshot",
        lambda: {
            "status": "active",
            "health": "healthy",
            "listeners": 0,
            "max_listeners": 0,
            "pending_events": 0,
            "max_queue_depth": 0,
            "max_queue_size": 1,
            "max_queue_fill_ratio": 0.0,
            "saturated_listeners": 0,
            "dropped_events_total": 0,
            "delivery_loss_detected": False,
        },
    )
    monkeypatch.setattr(
        health_router,
        "_check_daemon_runtime",
        lambda uptime: {"status": "healthy", "uptime_seconds": uptime},
    )
    monkeypatch.setattr(health_router, "_check_mcp_server", lambda: {"status": "healthy"})
    monkeypatch.setattr(health_router, "_check_database", lambda: {"status": "healthy"})

    postures = iter(
        [
            {
                "status": "healthy",
                "observability": {
                    "queue": {},
                    "retries": {},
                    "failures": {
                        "total_dead_letters": 3,
                        "classes": {"policy_timeout": 2, "network_error": 1},
                    },
                    "gate": {},
                },
            },
            {
                "status": "healthy",
                "observability": {
                    "queue": {},
                    "retries": {},
                    "failures": {
                        "total_dead_letters": 3,
                        "classes": {"policy_timeout": 3},
                    },
                    "gate": {},
                },
            },
        ]
    )
    monkeypatch.setattr(health_router, "_check_control_plane_posture", lambda: next(postures))

    health_router._update_live_gauges()
    assert collector.get_value(
        "bos_control_plane_failure_class_total",
        labels={"failure_class": "network_error"},
    ) == pytest.approx(1.0)

    health_router._update_live_gauges()
    assert collector.get_value(
        "bos_control_plane_failure_class_total",
        labels={"failure_class": "policy_timeout"},
    ) == pytest.approx(3.0)
    assert collector.get_value(
        "bos_control_plane_failure_class_total",
        labels={"failure_class": "network_error"},
    ) == pytest.approx(0.0)

# ---------------------------------------------------------------------------
# heartbeat_loop
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_heartbeat_loop_tolerates_oserror_during_discovery_registration_and_still_dispatches_pulse(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    discovery = _DiscoveryStub([OSError("discovery db locked")])
    router = _RouterStub()
    sleep = _SleepController(cancel_after=20)
    create_task = _CreateTaskRecorder()
    _patch_heartbeat_dependencies(
        monkeypatch,
        discovery=discovery,
        router=router,
        sleep=sleep,
        create_task=create_task,
    )

    with pytest.raises(asyncio.CancelledError):
        await health_heartbeat.heartbeat_loop()

    assert discovery.calls == 20
    assert router.uris.count("bos://gateway/p2p/status") == 20
    assert router.uris.count("bos://genesis/ego/spark") == 1
    assert create_task.calls == 1


@pytest.mark.asyncio
async def test_heartbeat_loop_does_not_swallow_custom_discovery_registration_exceptions(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    discovery = _DiscoveryStub([_CustomDiscoveryError("discovery exploded")])
    router = _RouterStub()
    sleep = _SleepController(cancel_after=1)
    create_task = _CreateTaskRecorder()
    _patch_heartbeat_dependencies(
        monkeypatch,
        discovery=discovery,
        router=router,
        sleep=sleep,
        create_task=create_task,
    )

    with pytest.raises(_CustomDiscoveryError, match="discovery exploded"):
        await health_heartbeat.heartbeat_loop()

    assert discovery.calls == 1
    assert router.uris == []
    assert create_task.calls == 0


@pytest.mark.asyncio
async def test_heartbeat_loop_tolerates_supported_router_status_failures_and_still_dispatches_pulse(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    router = _RouterStub([OSError("router offline")])
    sleep = _SleepController(cancel_after=20)
    create_task = _CreateTaskRecorder()
    _patch_heartbeat_dependencies(
        monkeypatch,
        discovery=None,
        router=router,
        sleep=sleep,
        create_task=create_task,
    )

    with pytest.raises(asyncio.CancelledError):
        await health_heartbeat.heartbeat_loop()

    assert router.uris.count("bos://gateway/p2p/status") == 20
    assert router.uris.count("bos://genesis/ego/spark") == 1
    assert create_task.calls == 1


@pytest.mark.asyncio
async def test_heartbeat_loop_tolerates_malformed_router_status_payload_and_still_dispatches_pulse(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    router = _RouterStub([object()])
    sleep = _SleepController(cancel_after=20)
    create_task = _CreateTaskRecorder()
    _patch_heartbeat_dependencies(
        monkeypatch,
        discovery=None,
        router=router,
        sleep=sleep,
        create_task=create_task,
    )

    with pytest.raises(asyncio.CancelledError):
        await health_heartbeat.heartbeat_loop()

    assert router.uris.count("bos://gateway/p2p/status") == 20
    assert router.uris.count("bos://genesis/ego/spark") == 1
    assert create_task.calls == 1


@pytest.mark.asyncio
async def test_heartbeat_loop_does_not_swallow_custom_pulse_dispatch_exceptions(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    router = _RouterStub()
    sleep = _SleepController(cancel_after=25)
    create_task = _CreateTaskRecorder(_CustomPulseError("pulse dispatch exploded"))
    _patch_heartbeat_dependencies(
        monkeypatch,
        discovery=None,
        router=router,
        sleep=sleep,
        create_task=create_task,
    )

    with pytest.raises(_CustomPulseError, match="pulse dispatch exploded"):
        await health_heartbeat.heartbeat_loop()

    assert router.uris.count("bos://gateway/p2p/status") == 20
    assert router.uris.count("bos://genesis/ego/spark") == 1
    assert create_task.calls == 1


@pytest.mark.asyncio
async def test_heartbeat_loop_tolerates_typeerror_at_pulse_scheduling_boundary_and_continues(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    router = _RouterStub()
    sleep = _SleepController(cancel_after=21)
    create_task = _CreateTaskRecorder(TypeError("a coroutine was expected"))
    _patch_heartbeat_dependencies(
        monkeypatch,
        discovery=None,
        router=router,
        sleep=sleep,
        create_task=create_task,
    )

    with pytest.raises(asyncio.CancelledError):
        await health_heartbeat.heartbeat_loop()

    assert router.uris.count("bos://gateway/p2p/status") == 21
    assert router.uris.count("bos://genesis/ego/spark") == 1
    assert create_task.calls == 1
