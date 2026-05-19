from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.1.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
Summary: Import-safe integration coverage for CliAvatarWorker message polling.
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Avatar ≡ Integration_Test
# 内涵 ≝ {CliAvatarWorker, MessageBus, Polling}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestAvatar)}
# 功能 ⊢ {Import_Safe, Receive_Task, Polling_Loop}
# =============================================================================


import asyncio
import logging

import pytest

logging.basicConfig(level=logging.INFO)

import organs.D_Execution.organs.engine.cli_avatar_worker as cli_avatar_module
from nucleus.Z_Spore.interfaces.synapse import parse_heartbeat_snapshot
from organs.D_Execution.organs.engine.cli_avatar_worker import CliAvatarWorker


@pytest.mark.asyncio
async def test_cli_avatar_worker_receives_task_without_import_side_effects(monkeypatch) -> None:
    received: list[dict] = []
    acked: list[str] = []
    heartbeat_calls: list[tuple[str, dict]] = []
    messages = [
        {
            "id": "msg-001",
            "source": "TestMaster",
            "target": "test_cli_worker_01",
            "phase": 1,
            "summary": "Say hello via CLI",
            "content": "Can you run this task?",
        }
    ]

    async def _fake_execute(self, msg: dict) -> None:
        received.append(msg)
        self._running = False

    def _fake_receive(*, target: str) -> list[dict]:
        if target == "test_cli_worker_01" and messages:
            return [messages.pop(0)]
        return []

    def _fake_ack(message_id: str) -> None:
        acked.append(message_id)

    worker = CliAvatarWorker(
        worker_id="test_cli_worker_01",
        cli_command=["echo", "[Dummy CLI Output] Processing prompt:"],
        persona="Dummy Shell Executor",
        capabilities=["sys.shell", "test.dummy"],
    )

    monkeypatch.setattr(CliAvatarWorker, "_execute_cli_task", _fake_execute, raising=True)
    monkeypatch.setattr(cli_avatar_module, "agent_receive", _fake_receive)
    monkeypatch.setattr(cli_avatar_module, "agent_ack", _fake_ack)
    original_sleep = asyncio.sleep
    monkeypatch.setattr(cli_avatar_module.asyncio, "sleep", lambda _seconds: original_sleep(0))
    monkeypatch.setattr(
        worker.registry,
        "heartbeat",
        lambda worker_id, payload: heartbeat_calls.append((worker_id, payload)),
    )

    worker._running = True
    await asyncio.wait_for(worker._polling_loop(), timeout=2)

    assert heartbeat_calls, "CliAvatarWorker polling loop never heartbeated"
    heartbeat_worker_id, heartbeat_payload = heartbeat_calls[0]
    assert heartbeat_worker_id == "test_cli_worker_01"
    assert parse_heartbeat_snapshot(heartbeat_payload) is not None
    assert heartbeat_payload["status"] == "healthy"
    assert heartbeat_payload["current_load"] == 0.0
    assert heartbeat_payload["active_tasks"] == 0
    assert acked == ["msg-001"]
    assert received, "CliAvatarWorker never received a task payload"
    assert received[0]["source"] == "TestMaster"
    assert received[0]["target"] == "test_cli_worker_01"
    assert received[0]["summary"] == "Say hello via CLI"
