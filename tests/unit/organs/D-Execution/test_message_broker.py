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
# Component ≡ System_Module
# 内涵 ≝ {Function, Interface, State}
# 外延 ≝ {c | c ∈ System ∧ provides(c, Functionality)}
# 功能 ⊢ {ProvideFunction, MaintainState, ExposeInterface}
# =============================================================================

import sys
import unittest
from pathlib import Path

# Setup correct path to organs/D-Execution/organs/communication
ROOT = Path(__file__).parent.parent.parent.parent.parent
communication_path = ROOT / "organs/D-Execution/organs/communication"
sys.path.insert(0, str(communication_path))

from message_broker import MessageBroker
from role_message import MessagePriority, MessageType, RoleMessage


class TestMessageBroker(unittest.TestCase):
    def setUp(self):
        self.broker = MessageBroker()
        self.sender = "role-sender"
        self.receiver = "role-receiver"

        self.broker.register_role(self.sender)
        self.broker.register_role(self.receiver)

    def tearDown(self):
        self.broker.unregister_role(self.sender)
        self.broker.unregister_role(self.receiver)

    def test_send_receive_p2p(self):
        msg = RoleMessage.create(sender_id=self.sender, content="Hello", target_id=self.receiver)
        success = self.broker.send(msg)
        self.assertTrue(success)

        received = self.broker.receive(self.receiver, timeout=0.1)
        self.assertIsNotNone(received)
        self.assertEqual(received.content, "Hello")

    def test_priority_ordering(self):
        low_msg = RoleMessage.create(
            sender_id=self.sender,
            content="Low",
            target_id=self.receiver,
            priority=MessagePriority.LOW,
        )
        high_msg = RoleMessage.create(
            sender_id=self.sender,
            content="High",
            target_id=self.receiver,
            priority=MessagePriority.HIGH,
        )

        # Send Low first
        self.broker.send(low_msg)
        self.broker.send(high_msg)

        # Should receive High first
        first = self.broker.receive(self.receiver)
        self.assertEqual(first.content, "High")

        second = self.broker.receive(self.receiver)
        self.assertEqual(second.content, "Low")

    def test_broadcast(self):
        role3 = "role-3"
        self.broker.register_role(role3)

        broadcast_msg = RoleMessage.create(
            sender_id=self.sender,
            content="Broadcast",
            target_id=None,
            msg_type=MessageType.BROADCAST,
        )

        self.broker.send(broadcast_msg)

        # Receiver should get it
        r1 = self.broker.receive(self.receiver, timeout=0.1)
        self.assertEqual(r1.content, "Broadcast")

        # Role3 should get it
        r2 = self.broker.receive(role3, timeout=0.1)
        self.assertEqual(r2.content, "Broadcast")

        # Sender should NOT get it
        r3 = self.broker.receive(self.sender, timeout=0.1)
        self.assertIsNone(r3)


if __name__ == "__main__":
    unittest.main()
