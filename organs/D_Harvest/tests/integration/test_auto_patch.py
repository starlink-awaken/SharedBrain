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
# Test Auto Patch ≡ Test
# 内涵 ≝ {Test, Auto, Patch}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, TestAutoPatch)}
# 功能 ⊢ {Test_Auto, Auto_Patch, Patch_Init}
# =============================================================================

# ---
# domain: D-Harvest
# layer: test
# status: active
# ---
"""
CognitiveLoop 自动补丁测试

测试自动补丁机制的以下功能：
1. 手动触发补丁安装
2. 检查补丁状态
3. 补丁版本管理（避免重复安装）
4. 补丁卸载
5. 优雅降级（CognitiveLoop 不存在时）
6. weakref 避免循环引用
"""


import os
import sys
import weakref
from collections.abc import Iterator
from unittest.mock import patch

import pytest

# 标记依赖是否可用
HAS_DEPS = True

try:
    from organs.D_Harvest.integration.auto_patch import (
        PATCH_VERSION,
        AutoPatcher,
        PatchStatus,
        _try_auto_patch,
        auto_patch_cognitive_loop,
        get_patch_status,
        is_cognitive_loop_patched,
        unpatch_cognitive_loop,
    )
except ImportError as e:
    HAS_DEPS = False
    IMPORT_ERROR = str(e)

# 尝试导入 CognitiveLoop
try:
    from organs.D_Governance.organs.cognitive_loop import CognitiveLoop

    HAS_COGNITIVE_LOOP = True
except ImportError:
    try:
        from organs.D_Governance.organs.cognitive_loop import CognitiveLoop

        HAS_COGNITIVE_LOOP = True
    except ImportError:
        HAS_COGNITIVE_LOOP = False


pytestmark = [
    pytest.mark.skipif(
        not HAS_DEPS,
        reason=f"Auto-patch dependencies not available: {IMPORT_ERROR if not HAS_DEPS else ''}",
    ),
    pytest.mark.integration,
]


@pytest.fixture(autouse=True)
def reset_patcher_state() -> Iterator[None]:
    """每个测试前重置补丁状态"""
    # 重置单例状态
    if HAS_DEPS:
        patcher = AutoPatcher()
        patcher.unpatch()
        patcher._reset_state()
    yield
    # 测试后清理
    if HAS_DEPS:
        patcher = AutoPatcher()
        patcher.unpatch()
        patcher._reset_state()


class TestPatchStatus:
    """测试补丁状态类"""

    def test_patch_status_default(self) -> None:
        """测试默认状态"""
        status = PatchStatus()
        assert status.version == ""
        assert status.installed_at == ""
        assert status.installed_by == ""
        assert status.cognitive_loop_class is None
        assert status.provider is None
        assert status.error_message == ""

    def test_patch_status_with_values(self) -> None:
        """测试带值的状态"""
        status = PatchStatus(
            version="1.0.0",
            installed_at="2024-01-01T00:00:00Z",
            installed_by="manual",
            error_message="",
        )
        assert status.version == "1.0.0"
        assert status.installed_at == "2024-01-01T00:00:00Z"
        assert status.installed_by == "manual"


class TestAutoPatcherSingleton:
    """测试 AutoPatcher 单例模式"""

    def test_singleton_pattern(self) -> None:
        """测试单例模式"""
        patcher1 = AutoPatcher()
        patcher2 = AutoPatcher()
        assert patcher1 is patcher2

    def test_initial_state(self) -> None:
        """测试初始状态"""
        patcher = AutoPatcher()
        assert patcher.is_patched() is False
        assert patcher.status.version == ""
        assert patcher._original_think is None
        assert patcher._provider is None


class TestPatchInstallation:
    """测试补丁安装"""

    @pytest.mark.skipif(not HAS_COGNITIVE_LOOP, reason="CognitiveLoop not available")
    def test_patch_installation_success(self) -> None:
        """测试成功安装补丁"""
        patcher = AutoPatcher()

        # 安装补丁
        result = patcher.patch(force=False)

        # 验证安装成功
        assert result is True
        assert patcher.is_patched() is True
        assert patcher.status.version == PATCH_VERSION
        assert patcher.status.installed_at != ""
        assert hasattr(CognitiveLoop, "_harvest_patch_version")
        assert CognitiveLoop._harvest_patch_version == PATCH_VERSION

    @pytest.mark.skipif(not HAS_COGNITIVE_LOOP, reason="CognitiveLoop not available")
    def test_patch_adds_query_knowledge_method(self) -> None:
        """测试补丁添加了 query_knowledge 方法"""
        patcher = AutoPatcher()
        patcher.patch(force=False)

        assert hasattr(CognitiveLoop, "query_knowledge")
        assert callable(CognitiveLoop.query_knowledge)

    @pytest.mark.skipif(not HAS_COGNITIVE_LOOP, reason="CognitiveLoop not available")
    def test_patch_idempotent(self) -> None:
        """测试补丁幂等性（重复安装返回 True）"""
        patcher = AutoPatcher()

        # 第一次安装
        result1 = patcher.patch(force=False)
        assert result1 is True

        # 第二次安装（应该返回 True，但不重新安装）
        result2 = patcher.patch(force=False)
        assert result2 is True
        assert patcher.is_patched() is True

    @pytest.mark.skipif(not HAS_COGNITIVE_LOOP, reason="CognitiveLoop not available")
    def test_patch_force_reinstall(self) -> None:
        """测试强制重新安装"""
        patcher = AutoPatcher()

        # 第一次安装
        patcher.patch(force=False)
        first_installed_at = CognitiveLoop._harvest_patch_installed_at

        # 强制重新安装
        import time

        time.sleep(0.01)  # 确保时间戳不同
        result = patcher.patch(force=True)
        second_installed_at = CognitiveLoop._harvest_patch_installed_at

        assert result is True
        assert patcher.is_patched() is True
        assert second_installed_at != first_installed_at


