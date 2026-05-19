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
# Test Harness V2 ≡ Test
# 内涵 ≝ {Test, Harness, V2}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestHarnessV2)}
# 功能 ⊢ {Test_Harness, Harness_V2, V2_Init}
# =============================================================================

"""
=============================================================================
Harness V2 集成测试套件
=============================================================================

测试内容:
- OutputReshaper 三种策略
- SnapshotManager 三种存储后端
- LLMProvider 多提供商
- 配置管理分层覆盖
- 模型安全验证

运行: pytest tests/harness/test_harness_v2.py -v
=============================================================================
"""

import shutil
import tempfile
import time
from pathlib import Path
from unittest.mock import Mock

import pytest

if __package__ in (None, ""):
    from bootstrap import ensure_project_root_on_sys_path
else:
    from tests.harness.bootstrap import ensure_project_root_on_sys_path

ensure_project_root_on_sys_path(Path(__file__).resolve().parents[2])

# =============================================================================
# Fixtures
# =============================================================================


@pytest.fixture
def temp_dir():
    """创建临时目录"""
    tmp = tempfile.mkdtemp()
    yield tmp
    shutil.rmtree(tmp, ignore_errors=True)


@pytest.fixture
def mock_llm_provider():
    """模拟LLM提供商"""
    provider = Mock()
    provider.generate.return_value = Mock(
        text="压缩后的摘要:\n- 错误: 模块未找到\n- 建议: 安装依赖",
        tokens_used=50,
        latency_ms=200,
        provider="mock",
        model="test",
    )
    provider.estimate_tokens.return_value = 100
    return provider


# =============================================================================
# Test OutputReshaper
# =============================================================================


class TestOutputReshaper:
    """测试输出整形器"""

    def test_passthrough_strategy(self, temp_dir):
        """测试短输出直接透传"""
        from organs.D_Memory.organs.output_reshaper import OutputReshaper, Strategy

        reshaper = OutputReshaper(llm_provider=Mock())
        short_output = "短输出内容"  # < 2000 tokens

        result = reshaper.reshape(short_output)

        assert result.strategy_used == Strategy.PASSTHROUGH
        assert result.compressed_output == short_output
        assert result.confidence == 1.0

    def test_llm_compression_success(self, mock_llm_provider):
        """测试LLM压缩成功"""
        from organs.D_Memory.organs.output_reshaper import OutputReshaper, Strategy

        # 使用返回字符串的函数作为LLM provider
        def mock_llm_fn(prompt):
            return "压缩后的摘要:\n- 错误: 模块未找到\n- 建议: 安装依赖"

        reshaper = OutputReshaper(llm_provider=mock_llm_fn)
        medium_output = "错误日志\n" * 100  # 模拟中等长度输出

        result = reshaper.reshape(medium_output, force_strategy=Strategy.LLM_COMPRESSION)

        assert result.strategy_used == Strategy.LLM_COMPRESSION
        assert "压缩后的摘要" in result.compressed_output
        assert result.confidence >= 0.5  # 根据压缩率计算，不一定是0.9

    def test_llm_compression_timeout_fallback(self):
        """测试LLM超时降级"""
        from organs.D_Memory.organs.output_reshaper import OutputReshaper, Strategy

        def slow_llm(*args, **kwargs):
            time.sleep(1)  # 模拟超时
            return "结果"

        reshaper = OutputReshaper(llm_provider=slow_llm)
        long_output = "错误日志\n" * 200

        # 设置较短超时
        reshaper.llm_timeout = 0.1

        result = reshaper.reshape(long_output, force_strategy=Strategy.LLM_COMPRESSION)

        # 应该降级到SMART_TRUNCATE
        assert result.strategy_used == Strategy.SMART_TRUNCATE

    def test_smart_truncate_strategy(self):
        """测试智能截断策略"""
        from organs.D_Memory.organs.output_reshaper import OutputReshaper, Strategy

        reshaper = OutputReshaper(llm_provider=Mock())

        # 创建超长输出 (>5000 tokens, >10 lines)
        lines = [f"Line {i}: {'x' * 100}" for i in range(200)]  # 增加到200行
        long_output = "\n".join(lines)

        result = reshaper.reshape(long_output, force_strategy=Strategy.SMART_TRUNCATE)

        assert result.strategy_used == Strategy.SMART_TRUNCATE
        assert "[OUTPUT TRUNCATED" in result.compressed_output  # 匹配实际输出格式
        assert len(result.compressed_output) < len(long_output)

    def test_error_line_extraction(self):
        """测试错误行提取"""
        from organs.D_Memory.organs.output_reshaper import OutputReshaper, Strategy

        reshaper = OutputReshaper(llm_provider=Mock())

        # 创建足够长的输出（>10行）以触发截断逻辑
        lines = [f"Normal log line {i}: system operating normally" for i in range(50)]
        # 插入错误行
        lines[10] = "Error: ModuleNotFoundError: No module named 'numpy'"
        lines[25] = "Exception: Failed to connect to database"
        lines[40] = "Fatal: Out of memory error"
        output_with_errors = "\n".join(lines)

        result = reshaper.reshape(output_with_errors, force_strategy=Strategy.SMART_TRUNCATE)

        assert "ERROR LINES" in result.compressed_output
        assert "ModuleNotFoundError" in result.compressed_output
        assert "Failed to connect" in result.compressed_output


