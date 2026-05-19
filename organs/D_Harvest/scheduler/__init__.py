from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================

# ---
# domain: D-Harvest
# layer: organ
# status: active
# ---

"""
Scheduler integration for D-Harvest

提供任务级调度功能，与现有D_Governance和D_Memory的HarvestScheduler配合使用。
虽然类名同为HarvestScheduler，但通过模块路径区分职责：
- D_Harvest.scheduler.HarvestScheduler: 管理外部数据源的harvest任务调度
- D_Governance.harvest_scheduler.HarvestScheduler: 管理ADR/retrospective的知识收割
- D_Memory.harvest_scheduler.MemoryHarvestScheduler: 管理记忆巩固调度
"""
from .bridge import HarvestSchedulerBridge
from .integration import HarvestScheduler, ScheduledHarvest

__all__ = [
    "HarvestScheduler",
    "ScheduledHarvest",
    "HarvestSchedulerBridge",
]
