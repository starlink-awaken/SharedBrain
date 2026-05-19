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
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================

"""
---
Type: Infrastructure
Layer: L2 (Shared Core)
Status: ACTIVE
Version: 1.0.0
Summary: Event Bus Adapters — M-D M1
---
[ADAPTER] Event Bus Adapters — 统一接口实现

将三套不兼容的 Event Bus 适配至 IEventBus 接口。
"""


from .harvest_bus_adapter import HarvestBusAdapter, get_harvest_bus_adapter
from .microkernel_bus_adapter import (
    MicrokernelBusAdapter,
    get_microkernel_bus_adapter,
)

__all__ = [
    "MicrokernelBusAdapter",
    "get_microkernel_bus_adapter",
    "HarvestBusAdapter",
    "get_harvest_bus_adapter",
]
