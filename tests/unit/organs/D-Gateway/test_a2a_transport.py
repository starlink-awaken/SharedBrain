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
# Test A2a Transport ≡ Test
# 内涵 ≝ {Test, A2a, Transport}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, TestA2aTransport)}
# 功能 ⊢ {Test_A2a, A2a_Transport, Transport_Init}
# =============================================================================

"""Unit tests for organs.D_Gateway.organs.a2a_transport."""


import threading
import time
import unittest
from unittest.mock import MagicMock, patch

from organs.D_Gateway.organs.a2a_transport import A2ATransport


class TestA2ATransportInstantiation(unittest.TestCase):
    def test_transport_instantiation(self) -> None:
        transport = A2ATransport()
        self.assertIsInstance(transport, A2ATransport)
        self.assertEqual(transport._counter, 0)
        self.assertEqual(transport._inboxes, {})


class TestA2ATransportSendReceive(unittest.TestCase):
    def setUp(self) -> None:
        self.transport = A2ATransport()

    def test_send_and_receive_message(self) -> None:
        receipt = self.transport.send_message("agent_b", {"cmd": "ping"})
        self.assertEqual(receipt["status"], "delivered")
        self.assertEqual(receipt["target"], "agent_b")

        msg = self.transport.receive_message("agent_b", timeout=1.0)
        self.assertIsNotNone(msg)
        self.assertEqual(msg["payload"]["cmd"], "ping")  # type: ignore[index]
        self.assertEqual(msg["msg_id"], receipt["msg_id"])  # type: ignore[index]

    def test_receive_from_empty_queue_returns_none(self) -> None:
        result = self.transport.receive_message("ghost_agent", timeout=0.05)
        self.assertIsNone(result)

    def test_message_timeout_returns_none(self) -> None:
        start = time.monotonic()
        result = self.transport.receive_message("no_messages_here", timeout=0.1)
        elapsed = time.monotonic() - start
        self.assertIsNone(result)
        # Should have waited at least 0.1 s but not much more
        self.assertGreaterEqual(elapsed, 0.08)

    def test_send_increments_message_id(self) -> None:
        r1 = self.transport.send_message("agent_x", {"n": 1})
        r2 = self.transport.send_message("agent_x", {"n": 2})
        r3 = self.transport.send_message("agent_x", {"n": 3})

        ids = {r1["msg_id"], r2["msg_id"], r3["msg_id"]}
        # All three must be distinct
        self.assertEqual(len(ids), 3)
        # Counter is monotonically increasing (numeric prefix)
        c1 = int(r1["msg_id"].split("_")[1])
        c2 = int(r2["msg_id"].split("_")[1])
        c3 = int(r3["msg_id"].split("_")[1])
        self.assertLess(c1, c2)
        self.assertLess(c2, c3)


class TestA2ATransportBroadcast(unittest.TestCase):
    def setUp(self) -> None:
        self.transport = A2ATransport()

    def test_broadcast_to_multiple_agents(self) -> None:
        agents = ["alpha", "beta", "gamma"]
        receipts = self.transport.broadcast({"event": "tick"}, agents)

        self.assertEqual(len(receipts), 3)
        for agent, receipt in zip(agents, receipts, strict=True):
            self.assertEqual(receipt["status"], "delivered")
            self.assertEqual(receipt["target"], agent)

            msg = self.transport.receive_message(agent, timeout=1.0)
            self.assertIsNotNone(msg)
            self.assertEqual(msg["payload"]["event"], "tick")  # type: ignore[index]

    def test_broadcast_returns_all_receipts(self) -> None:
        receipts = self.transport.broadcast({"x": 1}, ["a", "b", "c", "d"])
        self.assertEqual(len(receipts), 4)
        all_ids = [r["msg_id"] for r in receipts]
        self.assertEqual(len(set(all_ids)), 4, "Each broadcast receipt must have a unique msg_id")


class TestA2ATransportEventBus(unittest.TestCase):
    def test_send_emits_eventbus_event(self) -> None:
        transport = A2ATransport()

        mock_bus = MagicMock()
        mock_event = MagicMock()
        mock_make_event = MagicMock(return_value=mock_event)
        mock_mod = MagicMock()
        mock_mod.EventBus.get_instance.return_value = mock_bus
        mock_mod.make_event = mock_make_event

        with patch("importlib.import_module", return_value=mock_mod):
            transport.send_message("target_z", {"data": 42})

        mock_make_event.assert_called_once()
        call_args = mock_make_event.call_args
        self.assertEqual(call_args[0][0], "a2a.message.sent")
        self.assertEqual(call_args[0][1], "a2a_transport")
        self.assertIn("target_z", call_args[0][2]["target"])
        mock_bus.publish.assert_called_once_with(mock_event)

    def test_emit_returns_false_when_eventbus_unavailable(self) -> None:
        transport = A2ATransport()

        with patch(
            "organs.D_Gateway.organs.a2a_transport.importlib.import_module",
            side_effect=ModuleNotFoundError("no event bus"),
        ):
            self.assertFalse(transport._emit("a2a.message.sent", {"target": "target_z"}))

    def test_send_message_still_succeeds_when_eventbus_loader_oserror(self) -> None:
        transport = A2ATransport()

        with patch(
            "organs.D_Gateway.organs.a2a_transport.importlib.import_module",
            side_effect=OSError("event bus loader failed"),
        ):
            receipt = transport.send_message("target_z", {"data": 42})

        self.assertEqual(receipt["target"], "target_z")
        self.assertEqual(receipt["status"], "delivered")


class TestA2ATransportConcurrency(unittest.TestCase):
    def test_concurrent_send_receive(self) -> None:
        transport = A2ATransport()
        n = 50
        results: list[dict] = []
        results_lock = threading.Lock()

        def sender() -> None:
            for i in range(n):
                transport.send_message("shared_inbox", {"seq": i})

        def receiver() -> None:
            received = 0
            while received < n:
                msg = transport.receive_message("shared_inbox", timeout=2.0)
                if msg is not None:
                    with results_lock:
                        results.append(msg)
                    received += 1

        t_send = threading.Thread(target=sender)
        t_recv = threading.Thread(target=receiver)
        t_send.start()
        t_recv.start()
        t_send.join(timeout=5.0)
        t_recv.join(timeout=5.0)

        self.assertEqual(len(results), n)
        seqs = sorted(r["payload"]["seq"] for r in results)
        self.assertEqual(seqs, list(range(n)))