# =============================================================================
# Test SnapshotManager
# =============================================================================


class TestSnapshotManager:
    """测试快照管理器"""

    def test_detect_storage_backend(self, temp_dir):
        """测试自动检测存储后端"""
        from organs.D_Execution.organs.snapshot_manager import (
            OptimizedSnapshotManager,
            StorageBackend,
        )

        manager = OptimizedSnapshotManager(base_path=temp_dir)

        # 应该检测到某种后端
        assert manager.backend in [
            StorageBackend.REFLINK,
            StorageBackend.HARDLINK,
            StorageBackend.COPY,
        ]

    def test_create_snapshot_copy(self, temp_dir):
        """测试创建全拷贝快照"""
        from organs.D_Execution.organs.snapshot_manager import (
            OptimizedSnapshotManager,
            StorageBackend,
        )

        manager = OptimizedSnapshotManager(base_path=temp_dir)
        manager.backend = StorageBackend.COPY  # 强制使用拷贝

        source = Path(temp_dir) / "source"
        source.mkdir()
        (source / "test.txt").write_text("test content")

        result = manager.create_snapshot(source, backend=StorageBackend.COPY)

        snapshot_path = Path(result.snapshot_path)
        assert snapshot_path.exists()
        assert (snapshot_path / "test.txt").exists()
        assert result.backend == StorageBackend.COPY

    def test_rollback(self, temp_dir):
        """测试状态回滚"""
        from organs.D_Execution.organs.snapshot_manager import OptimizedSnapshotManager

        manager = OptimizedSnapshotManager(base_path=temp_dir)

        # 创建源目录和修改
        source = Path(temp_dir) / "source"
        source.mkdir()
        (source / "file.txt").write_text("v1")

        # 创建快照
        result = manager.create_snapshot(source)
        snapshot_id = result.snapshot_id

        # 修改源目录
        (source / "file.txt").write_text("v2")
        (source / "new.txt").write_text("new")

        # 回滚 - 使用快照ID
        rollback_result = manager.rollback(snapshot_id, force=True)

        assert rollback_result["success"] is True
        assert (source / "file.txt").read_text() == "v1"
        assert not (source / "new.txt").exists()


# =============================================================================
# Test LLMProvider
# =============================================================================


class TestLLMProvider:
    """测试LLM提供商"""

    def test_provider_factory_create(self):
        """测试工厂创建提供商"""
        from organs.D_Execution.organs.llm_provider import (
            LLMProviderFactory,
            OllamaProvider,
        )

        factory = LLMProviderFactory()

        # 应该能创建OllamaProvider
        config = {"model": "codellama:7b", "base_url": "http://localhost:11434"}
        provider = factory.create("ollama", config)

        assert isinstance(provider, OllamaProvider)

    def test_provider_factory_register(self):
        """测试工厂动态注册"""
        from organs.D_Execution.organs.llm_provider import (
            LLMProvider,
            LLMProviderFactory,
            LLMResponse,
        )

        # 创建自定义提供商
        class CustomProvider(LLMProvider):
            def generate(self, prompt, max_tokens=500):
                return LLMResponse("test", 10, 100, "custom", "test")

            def health_check(self):
                return True

            def estimate_tokens(self, text):
                return len(text.split())

        factory = LLMProviderFactory()
        factory.register("custom", CustomProvider)

        provider = factory.create("custom", {})
        assert isinstance(provider, CustomProvider)


