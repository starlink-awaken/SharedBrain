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
# Test Worker Heartbeat Contract ≡ Test
# 内涵 ≝ {Test, Worker, Heartbeat, Contract}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestWorkerHeartbeatContract)}
# 功能 ⊢ {Test_Worker, Worker_Heartbeat, Heartbeat_Init}
# =============================================================================


from nucleus.Z_Spore.interfaces.synapse import parse_heartbeat_snapshot
from organs.D_Execution.organs.engine import hitl_worker as hitl_worker_module
from organs.D_Execution.organs.engine import sensor_worker as sensor_worker_module
from organs.D_Execution.organs.engine.cli_avatar_worker import CliAvatarWorker
from organs.D_Execution.organs.engine.github_sensor_worker import GitHubSensorWorker
from organs.D_Execution.organs.engine.hitl_worker import HitlWorker
from organs.D_Execution.organs.engine.notifier_worker import NotifierWorker
from organs.D_Execution.organs.engine.sensor_worker import SensorWorker
from organs.D_Execution.organs.engine.web_scraper_worker import WebScraperWorker


class _DummyRegistry:
    def register(self, _worker):
        return "synapse-001"

    def unregister(self, _synapse_id):
        return True


def test_hitl_worker_heartbeat_matches_explicit_synapse_contract(monkeypatch) -> None:
    monkeypatch.setattr(hitl_worker_module, "get_synapse_registry", lambda: _DummyRegistry())

    worker = HitlWorker("hitl", "human-review", ["approval"])
    worker.running = True
    worker.current_load = 1

    payload = worker.heartbeat()
    snapshot = parse_heartbeat_snapshot(payload)

    assert snapshot is not None
    assert payload["status"] == "healthy"
    assert payload["current_load"] == 1.0
    assert payload["active_tasks"] == 1


def test_sensor_worker_heartbeat_matches_explicit_synapse_contract(monkeypatch, tmp_path) -> None:
    monkeypatch.setattr(sensor_worker_module, "get_synapse_registry", lambda: _DummyRegistry())

    worker = SensorWorker("sensor", "watch", ["fs.watch"], str(tmp_path / "watch"))
    worker.running = True
    worker.current_load = 2

    payload = worker.heartbeat()
    snapshot = parse_heartbeat_snapshot(payload)

    assert snapshot is not None
    assert payload["status"] == "healthy"
    assert payload["current_load"] == 2.0
    assert payload["active_tasks"] == 2
    assert payload["watched_files"] == 0


def test_cli_avatar_worker_heartbeat_matches_explicit_synapse_contract() -> None:
    worker = CliAvatarWorker(
        worker_id="test-cli",
        cli_command=["echo", "ok"],
        persona="test persona",
        capabilities=["test.cli"],
    )
    worker._running = True
    worker._current_load = 3

    payload = worker.heartbeat()
    snapshot = parse_heartbeat_snapshot(payload)

    assert snapshot is not None
    assert payload["status"] == "healthy"
    assert payload["current_load"] == 3.0
    assert payload["active_tasks"] == 3


def test_github_sensor_worker_heartbeat_matches_explicit_synapse_contract() -> None:
    worker = GitHubSensorWorker(
        "github-sensor", "monitor", ["github.events"], "openai/openai"
    )
    worker.running = True
    worker.current_load = 1

    payload = worker.heartbeat()
    snapshot = parse_heartbeat_snapshot(payload)

    assert snapshot is not None
    assert payload["status"] == "healthy"
    assert payload["current_load"] == 1.0
    assert payload["active_tasks"] == 1
    assert payload["repo_watched"] == "openai/openai"


def test_notifier_worker_heartbeat_matches_explicit_synapse_contract() -> None:
    worker = NotifierWorker(
        "notifier", "notify", ["notify.send"], webhook_url="https://example.test/webhook"
    )
    worker.running = True
    worker.current_load = 2

    payload = worker.heartbeat()
    snapshot = parse_heartbeat_snapshot(payload)

    assert snapshot is not None
    assert payload["status"] == "healthy"
    assert payload["current_load"] == 2.0
    assert payload["active_tasks"] == 2
    assert payload["webhook_configured"] is True


def test_web_scraper_worker_heartbeat_matches_explicit_synapse_contract() -> None:
    worker = WebScraperWorker("scraper", "scrape", ["web.fetch"])
    worker.running = True
    worker.current_load = 3

    payload = worker.heartbeat()
    snapshot = parse_heartbeat_snapshot(payload)

    assert snapshot is not None
    assert payload["status"] == "healthy"
    assert payload["current_load"] == 3.0
    assert payload["active_tasks"] == 3
