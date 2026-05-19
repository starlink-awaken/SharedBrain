from __future__ import annotations

"""
---
Type: Engine
Status: ACTIVE
Version: 1.0.0
Owner: "@Kiro"
Layer: L1
Summary: SelfHealer - Orchestrates D-Genesis and D-Logos for autonomous recovery.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Self Healer ≡ Module
# 内涵 ≝ {Self, Healer}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, SelfHealer)}
# 功能 ⊢ {Self_Healer, Init_Self, Validate_Healer}
# =============================================================================



import importlib
import logging

from .health_trigger import HealthThresholdTrigger

_log = logging.getLogger(__name__)


def _load_global_forge() -> object | None:
    """Resolve the optional D-Genesis forge lazily."""
    try:
        module = importlib.import_module("organs.D_Genesis.organs.evolution_forge")
    except ImportError:
        return None
    return getattr(module, "global_forge", None)


def _load_fact_graph_class() -> object | None:
    """Resolve the optional D-Memory fact graph class lazily."""
    try:
        module = importlib.import_module("organs.D_Memory.organs.fact_graph")
    except ImportError:
        return None
    return getattr(module, "Graph", None)


def _load_auto_fix_engine_class() -> object | None:
    """Resolve the optional D-Logos metadata fixer lazily."""
    try:
        module = importlib.import_module("organs.D_Logos.organs.auto_fix_engine")
    except ImportError:
        return None
    return getattr(module, "AutoFixEngine", None)


class SelfHealer:
    """
    [PB-5] 自愈协调器：联动 Genesis 策略生成与 Logos 自动执行。
    """

    def __init__(self, trigger: HealthThresholdTrigger):
        """
        Initialize healer with a trigger.

        Args:
            trigger: HealthThresholdTrigger instance.
        """
        self.trigger = trigger
        self.trigger.add_handler(self.heal)

    async def heal(self, score: float, context: dict[str, object]) -> None:
        """
        核心自愈逻辑.

        Args:
            score: Current health score.
            context: Dictionary with slo_report and other metrics.
        """
        _log.info(f"🚑 [SelfHealer] Initiating recovery sequence (Score: {score * 100:.1f}/100)")

        slo_report = context.get("slo_report", [])
        slow_endpoints = [r["endpoint"] for r in slo_report if r["p99"] > 1000]

        if not slow_endpoints:
            _log.info("[SelfHealer] No specific slow endpoints identified for auto-fix.")
            return

        # 1. 联动 D-Genesis 生成自愈策略
        try:
            global_forge = _load_global_forge()
            if global_forge is None:
                raise ImportError("global_forge unavailable")

            # [PB-5] 调用真实的 LLM 分析逻辑 (Phase 2 Task 1)
            strategy = global_forge.analyze_and_propose_healing(score, context)

            if not strategy:
                _log.warning("[SelfHealer] D-Genesis failed to produce a healing strategy.")
                return

            _log.info(
                f"🧪 [D-Genesis] Strategy generated: {strategy.get('action')} for {strategy.get('target')}"
            )

        except (ImportError, AttributeError) as e:
            _log.warning(f"⚠️ [SelfHealer] D-Genesis interaction failed: {e}")
            return

        # 2. 联动相关器官执行自动修复 (Phase 2 Task 2)
        action = strategy.get("action")
        target = strategy.get("target")

        try:
            if action == "AUTO_FIX_SQL_INDEX":
                graph_cls = _load_fact_graph_class()
                if graph_cls is None:
                    raise ImportError("Graph unavailable")

                # 假设 target 是列名
                success = graph_cls.create_index(target)
                if success:
                    _log.info(f"✅ [SelfHealer] SQL Index '{target}' created successfully.")
                else:
                    _log.warning(f"❌ [SelfHealer] Failed to create SQL Index '{target}'.")

            elif action == "AUTO_FIX_METADATA":
                from pathlib import Path

                auto_fix_engine_cls = _load_auto_fix_engine_class()
                if auto_fix_engine_cls is None:
                    raise ImportError("AutoFixEngine unavailable")

                engine = auto_fix_engine_cls()

                # [PB-5] Enhanced URI -> File mapping
                URI_MAP = {
                    "bos://memory/fact/write": "organs/D-Memory/organs/fact_graph.py",
                    "bos://gateway/p2p/broadcast": "organs/D-Gateway/organs/p2p_discovery.py",
                    "bos://execution/task/list": "organs/D-Execution/organs/execution_coordinator.py",
                    "bos://genesis/ego/spark": "organs/D-Genesis/organs/ego_engine.py",
                }

                file_path = None
                if target in URI_MAP:
                    file_path = Path(URI_MAP[target])
                else:
                    # Heuristic: try to find the module path
                    clean_target = target.replace("bos://", "")
                    # e.g., memory/fact -> organs/D-Memory/organs/fact_graph.py
                    parts = clean_target.split("/")
                    if len(parts) >= 2:
                        domain = parts[0].capitalize()
                        potential = Path(f"organs/D-{domain}/organs/{parts[1]}.py")
                        if potential.exists():
                            file_path = potential

                if not file_path or not file_path.exists():
                    # Fallback to fact_graph if everything else fails (legacy)
                    file_path = Path("organs/D-Memory/organs/fact_graph.py")

                _log.info(f"🛠️ [D-Logos] Executing auto-fix for {file_path}...")
                # 使用 Phase 3 实装的 fix_metadata
                suggested = {"Status": "ACTIVE", "AutoHealed": "True"}
                result = engine.fix_metadata(file_path, suggested, dry_run=False)

                if result.success:
                    _log.info(f"✅ [SelfHealer] Metadata for {file_path} repaired.")
                else:
                    _log.warning(f"❌ [SelfHealer] Metadata repair failed for {file_path}.")

            else:
                _log.info(
                    f"💡 [SelfHealer] Strategy '{action}' requires manual intervention or is just a suggestion."
                )

            _log.info("✅ [SelfHealer] Recovery sequence cycle completed.")
        except (ImportError, OSError) as e:
            _log.error(f"⚠️ [SelfHealer] Execution of healing strategy failed: {e}")