# =============================================================================
# Test Config Management
# =============================================================================


class TestConfigManagement:
    """测试配置管理"""

    def test_config_loading(self, temp_dir):
        """测试配置加载"""
        from organs.D_Execution.organs.harness_config import HarnessConfig

        # 创建测试配置文件
        config_file = Path(temp_dir) / "test.yaml"
        config_file.write_text(
            """
harness:
  version:
    version: "2.1.0"
  output_reshaper:
    token_threshold: 3000
"""
        )

        # 加载配置
        config = HarnessConfig.load(config_file)

        # 测试嵌套访问
        assert config.get("version.version") == "2.1.0"
        assert config.get("output_reshaper.token_threshold") == 3000

    def test_env_override(self, monkeypatch):
        """测试环境变量覆盖"""
        from organs.D_Execution.organs.harness_config import HarnessConfig

        # 设置环境变量
        monkeypatch.setenv("LLM_PROVIDER", "openai")
        monkeypatch.setenv("TOKEN_THRESHOLD", "5000")

        config = HarnessConfig()
        config._apply_env_overrides()  # 手动触发环境变量覆盖

        # 验证环境变量覆盖了配置值
        assert config.get("output_reshaper.llm_provider") == "openai"
        assert config.get("output_reshaper.token_threshold") == 5000


# =============================================================================
# Test Security
# =============================================================================


class TestSecurity:
    """测试安全验证"""

    def test_model_validation_success(self, temp_dir):
        """测试模型验证通过"""
        from organs.D_Execution.organs.model_validator import (
            ModelValidator,
            ValidationStatus,
        )

        # 创建测试模型文件
        model_file = Path(temp_dir) / "model.pkl"
        model_file.write_text("model content")

        # 计算哈希
        import hashlib

        expected_hash = hashlib.sha256(b"model content").hexdigest()

        # 创建验证器，使用relaxed模式以便进行哈希比较
        validator = ModelValidator(signature_verification="relaxed")

        # 直接验证 - 使用expected_hash参数
        result = validator.validate(str(model_file), "test-model", expected_hash=expected_hash)

        assert result.status == ValidationStatus.VALID

    def test_model_validation_failure(self, temp_dir):
        """测试模型验证失败"""
        from organs.D_Execution.organs.model_validator import (
            ModelValidator,
            ValidationStatus,
        )

        model_file = Path(temp_dir) / "model.pkl"
        model_file.write_text("tampered content")

        # 创建验证器，使用relaxed模式以便进行哈希比较
        validator = ModelValidator(signature_verification="relaxed")

        # 提供错误的预期哈希
        result = validator.validate(str(model_file), "test-model", expected_hash="wrong_hash")

        assert result.status == ValidationStatus.INVALID


# =============================================================================
# Integration Test
# =============================================================================


class TestIntegration:
    """端到端集成测试"""

    def test_full_harness_flow(self, temp_dir):
        """测试完整的Harness流程"""
        # 1. 加载配置
        from organs.D_Execution.organs.harness_config import HarnessConfig

        HarnessConfig()

        # 2. 创建OutputReshaper
        from organs.D_Memory.organs.output_reshaper import OutputReshaper

        reshaper = OutputReshaper(llm_provider=Mock())

        # 3. 创建SnapshotManager
        from organs.D_Execution.organs.snapshot_manager import OptimizedSnapshotManager

        snapshot_mgr = OptimizedSnapshotManager(base_path=temp_dir)

        # 4. 执行整形
        long_output = "Error log\n" * 100
        result = reshaper.reshape(long_output)
        assert result.strategy_used is not None

        # 5. 创建快照
        source = Path(temp_dir) / "workspace"
        source.mkdir()
        (source / "code.py").write_text("print('hello')")

        snap_result = snapshot_mgr.create_snapshot(str(source))  # 传入字符串路径
        assert Path(snap_result.snapshot_path).exists()


# =============================================================================
# Run Tests
# =============================================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
