from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Harness/AGENTS.md
Layer: L3
---
D_Harness 竞技场测试模块。

模块列表:
    arena_harness.py -- Arena, Scenario, ScenarioResult, BenchmarkResult

清理决策 (2026-05-28): 原为空 __init__.py。现导出竞技场测试框架公共类。
"""

from .arena_harness import Arena, BenchmarkResult, Scenario, ScenarioResult, make_standard_scenarios

__all__ = [
    "Arena",
    "Scenario",
    "ScenarioResult",
    "BenchmarkResult",
    "make_standard_scenarios",
]
