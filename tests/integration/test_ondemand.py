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
# Component ≡ System_Module
# 内涵 ≝ {Function, Interface, State}
# 外延 ≝ {c | c ∈ System ∧ provides(c, Functionality)}
# 功能 ⊢ {ProvideFunction, MaintainState, ExposeInterface}
# =============================================================================
import os
import time

import pytest

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))


@pytest.fixture(autouse=True)
def _set_bos_root(monkeypatch):
    monkeypatch.setenv("BOS_ROOT", project_root)


def test_ondemand_spawning():
    """Integration test: on-demand worker spawning via ArterialOrchestrator."""
    from nucleus.Z_Microkernel.organs.bos_agent_router_bridge import agent_receive
    from organs.D_Execution.organs.agent_orchestrator import ArterialOrchestrator

    orch = ArterialOrchestrator()
    orch._registry.initialize()
    with orch._registry._get_connection() as _conn:
        _conn.execute("DELETE FROM agents")
        _conn.commit()

    import asyncio

    vid = orch.receive_vision("Just do some coding")
    orch.decompose_vision(vid)
    # dispatch_tasks is async, need to run it
    asyncio.run(orch.dispatch_tasks(vid))

    time.sleep(3)
    res = agent_receive("Orchestrator")
    assert isinstance(res, list)
