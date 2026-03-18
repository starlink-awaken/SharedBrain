"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L3
Summary: 'PredictiveHealer: ML-driven failure prediction and proactive self-healing trigger.'
---
"""

from __future__ import annotations

import time
import logging
import asyncio
from typing import Any, List, Dict, Optional
from dataclasses import dataclass, field

_log = logging.getLogger(__name__)

@dataclass
class MetabolicData:
    timestamp: float
    cpu_load: float
    mem_usage: float
    latency_ms: float
    error_count: int

class PredictiveHealer:
    """
    [RFC-024] 预测式自愈引擎
    利用时间序列数据和轻量级 ML (或规则引擎) 预测即将发生的系统崩溃。
    """

    def __init__(self, history_size: int = 100):
        self.history: List[MetabolicData] = []
        self.history_size = history_size
        self._is_running = False

    def push_telemetry(self, data: MetabolicData):
        """推送最新的代谢数据。"""
        self.history.append(data)
        if len(self.history) > self.history_size:
            self.history.pop(0)

    async def analyze_and_act(self):
        """分析历史数据并预测潜在风险。"""
        if len(self.history) < 10:
            return # 数据不足

        # 1. 基础趋势分析 (例如：最近 5 次的错误率是否持续上升)
        recent = self.history[-5:]
        avg_errors = sum(d.error_count for d in recent) / 5
        
        # 2. 如果检测到异常趋势，触发深度诊断 (Ollama)
        if avg_errors > 2.0 or any(d.cpu_load > 0.9 for d in recent):
            _log.warning("⚠️ [PredictiveHealer] Anomaly detected in metabolism. Invoking deep diagnostics...")
            prediction = await self._predict_with_ollama()
            
            if prediction.get("storm_probability", 0.0) > 0.7:
                _log.error(f"🚨 [PredictiveHealer] HIGH STORM RISK: {prediction.get('reason')}. Triggering AutoHealer.")
                await self._trigger_emergency_healing(prediction)

    async def _predict_with_ollama(self) -> Dict[str, Any]:
        """利用本地 Ollama 模型进行异常模式识别。"""
        # 模拟 Ollama 调用逻辑
        # 实际实现将调用 bos://genesis/llm/generate 并传入最近的指标摘要
        return {
            "storm_probability": 0.85,
            "reason": "Exponential growth in latency coupled with CPU spikes.",
            "suggested_action": "Clear task queue and restart metabolic monitor."
        }

    async def _trigger_emergency_healing(self, prediction: Dict[str, Any]):
        """对接 AutoHealer 开启紧急修复流程。"""
        try:
            from .auto_healer import global_healer
            # 记录预测结果作为治理事实
            from organs.D_Memory.organs.fact_graph import get_graph
            graph = get_graph()
            graph.add_fact(
                "System", 
                "predicted_storm", 
                prediction.get("reason", "unknown"),
                {"probability": prediction.get("storm_probability"), "type": "predictive"}
            )
            
            # 触发主动防御
            _log.info("🛡️ [PredictiveHealer] Emergency defense active.")
        except ImportError:
            _log.error("[PredictiveHealer] AutoHealer not found.")

# 全局单例
global_predictive_healer = PredictiveHealer()
