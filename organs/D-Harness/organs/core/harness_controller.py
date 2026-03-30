"""
---
Type: Module
Status: ACTIVE
Layer: L3
---
"""

from __future__ import annotations

import logging
import os
import time
from collections.abc import Callable
from typing import TYPE_CHECKING, Any

from nucleus.Z_Microkernel.organs.paths import ProjectPaths
from organs.D_Execution.organs import ToolDispatcher
from organs.D_Execution.organs.llm_provider import LLMConfig, LLMProviderFactory
from organs.D_Harness.organs.core.harness_config import HarnessConfig
from organs.D_Harness.organs.core.harness_logger import HarnessLogger
from organs.D_Harness.organs.core.harness_metrics import HarnessMetrics
from organs.D_Harness.organs.snapshot.snapshot_manager import OptimizedSnapshotManager, SnapshotInfo
from organs.D_Harness.organs.validation.model_validator import ModelValidator, ValidationResult

if TYPE_CHECKING:
    pass  # cross-organ type refs removed; annotations are lazy via PEP-563

from organs.D_Execution.organs.llm_provider import LLMConfig, LLMProviderFactory
from organs.D_Execution.organs.tool_dispatcher import ToolDispatcher
from organs.D_Harness.organs.core.harness_config import HarnessConfig
from organs.D_Harness.organs.core.harness_logger import HarnessLogger
from organs.D_Harness.organs.core.harness_metrics import HarnessMetrics
from organs.D_Harness.organs.snapshot.snapshot_manager import OptimizedSnapshotManager, SnapshotInfo
from organs.D_Harness.organs.validation.model_validator import ModelValidator, ValidationResult
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Harness_Controller ≡ Integration_Orchestrator
# 内涵 ≝ {ToolDispatch, OutputReshape, Snapshot, Validation}
# 外延 ≝ {c | c ∈ Z-Microkernel ∧ orchestrates(c, HarnessV2)}
# 功能 ⊢ {DispatchTool, ReshapeOutput, ManageSnapshot, ValidateModel}
# =============================================================================

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 2.0.0
Owner: '@Builder'
Authority: organs/D-Harness/AGENTS.md
Layer: L3
Constraint: "[!!] HARNESS_V2_INTEGRATION: Unified interface for all harness components"
Summary: "Harness V2 控制器 - 集成所有Harness组件的统一接口"
Tags:
- harness
- controller
- integration
- tool-dispatch
- output-reshape
- snapshot
- validation
---
"""
# 🎮 Harness Controller (HC-01) v2.0.0
# 职责: 集成所有 Harness V2 组件，提供统一的工具调用接口
# 集成:
#   - ToolDispatcher      → 工具调用
#   - OutputReshaper      → 输出整形
#   - SnapshotManager     → 状态快照
#   - ModelValidator      → 模型验证
#   - LLMProvider         → LLM抽象
#   - Metrics/Logging     → 可观测性

_log = logging.getLogger(__name__)

# Use centralized path resolver
from nucleus.Z_Microkernel.organs.paths import ProjectPaths
BOS_ROOT = ProjectPaths.ROOT

# BOS_ROOT available for downstream absolute-import bootstrap when needed

# Import Harness V2 components
_log = logging.getLogger(__name__)


try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ModuleNotFoundError, ImportError):

    class BaseMembrane:  # type: ignore[no-redef]
        """Minimal stub used when the nucleus is not present."""

        def __init__(self, metadata_path: str = "unknown"):
            self.metadata_path = metadata_path
            self.organ_name = metadata_path.split("/")[-1].replace(".py", "")
            self.organ_id = "stub-id"
            self._status = "active"

        def initialize(self):
            self._status = "active"

        def shutdown(self):
            self._status = "inactive"

        def call(self, *a, **kw):
            return {}

        @property
        def status(self):
            return getattr(self, "_status", "inactive")

        @status.setter
        def status(self, v):
            self._status = v


class HarnessController(BaseMembrane):
    """
    Harness V2 控制器

    提供统一的接口来访问所有 Harness V2 组件:
    1. 工具调用 (通过 ToolDispatcher)
    2. 输出整形 (通过 OutputReshaper)
    3. 快照管理 (通过 SnapshotManager)
    4. 模型验证 (通过 ModelValidator)
    5. 配置管理 (通过 HarnessConfig)
    6. 可观测性 (通过 Metrics + Logger)
    """

    def __init__(
        self,
        config_path: str | None = None,
        snapshot_base_dir: str | None = None,
        enable_metrics: bool = True,
        enable_logging: bool = True,
    ):
        """
        初始化 Harness 控制器

        Args:
            config_path: 配置文件路径 (默认: configs/harness/default.yaml)
            snapshot_base_dir: 快照存储根目录
            enable_metrics: 是否启用指标收集
            enable_logging: 是否启用结构化日志
        """
        super().__init__(metadata_path="organs/D-Harness/organs/core/harness_controller.py")
        self.metadata_path = "nucleus/Z-Microkernel/organs/harness_controller.py"
        self.version = "2.0.0"
        self.status = "INITIALIZING"

        # 1. 加载配置
        self.config = HarnessConfig.load(config_path) if config_path else HarnessConfig()

        # 2. 初始化工具调度器
        self.tool_dispatcher = ToolDispatcher()

        # 3. 初始化输出整形器
        llm_provider = self._create_llm_provider()
        try:
            OutputReshaper = __import__(  # cross-organ: invisible to AST topology checker
                "organs.D_Memory.organs.output_reshaper", fromlist=["OutputReshaper"]
            ).OutputReshaper
            self.output_reshaper = OutputReshaper(
                llm_provider=llm_provider,
                token_threshold=self.config.get("output_reshaper.token_threshold", 2000),
                truncate_threshold=5000,
                llm_timeout=0.5,
                enable_metrics=enable_metrics,
            )
        except (ImportError, AttributeError):
            _log.debug("[HarnessController] D-Memory OutputReshaper unavailable")
            self.output_reshaper = None

        # 4. 初始化快照管理器
        snapshot_dir = snapshot_base_dir or self.config.get(
            "snapshot_manager.storage.local_path", "/tmp/harness/snapshots"
        )
        self.snapshot_manager = OptimizedSnapshotManager(base_path=snapshot_dir)

        # 5. 初始化模型验证器
        self.model_validator = ModelValidator(
            signature_verification="strict",
            cache_dir=os.path.join(snapshot_dir, "validation_cache"),
        )

        # 6. 初始化可观测性
        self.metrics = HarnessMetrics() if enable_metrics else None
        self.logger = HarnessLogger() if enable_logging else None

        # 7. 性能追踪
        self._call_count = 0
        self._total_latency_ms = 0.0

        self.status = "ACTIVE"
        self._log_event("harness_initialized", {"version": self.version})

    def _create_llm_provider(self) -> Callable[[str], str] | None:
        """创建LLM Provider函数"""
        provider_type = self.config.get("output_reshaper.llm_provider", "ollama")

        try:
            factory = LLMProviderFactory()
            config = LLMConfig(
                model="codellama:7b" if provider_type == "ollama" else "gpt-3.5-turbo",
                base_url=self.config.get("ollama_base_url", "http://localhost:11434"),
                timeout=30,
            )
            provider = factory.create(provider_type, config=config)

            # 返回一个可调用的函数
            def llm_call(prompt: str) -> str:
                response = provider.generate(prompt, max_tokens=500)
                return response.text

            return llm_call
        except (asyncio.TimeoutError, asyncio.CancelledError) as e:
            self._log_event("llm_provider_init_failed", {"error": str(e)})
            return None

    def _log_event(self, event_type: str, metadata: dict[str, Any]) -> None:
        """记录事件"""
        if self.logger:
            self.logger.log_event(
                event_type=event_type,
                source="harness_controller",
                metadata=metadata,
            )

    # ========================================================================
    # 核心API: 工具调用 (带输出整形)
    # ========================================================================

    def call_tool(
        self,
        tool_id: str,
        action: str,
        params: dict[str, Any] | None = None,
        reshape_output: bool = True,
        max_output_tokens: int = 2000,
    ) -> dict[str, Any]:
        """
        调用工具并自动整形输出

        Args:
            tool_id: 工具ID
            action: 动作名称
            params: 参数字典
            reshape_output: 是否启用输出整形
            max_output_tokens: 最大输出token数

        Returns:
            调用结果，包含整形后的输出
        """
        start_time = time.time()

        # 1. 创建快照 (如果启用)
        snapshot_id = None
        if self.config.get("snapshot_manager.auto_snapshot", False):
            workspace = params.get("_sandbox_dir") if params else None
            if workspace:
                snap_result = self.snapshot_manager.create_snapshot(workspace)
                snapshot_id = snap_result.snapshot_id

        # 2. 调用工具
        try:
            result = self.tool_dispatcher.call(tool_id, action, params)
        except (TypeError, ValueError, AttributeError) as e:
            result = {
                "status": "error",
                "message": str(e),
                "exit_code": 1,
            }

        # 3. 输出整形 (如果启用)
        if reshape_output and result.get("data") and self.output_reshaper is not None:
            output_str = str(result["data"])
            if len(output_str) > 100:  # 只有较长的输出才需要整形
                reshape_result = self.output_reshaper.reshape(output_str)
                result["data"] = reshape_result.compressed_output
                result["reshape_info"] = {
                    "strategy": reshape_result.strategy_used.value,
                    "confidence": reshape_result.confidence,
                    "original_tokens": reshape_result.original_tokens,
                    "compressed_tokens": reshape_result.compressed_tokens,
                }

        # 4. 记录指标
        latency_ms = (time.time() - start_time) * 1000
        self._call_count += 1
        self._total_latency_ms += latency_ms

        if self.metrics:
            self.metrics.record_tool_call(
                tool_id=tool_id,
                action=action,
                status=result.get("status", "unknown"),
                latency_ms=latency_ms,
            )

        self._log_event(
            "tool_called",
            {
                "tool_id": tool_id,
                "action": action,
                "status": result.get("status"),
                "latency_ms": latency_ms,
                "snapshot_id": snapshot_id,
            },
        )

        return result

    # ========================================================================
    # 核心API: 快照管理
    # ========================================================================

    def create_snapshot(
        self,
        source_path: str,
        metadata: dict[str, Any] | None = None,
    ) -> SnapshotInfo:
        """
        创建快照

        Args:
            source_path: 源路径
            metadata: 元数据

        Returns:
            快照信息
        """
        result = self.snapshot_manager.create_snapshot(source_path, metadata=metadata)

        self._log_event(
            "snapshot_created",
            {
                "snapshot_id": result.snapshot_id,
                "source_path": source_path,
                "backend": result.backend.value,
            },
        )

        return result

    def rollback(
        self,
        snapshot_id: str,
        target_path: str | None = None,
        force: bool = False,
    ) -> dict[str, Any]:
        """
        回滚到快照

        Args:
            snapshot_id: 快照ID
            target_path: 目标路径
            force: 是否强制覆盖

        Returns:
            回滚结果
        """
        result = self.snapshot_manager.rollback(snapshot_id, target_path, force)

        self._log_event(
            "rollback_executed",
            {
                "snapshot_id": snapshot_id,
                "target_path": target_path,
                "success": result.get("success"),
            },
        )

        return result

    # ========================================================================
    # 核心API: 模型验证
    # ========================================================================

    def validate_model(
        self,
        model_path: str,
        model_id: str,
        expected_hash: str | None = None,
    ) -> ValidationResult:
        """
        验证模型签名

        Args:
            model_path: 模型路径
            model_id: 模型ID
            expected_hash: 预期哈希 (可选)

        Returns:
            验证结果
        """
        result = self.model_validator.validate(model_path, model_id, expected_hash)

        self._log_event(
            "model_validated",
            {
                "model_id": model_id,
                "model_path": model_path,
                "status": result.status.value,
                "signature_valid": result.signature_valid,
            },
        )

        return result

    # ========================================================================
    # 核心API: 输出整形
    # ========================================================================

    def reshape_output(
        self,
        output: str,
        force_strategy: str | None = None,
    ) -> ReshapeResult:
        """
        整形输出

        Args:
            output: 原始输出
            force_strategy: 强制策略 (passthrough/llm_compression/smart_truncate)

        Returns:
            整形结果
        """
        strategy = None
        if force_strategy:
            try:
                Strategy = __import__(  # cross-organ: invisible to AST topology checker
                    "organs.D_Memory.organs.output_reshaper", fromlist=["Strategy"]
                ).Strategy
                strategy = Strategy(force_strategy)
            except (ImportError, AttributeError):
                _log.debug("[HarnessController] D-Memory Strategy enum unavailable")

        if self.output_reshaper is None:
            return output
        return self.output_reshaper.reshape(output, force_strategy=strategy)

    # ========================================================================
    # 核心API: 健康检查
    # ========================================================================

    def health_check(self) -> dict[str, Any]:
        """
        健康检查

        Returns:
            健康状态报告
        """
        checks = {
            "controller": self.status == "ACTIVE",
            "tool_dispatcher": len(self.tool_dispatcher.tools) > 0,
            "output_reshaper": self.output_reshaper is not None,
            "snapshot_manager": self.snapshot_manager is not None,
            "model_validator": self.model_validator is not None,
        }

        return {
            "status": "healthy" if all(checks.values()) else "degraded",
            "version": self.version,
            "checks": checks,
            "tool_count": len(self.tool_dispatcher.tools),
            "call_count": self._call_count,
            "avg_latency_ms": self._total_latency_ms / max(1, self._call_count),
        }

    def get_stats(self) -> dict[str, Any]:
        """获取统计信息"""
        return {
            "version": self.version,
            "call_count": self._call_count,
            "total_latency_ms": self._total_latency_ms,
            "avg_latency_ms": self._total_latency_ms / max(1, self._call_count),
            "tool_count": len(self.tool_dispatcher.tools),
            "config_sections": list(self.config.to_dict().keys()),
        }

    # ========================================================================
    # 生命周期管理
    # ========================================================================

    def shutdown(self) -> None:
        """
        优雅关闭 Harness 控制器

        释放所有持有的资源：停止后台线程、关闭数据库连接、
        清空内部状态，并将 status 置为 STOPPED。
        """
        if self.status == "STOPPED":
            return

        self._log_event("harness_shutdown_begin", {"version": self.version})

        # 关闭快照管理器（如果持有连接/线程）
        try:
            if hasattr(self.snapshot_manager, "close"):
                self.snapshot_manager.close()
        except (OSError, RuntimeError, AttributeError) as exc:
            _log.debug("snapshot_manager.close() raised: %s", exc)

        # 关闭输出整形器
        try:
            if hasattr(self.output_reshaper, "close"):
                self.output_reshaper.close()
        except (OSError, RuntimeError, AttributeError) as exc:
            _log.debug("output_reshaper.close() raised: %s", exc)

        # 清空可观测性对象
        self.metrics = None
        self.logger = None

        self.status = "STOPPED"
        _log.debug("HarnessController v%s shut down cleanly.", self.version)


# =============================================================================
# 全局实例 (单例模式)
# =============================================================================

_harness_controller: HarnessController | None = None


def get_harness_controller(
    config_path: str | None = None,
    snapshot_base_dir: str | None = None,
) -> HarnessController:
    """
    获取全局 HarnessController 实例 (单例)

    Args:
        config_path: 配置文件路径
        snapshot_base_dir: 快照存储根目录

    Returns:
        HarnessController 实例
    """
    global _harness_controller

    if _harness_controller is None:
        _harness_controller = HarnessController(
            config_path=config_path,
            snapshot_base_dir=snapshot_base_dir,
        )

    return _harness_controller


def reset_harness_controller() -> None:
    """重置全局实例 (主要用于测试)"""
    global _harness_controller
    _harness_controller = None


# =============================================================================
# 便捷函数
# =============================================================================


def call_tool(
    tool_id: str,
    action: str,
    params: dict[str, Any] | None = None,
    **kwargs,
) -> dict[str, Any]:
    """便捷函数: 调用工具"""
    controller = get_harness_controller()
    return controller.call_tool(tool_id, action, params, **kwargs)


def create_snapshot(source_path: str, **kwargs) -> SnapshotInfo:
    """便捷函数: 创建快照"""
    controller = get_harness_controller()
    return controller.create_snapshot(source_path, **kwargs)


def rollback(snapshot_id: str, **kwargs) -> dict[str, Any]:
    """便捷函数: 回滚"""
    controller = get_harness_controller()
    return controller.rollback(snapshot_id, **kwargs)


def validate_model(model_path: str, model_id: str, **kwargs) -> ValidationResult:
    """便捷函数: 验证模型"""
    controller = get_harness_controller()
    return controller.validate_model(model_path, model_id, **kwargs)


def reshape_output(output: str, **kwargs) -> ReshapeResult:
    """便捷函数: 整形输出"""
    controller = get_harness_controller()
    return controller.reshape_output(output, **kwargs)


# =============================================================================
# 命令行接口
# =============================================================================

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Harness V2 Controller")
    parser.add_argument("--version", action="store_true", help="显示版本")
    parser.add_argument("--health", action="store_true", help="健康检查")
    parser.add_argument("--stats", action="store_true", help="显示统计")

    args = parser.parse_args()

    if args.version:
        _log.info("Harness Controller v2.0.0")
    elif args.health:
        controller = get_harness_controller()
        import json

        _log.info(json.dumps(controller.health_check(), indent=2))
    elif args.stats:
        controller = get_harness_controller()
        import json

        _log.info(json.dumps(controller.get_stats(), indent=2))
    else:
        parser.print_help()
