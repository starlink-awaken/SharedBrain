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
# Test Swarm Dispatcher ≡ Test
# 内涵 ≝ {Test, Swarm, Dispatcher}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestSwarmDispatcher)}
# 功能 ⊢ {Test_Swarm, Swarm_Dispatcher, Dispatcher_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: test
# status: active
# ---

from organs.D_Execution.organs.engine.swarm_dispatcher import (
    SwarmDispatcher,
    SwarmNode,
    SwarmTask,
)


class TestSubmitAndClaim:
    def test_submit_task(self):
        sd = SwarmDispatcher("node-1")
        tid = sd.submit_task(SwarmTask(task_id="t1", command="run"))
        assert tid == "t1"
        assert len(sd.get_pending_tasks()) == 1

    def test_claim_task(self):
        sd = SwarmDispatcher("node-1")
        sd.submit_task(SwarmTask(task_id="t1", command="run"))
        assert sd.claim_task("t1", "node-1") is True
        assert len(sd.get_pending_tasks()) == 0

    def test_claim_already_claimed(self):
        sd = SwarmDispatcher("node-1")
        sd.submit_task(SwarmTask(task_id="t1", command="run"))
        sd.claim_task("t1", "node-1")
        assert sd.claim_task("t1", "node-1") is False

    def test_claim_unknown_task(self):
        sd = SwarmDispatcher("node-1")
        assert sd.claim_task("nope", "node-1") is False


class TestCapabilityMatching:
    def test_capability_required_and_met(self):
        sd = SwarmDispatcher("node-1")
        sd._nodes["node-1"].capabilities = ["gpu", "python"]
        task = SwarmTask(task_id="t1", command="train", required_capabilities=["gpu"])
        sd.submit_task(task)
        assert sd.claim_task("t1", "node-1") is True

    def test_capability_required_not_met(self):
        sd = SwarmDispatcher("node-1")
        sd._nodes["node-1"].capabilities = ["python"]
        task = SwarmTask(task_id="t1", command="train", required_capabilities=["gpu"])
        sd.submit_task(task)
        assert sd.claim_task("t1", "node-1") is False


class TestLoadBalancing:
    def test_overloaded_node_rejected(self):
        sd = SwarmDispatcher("node-1")
        sd._nodes["node-1"].max_load = 1.0
        sd._nodes["node-1"].load = 1.0
        sd.submit_task(SwarmTask(task_id="t1", command="run"))
        assert sd.claim_task("t1", "node-1") is False

    def test_find_best_node_lowest_load(self):
        sd = SwarmDispatcher("node-1")
        sd.register_node(SwarmNode(node_id="node-2", load=2.0))
        sd.register_node(SwarmNode(node_id="node-3", load=1.0))
        task = SwarmTask(task_id="t1", command="run")
        best = sd.find_best_node(task)
        assert best in ("node-1", "node-3")  # both have load ≤ 1


class TestCompleteAndFail:
    def test_complete_task(self):
        sd = SwarmDispatcher("node-1")
        sd.submit_task(SwarmTask(task_id="t1", command="run", estimated_eu=2.0))
        sd.claim_task("t1", "node-1")
        assert sd.complete_task("t1", {"output": "ok"}) is True
        stats = sd.get_stats()
        assert stats["by_status"]["completed"] == 1

    def test_fail_task(self):
        sd = SwarmDispatcher("node-1")
        sd.submit_task(SwarmTask(task_id="t1", command="run"))
        sd.claim_task("t1", "node-1")
        assert sd.fail_task("t1", "timeout") is True

    def test_load_released_on_complete(self):
        sd = SwarmDispatcher("node-1")
        sd.submit_task(SwarmTask(task_id="t1", command="run", estimated_eu=3.0))
        sd.claim_task("t1", "node-1")
        sd.complete_task("t1")
        assert sd._nodes["node-1"].load == 0.0


class TestAutoDispatch:
    def test_auto_dispatch(self):
        sd = SwarmDispatcher("node-1")
        sd.register_node(SwarmNode(node_id="node-2", capabilities=["gpu"]))
        sd.submit_task(SwarmTask(task_id="t1", command="run"))
        sd.submit_task(SwarmTask(task_id="t2", command="train", required_capabilities=["gpu"]))
        count = sd.auto_dispatch()
        assert count == 2
        assert len(sd.get_pending_tasks()) == 0

    def test_auto_dispatch_no_capacity(self):
        sd = SwarmDispatcher("node-1")
        sd._nodes["node-1"].max_load = 0
        sd.submit_task(SwarmTask(task_id="t1", command="run"))
        count = sd.auto_dispatch()
        assert count == 0


class TestNodeManagement:
    def test_register_and_unregister(self):
        sd = SwarmDispatcher("node-1")
        sd.register_node(SwarmNode(node_id="node-2"))
        assert sd.unregister_node("node-2") is True
        assert sd.unregister_node("node-2") is False

    def test_get_node_tasks(self):
        sd = SwarmDispatcher("node-1")
        sd.submit_task(SwarmTask(task_id="t1", command="run"))
        sd.claim_task("t1", "node-1")
        tasks = sd.get_node_tasks("node-1")
        assert len(tasks) == 1


class TestStats:
    def test_stats(self):
        sd = SwarmDispatcher("node-1")
        sd.submit_task(SwarmTask(task_id="t1", command="a"))
        sd.submit_task(SwarmTask(task_id="t2", command="b"))
        sd.claim_task("t1", "node-1")
        stats = sd.get_stats()
        assert stats["total_tasks"] == 2
        assert stats["by_status"]["pending"] == 1
        assert stats["by_status"]["claimed"] == 1
