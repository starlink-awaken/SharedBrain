from __future__ import annotations

import logging

from .alert_manager import AlertManager
from .metrics_collector import MetricsCollector
from .report_generator import ReportGenerator

__all__ = ["AlertManager", "MetricsCollector", "ReportGenerator"]

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for __init__.py'
Tags:
- auto-metadata
Authority: organs/D-Immunity/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ D-Immunity ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================

"""
B-OS 监控指标系统

提供系统级、应用级、业务级和架构级指标采集、告警和报告功能。
"""

_log = logging.getLogger(__name__)

__all__ = [
]
