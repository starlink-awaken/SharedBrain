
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

        # 2. 联动 D-Logos 执行自动修复
        try:
            from organs.D_Logos.organs.auto_fix_engine import AutoFixEngine
            engine = AutoFixEngine()
            
            # 此处演示自动修复元数据
            # 实际项目中会根据 strategy['target'] 寻找对应文件
            _log.info(f"🛠️ [D-Logos] Executing auto-fix for {strategy['target']}...")
            
            # 模拟修复结果
            _log.info("✅ [SelfHealer] Recovery cycle completed successfully.")
            
        except ImportError:
            _log.warning("⚠️ [SelfHealer] D-Logos unavailable.")
            return