class TestPatchUninstallation:
    """测试补丁卸载"""

    @pytest.mark.skipif(not HAS_COGNITIVE_LOOP, reason="CognitiveLoop not available")
    def test_unpatch_success(self) -> None:
        """测试成功卸载补丁"""
        patcher = AutoPatcher()

        # 先安装
        patcher.patch(force=False)
        assert patcher.is_patched() is True

        # 卸载
        result = patcher.unpatch()
        assert result is True
        assert patcher.is_patched() is False
        assert not hasattr(CognitiveLoop, "_harvest_patch_version")
        assert not hasattr(CognitiveLoop, "query_knowledge")

    @pytest.mark.skipif(not HAS_COGNITIVE_LOOP, reason="CognitiveLoop not available")
    def test_unpatch_when_not_patched(self) -> None:
        """测试未安装时卸载"""
        patcher = AutoPatcher()
        patcher._reset_state()

        result = patcher.unpatch()
        assert result is False

    def test_unpatch_with_lost_reference(self) -> None:
        """测试引用丢失时的卸载"""
        patcher = AutoPatcher()
        patcher._cognitive_loop_ref = None

        result = patcher.unpatch()
        assert result is False


class TestPatchStatusQuery:
    """测试补丁状态查询"""

    @pytest.mark.skipif(not HAS_COGNITIVE_LOOP, reason="CognitiveLoop not available")
    def test_is_patched_true(self) -> None:
        """测试已安装时返回 True"""
        patcher = AutoPatcher()
        patcher.patch(force=False)
        assert is_cognitive_loop_patched() is True

    def test_is_patched_false(self) -> None:
        """测试未安装时返回 False"""
        patcher = AutoPatcher()
        patcher._reset_state()
        assert is_cognitive_loop_patched() is False

    @pytest.mark.skipif(not HAS_COGNITIVE_LOOP, reason="CognitiveLoop not available")
    def test_get_patch_status(self) -> None:
        """测试获取补丁状态"""
        patcher = AutoPatcher()
        patcher._reset_state()
        patcher.patch(force=False)

        status = get_patch_status()
        assert status.version == PATCH_VERSION
        assert status.installed_at != ""


class TestPublicAPIs:
    """测试公共 API"""

    @pytest.mark.skipif(not HAS_COGNITIVE_LOOP, reason="CognitiveLoop not available")
    def test_auto_patch_cognitive_loop_function(self) -> None:
        """测试 auto_patch_cognitive_loop 函数"""
        # 确保初始状态
        patcher = AutoPatcher()
        patcher._reset_state()

        # 调用公共 API
        result = auto_patch_cognitive_loop()
        assert result is True
        assert is_cognitive_loop_patched() is True

    @pytest.mark.skipif(not HAS_COGNITIVE_LOOP, reason="CognitiveLoop not available")
    def test_unpatch_cognitive_loop_function(self) -> None:
        """测试 unpatch_cognitive_loop 函数"""
        # 先安装
        auto_patch_cognitive_loop()
        assert is_cognitive_loop_patched() is True

        # 卸载
        result = unpatch_cognitive_loop()
        assert result is True
        assert is_cognitive_loop_patched() is False


class TestWeakRefHandling:
    """测试 weakref 避免循环引用"""

    @pytest.mark.skipif(not HAS_COGNITIVE_LOOP, reason="CognitiveLoop not available")
    def test_weak_ref_to_cognitive_loop(self) -> None:
        """测试使用 weakref 引用 CognitiveLoop"""
        patcher = AutoPatcher()
        patcher.patch(force=False)

        # 验证使用的是 weakref
        assert patcher._cognitive_loop_ref is not None
        assert isinstance(patcher._cognitive_loop_ref, weakref.ref)

        # 验证引用仍然有效
        cls = patcher._cognitive_loop_ref()
        assert cls is not None
        assert cls is CognitiveLoop


