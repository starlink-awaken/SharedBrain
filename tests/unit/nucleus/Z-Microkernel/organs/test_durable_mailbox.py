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
# Test Durable Mailbox ≡ Test
# 内涵 ≝ {Test, Durable, Mailbox}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDurableMailbox)}
# 功能 ⊢ {Test_Durable, Durable_Mailbox, Mailbox_Init}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: test
# status: active
# ---

import time

import pytest

from nucleus.Z_Microkernel.organs.durable_mailbox import (
    DurableMailbox,
    MailboxMessage,
)


@pytest.fixture()
def mailbox():
    mb = DurableMailbox.__new__(DurableMailbox)
    mb._mailboxes = {}
    mb._index = {}
    return mb


# ------------------------------------------------------------------
# Send / receive
# ------------------------------------------------------------------

class TestSendReceive:
    def test_send_returns_id(self, mailbox):
        mid = mailbox.send("alice", "bob", {"text": "hi"})
        assert isinstance(mid, str) and len(mid) > 0

    def test_receive_unread(self, mailbox):
        mailbox.send("alice", "bob", {"text": "hello"})
        msgs = mailbox.receive("alice")
        assert len(msgs) == 1
        assert msgs[0].sender == "bob"

    def test_receive_empty(self, mailbox):
        assert mailbox.receive("nobody") == []

    def test_receive_respects_limit(self, mailbox):
        for i in range(5):
            mailbox.send("alice", "bob", {"i": i})
        msgs = mailbox.receive("alice", limit=2)
        assert len(msgs) == 2

    def test_mark_read(self, mailbox):
        mid = mailbox.send("alice", "bob", {"text": "hi"})
        mailbox.mark_read(mid)
        assert mailbox.receive("alice") == []
        assert mailbox.get_unread_count("alice") == 0

    def test_unread_count(self, mailbox):
        mailbox.send("alice", "bob", {"a": 1})
        mailbox.send("alice", "carol", {"b": 2})
        assert mailbox.get_unread_count("alice") == 2


# ------------------------------------------------------------------
# All messages / delete
# ------------------------------------------------------------------

class TestAllMessagesAndDelete:
    def test_get_all_messages(self, mailbox):
        mailbox.send("alice", "bob", {"a": 1})
        mid = mailbox.send("alice", "carol", {"b": 2})
        mailbox.mark_read(mid)
        msgs = mailbox.get_all_messages("alice")
        assert len(msgs) == 2  # includes read

    def test_delete_message(self, mailbox):
        mid = mailbox.send("alice", "bob", {"x": 1})
        mailbox.delete_message(mid)
        assert mailbox.get_all_messages("alice") == []
        assert mailbox.get_unread_count("alice") == 0

    def test_delete_nonexistent(self, mailbox):
        mailbox.delete_message("no-such-id")  # no error


# ------------------------------------------------------------------
# Expiry / GC
# ------------------------------------------------------------------

class TestExpiryGC:
    def test_expired_not_received(self, mailbox):
        msg = MailboxMessage(
            message_id="exp-1",
            recipient="alice",
            sender="bob",
            payload={},
            timestamp=time.time() - 999999,
            ttl_seconds=1,
        )
        mailbox._mailboxes.setdefault("alice", []).append(msg)
        mailbox._index[msg.message_id] = msg
        assert mailbox.receive("alice") == []

    def test_gc_expired(self, mailbox):
        msg = MailboxMessage(
            message_id="exp-1",
            recipient="alice",
            sender="bob",
            payload={},
            timestamp=time.time() - 999999,
            ttl_seconds=1,
        )
        mailbox._mailboxes.setdefault("alice", []).append(msg)
        mailbox._index[msg.message_id] = msg
        removed = mailbox.gc_expired()
        assert removed == 1
        assert mailbox.get_all_messages("alice") == []


# ------------------------------------------------------------------
# Stats
# ------------------------------------------------------------------

class TestStats:
    def test_mailbox_stats(self, mailbox):
        mailbox.send("alice", "bob", {"a": 1})
        mid = mailbox.send("alice", "carol", {"b": 2})
        mailbox.mark_read(mid)
        stats = mailbox.get_mailbox_stats()
        assert stats["total_messages"] == 2
        assert stats["unread"] == 1
        assert stats["recipients"] == 1
