"""
🔧 统一模块加载器 - 带有 Fallback 策略

中心化系统模块加载，防止代码库中脆弱的导入链。
替代了在多个地方重复的三层 try-except 模式。

示例:
    >>> BrainClass = SystemLoader.load(
    ...     candidates=["neural_pulsar", "neural-pulsar"],
    ...     symbol="NeuralPulsarDaemon",
    ...     fallback=MockPulsar
    ... )

Features:
    - 自动尝试多个模块名候选项
    - 支持 fallback 实现
    - 缓存已加载模块
    - 处理 underscore 和 kebab-case 和的模块命名
"""

import importlib
import logging
from pathlib import Path
from typing import Any, Optional, List

from exceptions import ModuleLoadError

logger = logging.getLogger(__name__)


class SystemLoaderError(Exception):
    """系统加载器异常。

    当必需的模块无法加载且未提供 fallback 时抛出。
    """

    pass


class _StubHealthManager:
    """健康管理器 Fallback 实现。

    当真实的 SystemHealthManager 无法加载时使用。
    提供基本的接口兼容性，确保系统不崩溃。
    """

    def __init__(self) -> None:
        self.db_path = None
        self.archive_dir = None

    def evaluate_system_health(self) -> dict:
        """评估系统健康状态。

        Returns:
            包含 status, load 和 fallback 标志的字典
        """
        return {"status": "ok", "load": 0.5, "fallback": True}

    def get_degradation_level(self, load: float) -> int:
        """根据负载计算降级等级。

        Args:
            load: 系统负载（0.0-1.0）

        Returns:
            降级等级 (0-3)
        """
        if load > 0.95:
            return 3
        elif load > 0.90:
            return 2
        elif load > 0.75:
            return 1
        return 0

    def handle_emergency(self) -> None:
        """处理紧急情况（stub 实现）。"""
        logger.warning("[HealthManager Stub] Emergency handling (stub)")


class _StubInterruptManager:
    """中断管理器 Fallback 实现。

    当真实的 InterruptManager 无法加载时使用。
    """

    def __init__(self, queue_path: Optional[str] = None) -> None:
        self.queue_path = queue_path

    def check_for_preemption(self, level: int) -> None:
        """检查是否有中断抢占（stub 实现）。

        Args:
            level: 中断级别

        Returns:
            总是返回 None
        """
        return None


class SystemLoader:
    """
    系统模块中心加载器，带有自动 fallback 处理。

    缓存已加载的模块以避免重复导入。

    Attributes:
        _cache: 模块缓存字典

    Example:
        >>> # 加载必需模块
        >>> Governor = SystemLoader.load(
        ...     candidates=["in_situ_governor", "in-situ-governor"],
        ...     symbol="InSituGovernor",
        ...     required=True
        ... )
        >>>
        >>> # 加载可选模块带 fallback
        >>> Processor = SystemLoader.load(
        ...     candidates=["processor"],
        ...     symbol="HybridMemoryProcessor",
        ...     fallback=StubProcessor
        ... )
    """

    _cache: dict = {}  # Module cache

    @classmethod
    def load(
        cls,
        candidates: List[str],
        symbol: str,
        fallback: Optional[Any] = None,
        required: bool = False,
    ) -> Any:
        """
        从一组候选模块中加载符号。

        按顺序尝试候选模块，直到找到符号或全部失败。

        Args:
            candidates: 要尝试的模块名列表（按顺序）
            symbol: 要加载的类/函数名
            fallback: 如果找不到模块时使用的 fallback 对象
            required: 如果为 True，找不到时会抛出异常

        Returns:
            加载的符号或 fallback 对象

        Raises:
            SystemLoaderError: 当 required=True 且找不到符号时

        Example:
            >>> # 尝试多个模块名称
            >>> EventLog = SystemLoader.load(
            ...     candidates=["event_log", "event-log", "eventlog"],
            ...     symbol="EventLogManager",
            ...     required=True
            ... )
        """
        cache_key = f"{candidates[0]}:{symbol}"
        if cache_key in cls._cache:
            return cls._cache[cache_key]

        last_error = None

        for module_name in candidates:
            try:
                actual_module_name = module_name
                try:
                    module = importlib.import_module(module_name)
                except ImportError:
                    # Try underscore version if original failed
                    if "-" in module_name:
                        actual_module_name = module_name.replace("-", "_")
                        module = importlib.import_module(actual_module_name)
                    else:
                        raise

                if hasattr(module, symbol):
                    result = getattr(module, symbol)
                    cls._cache[cache_key] = result
                    logger.debug(f"✓ Loaded {symbol} from {actual_module_name}")
                    return result
                else:
                    logger.debug(f"✗ Module {actual_module_name} found but symbol {symbol} missing")
                    last_error = AttributeError(
                        f"Symbol '{symbol}' not found in module '{actual_module_name}'"
                    )

            except ImportError as e:
                last_error = e
                logger.debug(f"✗ Failed to import {module_name}: {e}")
                continue
            except AttributeError as e:
                last_error = e
                logger.debug(f"✗ Symbol error in {module_name}: {e}")
                continue
            except Exception as e:
                logger.exception(f"✗ Unexpected error loading {module_name}")
                last_error = e
                continue

        # All candidates failed
        if required:
            raise ModuleLoadError(
                module_name=candidates[0], symbol=symbol, original_error=last_error
            )

        if fallback is not None:
            logger.info(f"Using fallback for {symbol}")
            cls._cache[cache_key] = fallback
            return fallback

        logger.warning(f"⚠️ Symbol {symbol} not found and no fallback provided")
        return None


# Pre-defined loaders for common SharedBrain modules
class ModuleLoaders:
    """Convenience loaders for standard SharedBrain modules."""

    @classmethod
    def load_neural_pulsar(cls):
        """Load NeuralPulsarDaemon with noop fallback."""

        class _NoopPulsar:
            def __init__(self, *args, **kwargs):
                pass

            def start(self):
                logger.warning("NeuralPulsarDaemon not available, using noop")

            def stop(self):
                pass

        return SystemLoader.load(
            candidates=["neural_pulsar_daemon", "neural_pulsar", "neural-pulsar-daemon"],
            symbol="NeuralPulsarDaemon",
            fallback=_NoopPulsar,
            required=False,
        )

    @classmethod
    def load_governor(cls):
        """Load InSituGovernor - CRITICAL, no fallback."""
        return SystemLoader.load(
            candidates=["in_situ_governor", "in_situ_governor", "in-situ-governor"],
            symbol="InSituGovernor",
            fallback=None,
            required=True,
        )

    @classmethod
    def load_event_log(cls):
        """Load EventLogManager - CRITICAL, no fallback."""
        return SystemLoader.load(
            candidates=["event_log", "event_log", "event-log"],
            symbol="EventLogManager",
            fallback=None,
            required=True,
        )

    @classmethod
    def load_interrupt_manager(cls):
        """Load InterruptManager with fallback."""
        return SystemLoader.load(
            candidates=["interrupt_manager", "interrupt_manager", "interrupt-manager"],
            symbol="InterruptManager",
            fallback=_StubInterruptManager,
            required=False,
        )

    @classmethod
    def load_health_manager(cls):
        """Load SystemHealthManager with fallback."""
        return SystemLoader.load(
            candidates=["health_manager", "health_manager", "health-manager"],
            symbol="SystemHealthManager",
            fallback=_StubHealthManager,
            required=False,
        )


if __name__ == "__main__":
    # Simple test
    logging.basicConfig(level=logging.DEBUG)
    print("✓ SystemLoader module loaded successfully")
