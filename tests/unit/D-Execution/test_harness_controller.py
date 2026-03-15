"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Harness Controller ≡ Test
# 内涵 ≝ {Test, Harness, Controller}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestHarnessController)}
# 功能 ⊢ {Test_Harness, Harness_Controller, Controller_Init}
# =============================================================================

"""
D-Execution HarnessController 单元测试
"""

import tempfile

import pytest

from organs.D_Execution.organs.harness_controller import (
    HarnessController,
    reset_harness_controller,
)
from tests.unit.bootstrap import ensure_project_root_on_sys_path

ensure_project_root_on_sys_path()


class TestHarnessController:
    """测试 HarnessController"""

    def test_controller_initialization(self):
        """测试控制器初始化"""
        reset_harness_controller()
        with tempfile.TemporaryDirectory() as tmpdir:
            controller = HarnessController(
                config_path=None,
                snapshot_base_dir=tmpdir,
                enable_metrics=False,
                enable_logging=False,
            )
            assert controller.status == "ACTIVE"
            assert controller.version == "2.0.0"
            controller.shutdown()

    def test_health_check(self):
        """测试健康检查"""
        reset_harness_controller()
        with tempfile.TemporaryDirectory() as tmpdir:
            controller = HarnessController(
                config_path=None,
                snapshot_base_dir=tmpdir,
                enable_metrics=False,
                enable_logging=False,
            )
            health = controller.health_check()
            assert "status" in health
            assert "checks" in health
            controller.shutdown()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