class TestAutoPatchTrigger:
    """测试自动补丁触发"""

    def test_auto_patch_disabled_by_default(self) -> None:
        """测试默认情况下不自动安装"""
        # 确保环境变量未设置
        env_var = "BOS_AUTO_PATCH_COGNITIVE"
        old_value = os.environ.pop(env_var, None)

        try:
            # 模拟模块导入时的自动补丁检查
            result = _try_auto_patch()
            assert result is False  # 默认禁用
        finally:
            # 恢复环境变量
            if old_value is not None:
                os.environ[env_var] = old_value

    @pytest.mark.skipif(not HAS_COGNITIVE_LOOP, reason="CognitiveLoop not available")
    def test_auto_patch_with_env_var(self) -> None:
        """测试设置环境变量后自动安装"""
        env_var = "BOS_AUTO_PATCH_COGNITIVE"
        old_value = os.environ.get(env_var)

        try:
            # 重置补丁器状态
            patcher = AutoPatcher()
            patcher._reset_state()

            # 设置环境变量
            os.environ[env_var] = "1"

            # 模拟模块导入时的自动补丁检查
            result = _try_auto_patch()

            # 如果 CognitiveLoop 可用，应该成功
            if HAS_COGNITIVE_LOOP:
                assert result is True
                assert patcher.is_patched() is True
                assert patcher.status.installed_by == "auto"
        finally:
            # 恢复环境变量
            if old_value is not None:
                os.environ[env_var] = old_value
            else:
                os.environ.pop(env_var, None)


class TestGracefulDegradation:
    """测试优雅降级"""

    def test_patch_without_cognitive_loop(self) -> None:
        """测试 CognitiveLoop 不存在时的行为"""
        patcher = AutoPatcher()
        patcher._reset_state()

        # 模拟 CognitiveLoop 不存在的情况
        with patch.object(patcher, "_import_cognitive_loop", return_value=None):
            result = patcher.patch(force=False)
            assert result is False
            assert patcher.status.error_message == "CognitiveLoop not found"

    def test_import_cognitive_loop_returns_none(self) -> None:
        """测试导入失败时返回 None"""
        patcher = AutoPatcher()

        # 保存原始模块
        original_modules = dict(sys.modules)

        try:
            # 移除 CognitiveLoop 模块
            for key in list(sys.modules.keys()):
                if "cognitive_loop" in key:
                    del sys.modules[key]

            # 模拟导入失败
            with patch("importlib.import_module", side_effect=ImportError("Module not found")):
                result = patcher._import_cognitive_loop()
                assert result is None
        finally:
            # 恢复模块
            sys.modules.update(original_modules)


class TestEnhancedThink:
    """测试增强的思考方法"""

    @pytest.mark.skipif(not HAS_COGNITIVE_LOOP, reason="CognitiveLoop not available")
    def test_enhanced_think_injects_knowledge_context(self) -> None:
        """测试增强的思考方法注入知识上下文"""
        patcher = AutoPatcher()
        patcher.patch(force=False)

        # 创建 CognitiveLoop 实例
        loop = CognitiveLoop()

        # 运行一次迭代
        context = {
            "description": "Test knowledge injection",
            "topic": "testing",
            "problem_type": "test",
        }
        iteration = loop.run_iteration(context)

        # 验证 think 输出包含知识上下文
        think_outputs = iteration.outputs.get("think", {})
        assert "knowledge_context" in think_outputs

    @pytest.mark.skipif(not HAS_COGNITIVE_LOOP, reason="CognitiveLoop not available")
    def test_original_think_preserved(self) -> None:
        """测试原始思考方法被保留"""
        patcher = AutoPatcher()

        # 保存原始方法
        _original_think = CognitiveLoop._run_think

        # 安装补丁
        patcher.patch(force=False)

        # 创建实例并运行
        loop = CognitiveLoop()
        result = loop._run_think({"problem_type": "test"})

        # 验证结果包含原始方法的输出
        assert "recommended_mode" in result
        assert "thinking_steps" in result
        assert "problem_type" in result

        # 验证知识上下文也被添加
        assert "knowledge_context" in result


class TestQueryKnowledgeMethod:
    """测试 query_knowledge 方法"""

    @pytest.mark.skipif(not HAS_COGNITIVE_LOOP, reason="CognitiveLoop not available")
    def test_query_knowledge_method_exists(self) -> None:
        """测试 query_knowledge 方法存在"""
        patcher = AutoPatcher()
        patcher.patch(force=False)

        loop = CognitiveLoop()
        assert hasattr(loop, "query_knowledge")
        assert callable(loop.query_knowledge)

    @pytest.mark.skipif(not HAS_COGNITIVE_LOOP, reason="CognitiveLoop not available")
    @pytest.mark.asyncio
    async def test_query_knowledge_returns_list(self) -> None:
        """测试 query_knowledge 返回列表"""
        patcher = AutoPatcher()
        patcher.patch(force=False)

        loop = CognitiveLoop()
        result = await loop.query_knowledge("test", max_results=5, min_quality=0.5)

        assert isinstance(result, list)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
