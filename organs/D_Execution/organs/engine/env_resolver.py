from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""


import json
import logging
import os
from pathlib import Path
from typing import Protocol

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Microkernel_Component ≡ System_Bus
# 内涵 ≝ {Routing, Scheduling, Communication}
# 外延 ≝ {m | m ∈ Z-Microkernel ∧ orchestrates(m, Communication)}
# 功能 ⊢ {RouteMessages, ScheduleTasks, ManageBus}
# =============================================================================

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Sage'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-07_soft_coding_axiom.md
Layer: L3
---
"""
# 🌐 环境解析器 (EnvResolver)
# 目的: 消除代码中的物理硬编码，实现逻辑路径到物理路径的映射。

_log = logging.getLogger(__name__)
# 导入指标系统（可选，不存在时使用空操作替代）


# 导入指标系统（可选，不存在时使用空操作替代）
try:
    from .metrics import get_registry
except ImportError:

    class _Counter(Protocol):
        def inc(self, *a: object, **kw: object) -> None: ...

        def dec(self, *a: object, **kw: object) -> None: ...

        def get(self) -> int: ...

    class _Gauge(Protocol):
        def set(self, *a: object, **kw: object) -> None: ...

        def inc(self, *a: object, **kw: object) -> None: ...

        def dec(self, *a: object, **kw: object) -> None: ...

        def get(self) -> int: ...

    class _Histogram(Protocol):
        def observe(self, *a: object, **kw: object) -> None: ...

        def get_stats(self) -> dict[str, float | int]: ...

    class _Registry(Protocol):
        def counter(self, *a: object, **kw: object) -> _Counter: ...

        def gauge(self, *a: object, **kw: object) -> _Gauge: ...

        def histogram(self, *a: object, **kw: object) -> _Histogram: ...

    def get_registry() -> _Registry:
        class _NoopCounter:
            def inc(self, *a: object, **kw: object) -> None:
                pass

            def dec(self, *a: object, **kw: object) -> None:
                pass

            def get(self) -> int:
                return 0

        class _NoopGauge:
            def set(self, *a: object, **kw: object) -> None:
                pass

            def inc(self, *a: object, **kw: object) -> None:
                pass

            def dec(self, *a: object, **kw: object) -> None:
                pass

            def get(self) -> int:
                return 0

        class _NoopHistogram:
            def observe(self, *a: object, **kw: object) -> None:
                pass

            def get_stats(self) -> dict[str, float | int]:
                return {"count": 0, "sum": 0, "avg": 0}

        class _NoopRegistry:
            def counter(self, *a: object, **kw: object) -> _NoopCounter:
                return _NoopCounter()

            def gauge(self, *a: object, **kw: object) -> _NoopGauge:
                return _NoopGauge()

            def histogram(self, *a: object, **kw: object) -> _NoopHistogram:
                return _NoopHistogram()

        return _NoopRegistry()


class EnvResolver:
    _instance: EnvResolver | None = None

    def __new__(cls) -> EnvResolver:
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._load_config()
            cls._instance._init_metrics()
        return cls._instance

    def _init_metrics(self) -> None:
        """初始化指标"""
        registry = get_registry()
        self._resolve_calls = registry.counter(
            "env_resolver_resolve_calls_total", "Total number of path resolution calls"
        )
        self._resolve_cache_hits = registry.counter(
            "env_resolver_cache_hits_total", "Total number of cache hits"
        )
        self._resolve_cache_misses = registry.counter(
            "env_resolver_cache_misses_total", "Total number of cache misses"
        )
        self._resolve_duration = registry.histogram(
            "env_resolver_resolve_duration_ms", "Path resolution duration in milliseconds"
        )

        # 清除缓存计数器
        self._cache_clears = registry.counter(
            "env_resolver_cache_clears_total", "Total number of cache clears"
        )

    def _load_config(self) -> None:
        # 读取 BOS_ROOT 环境变量
        bos_root = os.environ.get("BOS_ROOT")
        if not bos_root:
            raise ValueError(
                "BOS_ROOT environment variable is required. Please set it to the root directory of your B-OS installation."
            )
        self.root = Path(bos_root).resolve()

        # 优先读取 YAML 配置
        yaml_path = self.root / "Z-Core/ACT-env.yaml"
        json_path = self.root / "Z-Core/ACT-env.json"

        if yaml_path.exists():
            try:
                import yaml

                with open(yaml_path, encoding="utf-8") as f:
                    self.config = yaml.safe_load(f)
            except (yaml.YAMLError, OSError) as e:
                _log.error("%s: %s", type(e).__name__, e)
                # YAML 解析失败，尝试 JSON 或回退到空配置
                if json_path.exists():
                    with open(json_path, encoding="utf-8") as f:
                        self.config = json.load(f)
                else:
                    self.config = {"PATHS": {}}
        elif json_path.exists():
            with open(json_path, encoding="utf-8") as f:
                self.config = json.load(f)
        else:
            self.config = {"PATHS": {}}

    def resolve(self, alias: str, use_cache: bool = True) -> Path:
        """将逻辑别名解析为物理绝对路径

        Args:
            alias: 逻辑别名
            use_cache: 是否使用缓存（默认True）

        Returns:
            解析后的物理路径

        Raises:
            Exception: 无法解析别名
        """
        import time

        # 记录调用
        self._resolve_calls.inc()
        start_time = time.perf_counter()

        try:
            # 尝试从缓存获取
            if use_cache and hasattr(self, "_cache"):
                cached = self._cache.get(alias)
                if cached is not None:
                    self._resolve_cache_hits.inc()
                    self._resolve_duration.observe((time.perf_counter() - start_time) * 1000)
                    return cached

            # 缓存未命中
            if use_cache:
                self._resolve_cache_misses.inc()

            # 解析路径
            rel_path = self.config.get("PATHS", {}).get(alias)
            if not rel_path:
                # 尝试直接读取环境变量
                env_val = os.environ.get(alias)
                if env_val:
                    result = Path(env_val).resolve()
                else:
                    raise Exception(f"Unable to resolve logic path alias: {alias}")
            else:
                result = (self.root / rel_path).resolve()

            # 缓存结果
            if use_cache:
                if not hasattr(self, "_cache"):
                    self._cache = {}
                self._cache[alias] = result

            # 记录耗时
            duration = (time.perf_counter() - start_time) * 1000
            self._resolve_duration.observe(duration)

            return result

        except (TypeError, ValueError, AttributeError) as e:
            # 记录失败
            self._resolve_duration.observe((time.perf_counter() - start_time) * 1000)
            raise e

    def clear_cache(self) -> None:
        """清除路径缓存"""
        if hasattr(self, "_cache"):
            self._cache.clear()
            self._cache_clears.inc()

    def get_cache_stats(self) -> dict[str, int | list[str]]:
        """获取缓存统计信息"""
        if not hasattr(self, "_cache"):
            return {"size": 0, "keys": []}
        return {
            "size": len(self._cache),
            "keys": list(self._cache.keys()),
        }

    def get_root(self) -> Path:
        return self.root

    def get_threshold(self, key: str, default: object | None = None) -> object | None:
        return self.config.get("THRESHOLD", {}).get(key, default)


# 全局单例代理类（向后兼容）
class _ConfigProxy:
    """Config 的代理类，实现懒加载和向后兼容"""

    def __getattr__(self, name: str) -> object:
        """代理所有属性访问到 EnvResolver 单例"""
        instance = EnvResolver()
        return getattr(instance, name)

    def __setattr__(self, name: str, value: object) -> None:
        """代理所有属性设置到 EnvResolver 单例"""
        if name == "_instance":
            super().__setattr__(name, value)
        else:
            instance = EnvResolver()
            setattr(instance, name, value)


# 全局单例实例（延迟初始化）
Config = _ConfigProxy()
