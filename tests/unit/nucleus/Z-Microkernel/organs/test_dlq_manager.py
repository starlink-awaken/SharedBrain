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
# Test Dlq Manager ≡ Test
# 内涵 ≝ {Test, Dlq, Manager}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDlqManager)}
# 功能 ⊢ {Test_Dlq, Dlq_Manager, Manager_Init}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: test
# status: active
# ---

import time

import pytest

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from nucleus.Z_Microkernel.organs.dlq_manager import DeadLetter, DLQManager


@pytest.fixture()
def dlq() -> DLQManager:
    return DLQManager()


# ------------------------------------------------------------------
# Add / query
# ------------------------------------------------------------------

class TestAddAndQuery:
    def test_manager_is_not_a_base_membrane_consumer(self) -> None:
        assert not isinstance(DLQManager(), BaseMembrane)

    def test_add_returns_id(self, dlq):
        lid = dlq.add_to_dlq("topic.a", {"k": "v"}, "timeout")
        assert isinstance(lid, str) and len(lid) > 0

    def test_get_dlq_messages(self, dlq):
        dlq.add_to_dlq("a", {}, "err1")
        dlq.add_to_dlq("b", {}, "err2")
        msgs = dlq.get_dlq_messages()
        assert len(msgs) == 2

    def test_get_dlq_messages_by_topic(self, dlq):
        dlq.add_to_dlq("a", {}, "err")
        dlq.add_to_dlq("b", {}, "err")
        msgs = dlq.get_dlq_messages(topic="a")
        assert len(msgs) == 1

    def test_get_dlq_size(self, dlq):
        dlq.add_to_dlq("a", {}, "err")
        assert dlq.get_dlq_size() == 1


# ------------------------------------------------------------------
# Resubmit / discard
# ------------------------------------------------------------------

class TestResubmitDiscard:
    def test_resubmit_success(self, dlq):
        lid = dlq.add_to_dlq("t", {}, "err", max_retries=3)
        assert dlq.resubmit(lid) is True
        assert dlq.get_dlq_size() == 0

    def test_resubmit_exceeds_retries(self, dlq):
        lid = dlq.add_to_dlq("t", {}, "err", max_retries=0)
        assert dlq.resubmit(lid) is False

    def test_resubmit_nonexistent(self, dlq):
        assert dlq.resubmit("no-such") is False

    def test_discard(self, dlq):
        lid = dlq.add_to_dlq("t", {}, "err")
        assert dlq.discard(lid) is True
        assert dlq.get_dlq_size() == 0

    def test_discard_nonexistent(self, dlq):
        assert dlq.discard("no-such") is False


# ------------------------------------------------------------------
# Stats / purge
# ------------------------------------------------------------------

class TestStatsPurge:
    def test_dlq_stats(self, dlq):
        dlq.add_to_dlq("a", {}, "timeout")
        dlq.add_to_dlq("a", {}, "timeout")
        dlq.add_to_dlq("b", {}, "crash")
        stats = dlq.get_dlq_stats()
        assert stats["total"] == 3
        assert stats["by_topic"]["a"] == 2
        assert stats["by_reason"]["timeout"] == 2

    def test_purge_old(self, dlq):
        dl = DeadLetter(
            letter_id="old-1",
            original_topic="t",
            payload={},
            failure_reason="err",
            failed_at=time.time() - 999999,
        )
        dlq._letters[dl.letter_id] = dl
        dlq.add_to_dlq("t", {}, "fresh")
        removed = dlq.purge_old(max_age_seconds=100)
        assert removed == 1
        assert dlq.get_dlq_size() == 1
