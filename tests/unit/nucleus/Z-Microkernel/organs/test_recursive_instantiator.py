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
# Test Recursive Instantiator ≡ Test
# 内涵 ≝ {Test, Recursive, Instantiator}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestRecursiveInstantiator)}
# 功能 ⊢ {Test_Recursive, Recursive_Instantiator, Instantiator_Init}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: test
# status: active
# ---

from nucleus.Z_Microkernel.organs.recursive_instantiator import (
    InstanceStatus,
    RecursiveInstantiator,
)


class TestSpawn:
    def test_spawn_child(self):
        ri = RecursiveInstantiator()
        child = ri.spawn(ri.root_id, "D-Memory")
        assert child is not None
        assert child.depth == 1
        assert child.parent_id == ri.root_id

    def test_spawn_nested(self):
        ri = RecursiveInstantiator()
        c1 = ri.spawn(ri.root_id, "D-Memory")
        c2 = ri.spawn(c1.instance_id, "D-Execution")
        assert c2.depth == 2

    def test_max_depth_enforced(self):
        ri = RecursiveInstantiator()
        ri.MAX_DEPTH = 2
        c1 = ri.spawn(ri.root_id, "A")
        c2 = ri.spawn(c1.instance_id, "B")
        c3 = ri.spawn(c2.instance_id, "C")
        assert c3 is None

    def test_spawn_from_invalid_parent(self):
        ri = RecursiveInstantiator()
        assert ri.spawn("nonexistent", "D-X") is None

    def test_spawn_from_terminated(self):
        ri = RecursiveInstantiator()
        child = ri.spawn(ri.root_id, "D-X")
        ri.terminate(child.instance_id)
        assert ri.spawn(child.instance_id, "D-Y") is None


class TestTerminate:
    def test_terminate_single(self):
        ri = RecursiveInstantiator()
        child = ri.spawn(ri.root_id, "D-X")
        count = ri.terminate(child.instance_id, recursive=False)
        assert count == 1
        assert ri.get_instance(child.instance_id).status == InstanceStatus.TERMINATED

    def test_terminate_recursive(self):
        ri = RecursiveInstantiator()
        c1 = ri.spawn(ri.root_id, "A")
        c2 = ri.spawn(c1.instance_id, "B")
        ri.spawn(c2.instance_id, "C")
        count = ri.terminate(c1.instance_id, recursive=True)
        assert count == 3

    def test_terminate_already_terminated(self):
        ri = RecursiveInstantiator()
        child = ri.spawn(ri.root_id, "X")
        ri.terminate(child.instance_id)
        assert ri.terminate(child.instance_id) == 0


class TestSuspendResume:
    def test_suspend(self):
        ri = RecursiveInstantiator()
        child = ri.spawn(ri.root_id, "X")
        assert ri.suspend(child.instance_id) is True
        assert ri.get_instance(child.instance_id).status == InstanceStatus.SUSPENDED

    def test_resume(self):
        ri = RecursiveInstantiator()
        child = ri.spawn(ri.root_id, "X")
        ri.suspend(child.instance_id)
        assert ri.resume(child.instance_id) is True
        assert ri.get_instance(child.instance_id).status == InstanceStatus.RUNNING

    def test_cannot_suspend_terminated(self):
        ri = RecursiveInstantiator()
        child = ri.spawn(ri.root_id, "X")
        ri.terminate(child.instance_id)
        assert ri.suspend(child.instance_id) is False


class TestTree:
    def test_get_tree(self):
        ri = RecursiveInstantiator()
        ri.spawn(ri.root_id, "A")
        ri.spawn(ri.root_id, "B")
        tree = ri.get_tree()
        assert tree["domain"] == "root"
        assert len(tree["children"]) == 2

    def test_depth_stats(self):
        ri = RecursiveInstantiator()
        ri.spawn(ri.root_id, "A")
        ri.spawn(ri.root_id, "B")
        stats = ri.get_depth_stats()
        assert stats[0] == 1  # root
        assert stats[1] == 2  # two children

    def test_count_active(self):
        ri = RecursiveInstantiator()
        ri.spawn(ri.root_id, "A")
        c = ri.spawn(ri.root_id, "B")
        ri.terminate(c.instance_id)
        assert ri.count_active() == 2  # root + A
