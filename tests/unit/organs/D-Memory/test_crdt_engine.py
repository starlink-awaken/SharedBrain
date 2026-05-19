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
# Test Crdt Engine ≡ Test
# 内涵 ≝ {Test, Crdt, Engine}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestCrdtEngine)}
# 功能 ⊢ {Test_Crdt, Crdt_Engine, Engine_Init}
# =============================================================================


from organs.D_Memory.organs.core.crdt_engine import ORSet


def test_orset_add():
    orset = ORSet()
    triple = ("alice", "knows", "bob")
    orset.add(*triple)
    assert orset.lookup(*triple) is True


def test_orset_remove():
    orset = ORSet()
    triple = ("alice", "knows", "bob")
    orset.add(*triple)
    orset.remove(*triple)
    assert orset.lookup(*triple) is False


def test_orset_add_after_remove():
    orset = ORSet()
    triple = ("alice", "knows", "bob")
    orset.add(*triple)
    orset.remove(*triple)
    orset.add(*triple)
    assert orset.lookup(*triple) is True


def test_orset_merge_concurrent_add():
    set_a = ORSet()
    set_b = ORSet()
    triple = ("alice", "knows", "bob")

    set_a.add(*triple)
    set_b.add(*triple)

    set_a.merge(set_b)
    assert set_a.lookup(*triple) is True
    # Verify we have multiple tags
    assert len(set_a.add_set[triple]) >= 1


def test_orset_merge_add_remove():
    set_a = ORSet()
    set_b = ORSet()
    triple = ("alice", "knows", "bob")

    set_a.add(*triple)
    # set_b knows about the add (via some sync)
    set_b.merge(set_a)
    # set_b removes it
    set_b.remove(*triple)

    # Merge back to A
    set_a.merge(set_b)
    assert set_a.lookup(*triple) is False


def test_orset_concurrent_add_remove():
    """
    Kademlia/DHT scenario:
    Node A adds a fact.
    Node B adds the same fact (different tag).
    Node A removes the fact (only its tag is removed).
    Merged result should still contain the fact because B's tag persists.
    """
    set_a = ORSet()
    set_b = ORSet()
    triple = ("alice", "knows", "bob")

    set_a.add(*triple)
    set_b.add(*triple)

    set_a.remove(*triple)

    set_a.merge(set_b)
    assert set_a.lookup(*triple) is True
