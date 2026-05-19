"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Summary: Unit tests for EgoEngine sensor integration and motivation evaluation.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Ego Sensors ≡ Test
# 内涵 ≝ {Test, Ego, Sensors}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestEgoSensors)}
# 功能 ⊢ {Test_Ego, Ego_Sensors, Sensors_Init}
# =============================================================================


from unittest.mock import patch

import pytest

from organs.D_Economy.organs.energy_ledger import get_ledger, reset_ledger
from organs.D_Genesis.organs.ego_engine import EgoEngine
from organs.D_Memory.organs.fact_graph import get_graph, reset_graph


class TestEgoSensors:
    @pytest.fixture
    async def engine(self, tmp_path):
        import os

        os.environ["BOS_ROOT"] = str(tmp_path)
        reset_ledger()
        reset_graph()

        # 初始化 ledger
        ledger = get_ledger()
        ledger.initialize(initial_balance=100.0, force=True)

        return EgoEngine()

    @pytest.mark.asyncio
    async def test_ego_senses_hunger(self, engine):
        """验证 EgoEngine 能感知饥饿（低 EU）。"""
        ledger = get_ledger()
        # 强制将余额设为极低
        ledger.deduct_eu("@Prime", "HEAVY_TASK", amount=95.0)

        state = await engine._sense_state()
        # 允许一定的误差，因为 deduct_eu 可能有税率
        assert state["eu_balance"] < 10.0

        motivation = engine._evaluate_motivation(state)
        assert motivation == "SURVIVE"

    @pytest.mark.asyncio
    async def test_ego_senses_pain(self, engine):
        """验证 EgoEngine 能感知痛感（任务失败）。"""
        graph = get_graph()
        # 模拟 5 个失败记录
        for i in range(5):
            graph.record_error(f"task_{i}", f"Error {i}")

        state = await engine._sense_state()
        assert state["failed_tasks_count"] >= 5

        motivation = engine._evaluate_motivation(state)
        assert motivation == "HEAL"

    @pytest.mark.asyncio
    async def test_ego_sense_state_gracefully_handles_loader_oserror(self, engine):
        with patch("importlib.import_module", side_effect=OSError("loader failure")):
            state = await engine._sense_state()

        assert state["eu_balance"] == 100.0
        assert state["failed_tasks_count"] == 0
