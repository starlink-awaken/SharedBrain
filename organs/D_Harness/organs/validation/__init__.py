from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Harness/AGENTS.md
Layer: L3
---
D_Harness 验证模块 -- 模型校验、结晶引擎、输出重塑。

模块列表:
    crystallization_engine.py -- CrystallizationEngine
    model_validator.py        -- ModelValidator, ValidationResult, ValidationStatus
    output_reshaper.py        -- _LegacyReshaper, get_legacy_reshaper (内部使用)

清理决策 (2026-05-28): 原为空 __init__.py。现导出主要公共类。
output_reshaper 中的类以 _ 前缀命名,视为内部实现,不纳入公共导出。
"""

from .crystallization_engine import CrystallizationEngine
from .model_validator import ModelValidator, ValidationResult, ValidationStatus

__all__ = [
    "CrystallizationEngine",
    "ModelValidator",
    "ValidationResult",
    "ValidationStatus",
]
