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

from __future__ import annotations

import importlib
import logging
import os
import sys
from pathlib import Path
from types import ModuleType
from typing import Any


# 🎯 Path Resolution Strategy: Find SharedBrain Root
def _resolve_system_root() -> Path:
    """Find the SharedBrain root directory robustly."""
    current = Path(__file__).resolve()
    # Ensure we go high enough to reach the real workspace root
    # Search for the directory that contains both '00-origin' and '08-infrastructure'
    for parent in current.parents:
        if (parent / "00-origin").exists() and (parent / "08-infrastructure").exists():
            return parent
    return current.parents[3]


SYSTEM_ROOT = _resolve_system_root()


# 🎯 Auto-Pathing: Ensure core system directories are in sys.path
_CORE_PATHS = [
    SYSTEM_ROOT,
    SYSTEM_ROOT / "04-governance" / "02-standards",
    SYSTEM_ROOT / "08-infrastructure" / "02-systems",
    SYSTEM_ROOT / "08-infrastructure" / "02-systems" / "core",
    SYSTEM_ROOT / "08-infrastructure" / "02-systems" / "governance",
    SYSTEM_ROOT / "08-infrastructure" / "02-systems" / "pao",
    SYSTEM_ROOT / "08-infrastructure" / "02-systems" / "memory",
    SYSTEM_ROOT / "08-infrastructure" / "02-systems" / "matrix",
    SYSTEM_ROOT / "08-infrastructure" / "04-operators" / "os_proxy",
]

# 🎯 Force absolute imports for critical operators
os_proxy_path = str(SYSTEM_ROOT / "08-infrastructure" / "04-operators" / "os_proxy")
if os_proxy_path not in sys.path:
    sys.path.insert(0, os_proxy_path)

for p in _CORE_PATHS:
    if p.exists():
        path_str = str(p)
        if path_str not in sys.path:
            sys.path.insert(0, path_str)

from exceptions import ModuleLoadError  # noqa: E402

logger = logging.getLogger(__name__)


class SystemLoaderError(Exception):
    """系统加载器异常。

    当必需的模块无法加载且未提供 fallback 时抛出。
    """

    pass


class _StubHealthManager:
    """健康管理器 Fallback 实现 - P0-4 Fix: Real security checks.

    当真实的 SystemHealthManager 无法加载时使用。
    提供真实的健康检查，而不是无条件返回 ok。
    """

    def __init__(self) -> None:
        self.db_path = None
        self.archive_dir = None

    def evaluate_system_health(self) -> dict[str, Any]:
        """评估系统健康状态 - 真实检查实现。

        检查数据库大小和待处理事件比率，返回真实的健康状态。

        Returns:
            包含 status, load 和 fallback 标志的字典
        """
        import sqlite3

        db_path = self.db_path
        if not db_path or not os.path.exists(db_path):
            return {"status": "unknown", "load": 0.5, "fallback": True}

        try:
            size_ratio = 0.0
            pending_ratio = 0.0

            # Check database size
            try:
                db_size = os.path.getsize(db_path)
                size_ratio = min(1.0, db_size / (100 * 1024 * 1024))  # 100MB threshold
            except OSError:
                size_ratio = 0.5

            # Check pending event ratio
            try:
                with sqlite3.connect(db_path) as conn:
                    cursor = conn.execute("SELECT COUNT(*) FROM events")
                    total = int(cursor.fetchone()[0] or 0)

                    if total > 0:
                        cursor = conn.execute(
                            "SELECT COUNT(*) FROM events WHERE status IN ('pending', 'frozen')"
                        )
                        pending = int(cursor.fetchone()[0] or 0)
                        pending_ratio = pending / total
            except sqlite3.Error:
                pending_ratio = 0.0

            load = min(1.0, size_ratio * 0.55 + pending_ratio * 0.45)

            # Determine status based on load thresholds
            if load >= 0.95:
                status = "critical"
            elif load >= 0.90:
                status = "degraded"
            elif load >= 0.70:
                status = "warning"
            else:
                status = "healthy"

            return {"status": status, "load": round(load, 3), "fallback": True}
        except Exception:
            return {"status": "error", "load": 0.5, "fallback": True}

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
    """中断管理器 Fallback 实现 - P0-4 Fix: Real preemption checks.

    当真实的 InterruptManager 无法加载时使用。
    执行真实的中断队列检查。
    """

    def __init__(self, queue_path: str | None = None) -> None:
        self.queue_path = queue_path

    def check_for_preemption(self, level: int) -> dict[str, Any] | None:
        """检查是否有中断抢占 - 真实实现。

        Args:
            level: 中断级别

        Returns:
            抢占中断信息或 None
        """
        import json

        if not self.queue_path or not os.path.exists(self.queue_path):
            return None

        try:
            with open(self.queue_path, encoding="utf-8") as f:
                queue: list[dict[str, Any]] = json.load(f)

            pending = [i for i in queue if i.get("status") == "pending"]
            if not pending:
                return None

            # Find highest priority pending interrupt
            highest: dict[str, Any] = min(pending, key=lambda x: x.get("level", 3))
            if highest.get("level", 3) < level:
                return highest
            return None
        except Exception:
            return None


