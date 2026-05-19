from __future__ import annotations

#!/usr/bin/env python3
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
# Test Harness Controller ≡ Test
# 内涵 ≝ {Test, Harness, Controller}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestHarnessController)}
# 功能 ⊢ {Test_Harness, Harness_Controller, Controller_Init}
# =============================================================================

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Summary: HarnessController 集成测试
Tags: [test, harness, controller, integration]
---

HarnessController 集成测试套件

测试内容:
- 控制器初始化
- 工具调用
- 快照管理
- 模型验证
- 输出整形
- 健康检查
"""

import shutil
import tempfile
from pathlib import Path

import pytest

if __package__ in (None, ""):
    from bootstrap import ensure_project_root_on_sys_path
else:
    from tests.harness.bootstrap import ensure_project_root_on_sys_path

ensure_project_root_on_sys_path(Path(__file__).resolve().parents[2])


@pytest.fixture
def temp_dir():
    """创建临时目录"""
    tmp = tempfile.mkdtemp()
    yield tmp
    shutil.rmtree(tmp, ignore_errors=True)


@pytest.fixture
def harness_controller(temp_dir):
    """创建 HarnessController 实例"""
    from organs.D_Execution.organs.harness_controller import HarnessController

    controller = HarnessController(
        snapshot_base_dir=temp_dir,
        enable_metrics=False,
        enable_logging=False,
    )
    yield controller


class TestHarnessController:
    """测试 HarnessController"""

    def test_initialization(self, harness_controller):
        """测试控制器初始化"""
        assert harness_controller.status == "ACTIVE"
        assert harness_controller.version == "2.0.0"
        assert harness_controller.config is not None
        assert harness_controller.output_reshaper is not None
        assert harness_controller.snapshot_manager is not None
        assert harness_controller.model_validator is not None

    def test_health_check(self, harness_controller):
        """测试健康检查"""
        health = harness_controller.health_check()

        assert "status" in health
        assert "version" in health
        assert "checks" in health
        assert health["version"] == "2.0.0"

    def test_get_stats(self, harness_controller):
        """测试获取统计信息"""
        stats = harness_controller.get_stats()

        assert "version" in stats
        assert "call_count" in stats
        assert "tool_count" in stats
        assert stats["version"] == "2.0.0"

    def test_reshape_output(self, harness_controller):
        """测试输出整形"""
        long_output = "\n".join([f"Line {i}: test content" for i in range(50)])

        result = harness_controller.reshape_output(long_output)

        assert result.strategy_used is not None
        assert result.compressed_output is not None
        assert result.confidence >= 0.0
        assert result.confidence <= 1.0

    def test_create_snapshot(self, harness_controller, temp_dir):
        """测试创建快照"""
        source = Path(temp_dir) / "source"
        source.mkdir()
        (source / "test.txt").write_text("test content")

        result = harness_controller.create_snapshot(str(source))

        assert result.snapshot_id is not None
        # 使用 resolve() 处理 macOS /var 到 /private/var 的符号链接差异
        assert Path(result.source_path).resolve() == Path(source).resolve()
        assert Path(result.snapshot_path).exists()

    def test_validate_model_success(self, harness_controller, temp_dir):
        """测试模型验证成功"""
        import hashlib

        model_file = Path(temp_dir) / "model.pkl"
        model_file.write_text("model content")

        expected_hash = hashlib.sha256(b"model content").hexdigest()

        result = harness_controller.validate_model(
            str(model_file), "test-model", expected_hash=expected_hash
        )

        assert result.computed_hash == expected_hash

    def test_singleton_pattern(self, temp_dir):
        """测试单例模式"""
        from organs.D_Execution.organs.harness_controller import (
            get_harness_controller,
            reset_harness_controller,
        )

        # 重置单例
        reset_harness_controller()

        # 获取两个实例
        controller1 = get_harness_controller(snapshot_base_dir=temp_dir)
        controller2 = get_harness_controller()

        # 应该是同一个实例
        assert controller1 is controller2

        # 清理
        reset_harness_controller()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
