from __future__ import annotations

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: Z-Microkernel
Summary: 'HotLoader: Atomic runtime module reloading with syntax validation and rollback.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Hot Loader ≡ Loader
# 内涵 ≝ {Hot, Loader}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, HotLoader)}
# 功能 ⊢ {Hot_Loader, Init_Hot, Validate_Loader}
# =============================================================================



import ast
import importlib
import inspect
import logging
import sys
from datetime import datetime
from typing import Any

_log = logging.getLogger(__name__)

class HotLoader:
    """
    [TRK-026] 动态热加载器 (HotLoader)
    支持在运行时安全地重新加载 Python 模块。
    """

    # 全局版本追踪 (In-Memory Registry)
    _generations: dict[str, int] = {}
    _patch_counts: dict[str, int] = {}
    _security_violations: dict[str, int] = {}

    @classmethod
    def get_generation(cls, module_name: str) -> int:
        """获取特定模块的代际版本。"""
        return cls._generations.get(module_name, 0)

    @classmethod
    def get_all_generations(cls) -> dict[str, int]:
        """获取所有已加载模块的代际列表。"""
        return dict(cls._generations)

    @classmethod
    def get_patch_counts(cls) -> dict[str, int]:
        """获取所有已加载模块的实例修补计数。"""
        return dict(cls._patch_counts)

    @classmethod
    def get_security_violations(cls) -> dict[str, int]:
        """获取所有模块的安全违规计数。"""
        return dict(cls._security_violations)

    def __init__(self):
        # 默认开启严格模式
        self._strict_mode = True

    def validate_source(self, code: str) -> bool:
        """
        使用 ast 解析验证源代码语法，并调用 SovereignShield 进行安全性审计。

        Args:
            code: Python 源代码字符串。

        Returns:
            True if valid and safe.

        Raises:
            SyntaxError: If parsing fails.
        """
        # 1. 基础语法检查
        ast.parse(code)

        # 2. 安全审计 (TRK-032)
        try:
            from nucleus.Z_Microkernel.syscall.sovereign_shield import get_sovereign_shield
            shield = get_sovereign_shield()
            if not shield.verify_code_integrity(code):
                _log.error("🛑 [HotLoader] Security audit failed for module source.")
                return False
        except (ImportError, AttributeError):
            # 如果 Shield 不可用，默认拒绝 (Secure by Default)
            _log.warning("⚠️ [HotLoader] SovereignShield unavailable, blocking load.")
            return False

        return True

    async def safe_reload(self, module_name: str) -> Any | None:
        """
        安全地重新加载一个已导入的模块。

        Args:
            module_name: 完整的模块路径 (例如 'organs.D_Memory.organs.fact_graph')

        Returns:
            The reloaded module object if success, None otherwise.
        """
        if module_name not in sys.modules:
            try:
                module = importlib.import_module(module_name)
                _log.info("📥 [HotLoader] Module '%s' imported for the first time.", module_name)
                return module
            except (ImportError, SyntaxError) as e:
                _log.error("❌ [HotLoader] Initial import of '%s' failed: %s", module_name, e)
                return None

        # Backup existing module reference
        old_module = sys.modules[module_name]

        try:
            # Check for syntax errors before attempting reload
            spec = importlib.util.find_spec(module_name)
            if not spec or not spec.origin:
                _log.error("❌ [HotLoader] Cannot find spec for module '%s'", module_name)
                return None

            with open(spec.origin, encoding="utf-8") as f:
                source = f.read()
                if not self.validate_source(source):
                    self._security_violations[module_name] = self._security_violations.get(module_name, 0) + 1
                    return None

            # Atomic swap using importlib.reload
            # Note: reload() updates the existing module object in place.
            reloaded_module = importlib.reload(old_module)

            # [TRK-027] 触发实例外科医生进行活体修补 (Live Instance Patching)
            try:
                from nucleus.Z_Microkernel.infrastructure.instance_registry import (
                    get_instance_registry,
                )
                from nucleus.Z_Microkernel.infrastructure.instance_surgeon import InstanceSurgeon

                registry = get_instance_registry()
                surgeon = InstanceSurgeon()

                # 遍历模块中定义的所有类
                for name, obj in inspect.getmembers(reloaded_module, inspect.isclass):
                    # 获取该类的所有活跃实例
                    instances = registry.get_instances_by_class(name)
                    for instance in instances:
                        # 执行指针交换
                        if surgeon.apply_patch(instance, obj):
                            self._patch_counts[module_name] = self._patch_counts.get(module_name, 0) + 1
            except (
                AttributeError,
                ImportError,
                OSError,
                RuntimeError,
                TypeError,
                ValueError,
            ) as e:
                _log.warning("⚠️ [HotLoader] Live patching failed: %s", e)

            # Increment generation
            self._generations[module_name] = self._generations.get(module_name, 0) + 1
            # Broadcast Event
            try:
                from nucleus.Z_Microkernel.organs.event_bus import (
                    BosEvent,
                    EventType,
                    get_event_bus,
                )
                get_event_bus().publish_sync(BosEvent(
                    event_type=EventType.MODULE_RELOADED,
                    source="system.hot_loader",
                    payload={
                        "module": module_name,
                        "generation": self._generations[module_name],
                        "timestamp": str(datetime.now())
                    }
                ))
            except (AttributeError, ImportError, OSError, RuntimeError, TypeError):
                pass

            _log.info("🔥 [HotLoader] Module '%s' reloaded successfully (Gen: %d).",
                     module_name, self._generations[module_name])
            return reloaded_module

        except (ImportError, OSError, RuntimeError, SyntaxError, TypeError) as e:
            _log.error("⚠️ [HotLoader] Reload of '%s' failed: %s. Rolling back...", module_name, e)
            # Re-inject the old module into sys.modules just in case it was purged
            sys.modules[module_name] = old_module
            return None