class _NoopConsensus:
    """ConsensusEngine Fallback 实现 - RFC-010."""

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        pass

    def initiate_vote(self, *args: Any, **kwargs: Any) -> None:
        logger.warning("[Consensus Stub] initiate_vote skipped")

    def get_status(self, *args: Any, **kwargs: Any) -> str:
        return "STUB"


class LazyCognitiveProxy:
    """认知模块延迟代理 - RFC-025.

    只有在调用具体方法时，才会通过 ServiceGuard 尝试激活本地认知引擎。
    """

    def __init__(self, candidates: list[str], symbol: str, root_dir: Path) -> None:
        self._candidates = candidates
        self._symbol = symbol
        self._root_dir = root_dir
        self._instance: Any = None

    def _ensure_active(self) -> Any:
        if self._instance is None:
            # 动态导入防止循环依赖
            try:
                from service_guard import get_service_guard
                guard = get_service_guard(self._root_dir)
                # 触发 ACEA 唤醒协议
                guard.wake_up("ollama")
            except ImportError:
                logger.warning("[LazyProxy] ServiceGuard not found, proceeding without auto-wake")

            # 执行真实加载
            # 如果 symbol 是 "module"，则返回整个模块
            if self._symbol == "__module__":
                import importlib
                for mod_name in self._candidates:
                    try:
                        self._instance = importlib.import_module(mod_name)
                        break
                    except ImportError:
                        continue
                if not self._instance:
                    raise ModuleLoadError(module_name=self._candidates[0], symbol="module")
            else:
                self._instance = SystemLoader.load(
                    candidates=self._candidates,
                    symbol=self._symbol,
                    required=True
                )
        return self._instance

    def __getattr__(self, name: str) -> Any:
        instance = self._ensure_active()
        return getattr(instance, name)

    def __call__(self, *args: Any, **kwargs: Any) -> Any:
        instance = self._ensure_active()
        return instance(*args, **kwargs)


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

    _cache: dict[str, Any] = {}  # Module cache

    @classmethod
    def load(
        cls,
        candidates: list[str],
        symbol: str,
        fallback: Any = None,
        required: bool = False,
    ) -> Any:
        """
        Dynamically load a symbol from a list of candidate module names.
        """
        import importlib

        importlib.invalidate_caches()  # Ensure new paths are recognized

        cache_key = f"{','.join(candidates)}::{symbol}"
        if cache_key in cls._cache:
            return cls._cache[cache_key]

        last_error: Exception | None = None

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
    def load_pulse_engine(cls) -> Any:
        """Load HivePulseEngine (RFC-026)."""
        return SystemLoader.load(
            candidates=["pulse_engine"],
            symbol="HivePulseEngine",
            required=True
        )

    @classmethod
    def load_neural_pulsar(cls) -> Any:
        """[DEPRECATED] Use load_pulse_engine instead."""
        logger.warning("DEPRECATED: NeuralPulsarDaemon is being replaced by HivePulseEngine (RFC-026)")

        class _NoopPulsar:
            def __init__(self, *args: Any, **kwargs: Any) -> None:
                pass

            def start(self) -> None:
                logger.warning("NeuralPulsarDaemon not available, using noop")

            def stop(self) -> None:
                pass

        return SystemLoader.load(
            candidates=["neural_pulsar_daemon", "neural_pulsar", "neural-pulsar-daemon"],
            symbol="NeuralPulsarDaemon",
            fallback=_NoopPulsar,
            required=False,
        )

    @classmethod
    def load_governor(cls) -> Any:
        """Load InSituGovernor - CRITICAL, no fallback."""
        return SystemLoader.load(
            candidates=["in_situ_governor", "in_situ_governor", "in-situ-governor"],
            symbol="InSituGovernor",
            fallback=None,
            required=True,
        )

    @classmethod
    def load_event_log(cls) -> Any:
        """Load EventLogManager - CRITICAL, no fallback."""
        return SystemLoader.load(
            candidates=["event_log", "event_log", "event-log"],
            symbol="EventLogManager",
            fallback=None,
            required=True,
        )

    @classmethod
    def load_interrupt_manager(cls) -> Any:
        """Load InterruptManager with fallback."""
        return SystemLoader.load(
            candidates=["interrupt_manager", "interrupt_manager", "interrupt-manager"],
            symbol="InterruptManager",
            fallback=_StubInterruptManager,
            required=False,
        )

    @classmethod
    def load_health_manager(cls) -> Any:
        """Load SystemHealthManager with fallback."""
        return SystemLoader.load(
            candidates=["health_manager", "health_manager", "health-manager"],
            symbol="SystemHealthManager",
            fallback=_StubHealthManager,
            required=False,
        )

    @classmethod
    def load_health_radar(cls) -> Any:
        """Load SystemHealthRadar - Observability module."""
        return SystemLoader.load(
            candidates=["system_health_radar", "system-health-radar"],
            symbol="SystemHealthRadar",
            required=False,
        )

    @classmethod
    def load_consensus_engine(cls) -> Any:
        """Load ConsensusEngine with fallback."""
        return SystemLoader.load(
            candidates=["consensus_engine", "consensus-engine"],
            symbol="ConsensusEngine",
            fallback=_NoopConsensus,
            required=False,
        )

    @classmethod
    def load_synapse(cls) -> LazyCognitiveProxy:
        """加载 Synapse 感知引擎 - RFC-025 Lazy Activation."""
        return LazyCognitiveProxy(
            candidates=["synapse"],
            symbol="__module__",
            root_dir=SYSTEM_ROOT
        )

    @classmethod
    def load_economy_ledger(cls) -> Any:
        """Load NectarLedger (RFC-015)."""
        return SystemLoader.load(
            candidates=["economy", "nectar_ledger"],
            symbol="NectarLedger",
            required=True
        )

    @classmethod
    def load_proxy_trap(cls) -> tuple[Any, Any]:
        """Load and activate ProxyTrap."""
        trap_class = SystemLoader.load(
            candidates=["proxy_trap", "proxy-trap"], symbol="ProxyTrap", required=False
        )
        if trap_class:
            # We also need the controller instance if available
            module: ModuleType = importlib.import_module(trap_class.__module__)
            controller = getattr(module, "trap_controller", None)
            return trap_class, controller
        return None, None


if __name__ == "__main__":
    # Simple test
    logging.basicConfig(level=logging.DEBUG)
    print("✓ SystemLoader module loaded successfully")
