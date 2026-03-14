
"""
---
Type: Engine
Status: ACTIVE
Version: 1.0.0
Owner: "@Kiro"
Layer: L1
Summary: SelfHealer - Orchestrates D-Genesis and D-Logos for autonomous recovery.
---
"""

from __future__ import annotations

import logging
from typing import Any, Dict
from .health_trigger import HealthThresholdTrigger

_log = logging.getLogger(__name__)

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

    async def heal(self, score: float, context: dict):
        """
        核心自愈逻辑.

        Args:
            score: Current health score.
            context: Dictionary with slo_report and other metrics.
        """
        _log.info(f"🚑 [SelfHealer] Initiating recovery sequence (Score: {score*100:.1f}/100)")
        
        slo_report = context.get("slo_report", [])
        slow_endpoints = [r["endpoint"] for r in slo_report if r["p99"] > 1000]
        
        if not slow_endpoints:
            _log.info("[SelfHealer] No specific slow endpoints identified for auto-fix.")
            return

        # 1. 联动 D-Genesis 生成自愈策略
        try:
            from organs.D_Genesis.organs.evolution_forge import global_forge
            
            # [PB-5] 调用真实的 LLM 分析逻辑 (Phase 2 Task 1)
            strategy = global_forge.analyze_and_propose_healing(score, context)
            
            if not strategy:
                _log.warning("[SelfHealer] D-Genesis failed to produce a healing strategy.")
                return

            _log.info(f"🧪 [D-Genesis] Strategy generated: {strategy.get('action')} for {strategy.get('target')}")
            
        except (ImportError, AttributeError) as e:
            _log.warning(f"⚠️ [SelfHealer] D-Genesis interaction failed: {e}")
            return

        # 2. 联动相关器官执行自动修复 (Phase 2 Task 2)
        action = strategy.get("action")
        target = strategy.get("target")
        
        try:
            if action == "AUTO_FIX_SQL_INDEX":
                from organs.D_Memory.organs.fact_graph import Graph
                # 假设 target 是列名
                success = Graph.create_index(target)
                if success:
                    _log.info(f"✅ [SelfHealer] SQL Index '{target}' created successfully.")
                else:
                    _log.warning(f"❌ [SelfHealer] Failed to create SQL Index '{target}'.")

            elif action == "AUTO_FIX_METADATA":
                from organs.D_Logos.organs.auto_fix_engine import AutoFixEngine
                from pathlib import Path
                engine = AutoFixEngine()
                
                # 尝试根据 endpoint 推断文件路径 (此处为简化逻辑)
                file_path = Path(target.replace("bos://", "").replace("/", "_") + ".py")
                if not file_path.exists():
                    # 回退到 SLO 报告中第一个慢端点对应的文件 (模拟)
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
                _log.info(f"💡 [SelfHealer] Strategy '{action}' requires manual intervention or is just a suggestion.")

            _log.info("✅ [SelfHealer] Recovery sequence cycle completed.")
            
        except (ImportError, Exception) as e:
            _log.error(f"⚠️ [SelfHealer] Execution of healing strategy failed: {e}")
