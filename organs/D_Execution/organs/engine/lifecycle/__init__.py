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

"""
---
Type: Engine Subpackage
Status: ACTIVE
Layer: L3
Summary: SOLID-extracted lifecycle components for SwarmLifecycleManager.
  This package contains single-responsibility modules extracted from the
  original 1222-line swarm_lifecycle_manager.py god class.
Version: 1.1.0
Authority: organs/D-Execution/AGENTS.md
---

Components
----------
- manager            : SwarmLifecycleManager (~808 lines, refactored orchestrator)
- worker_pool       : WorkerPool (238 lines) — registry, heartbeats, task results
- state_machine     : SwarmStateMachine (137 lines) — transition validation + callbacks
- cluster          : ClusterCoordinator (173 lines) — cluster/federation coordination
- persistence      : SwarmPersistence (156 lines) — SQLite WAL persistence facade
- watchdog         : SwarmWatchdog (184 lines) — MetabolicWatchdog + reward engines
- events           : SwarmEventEmitter (66 lines) — EventBus integration
- call_dispatcher  : CallDispatcher (125 lines) — BaseMembrane.call() routing
- governance       : SwarmGovernance (108 lines) — runtime governance actions
- parallel_dispatch: ParallelDispatch (116 lines) — Parallel-Probe batch spawning
"""


from organs.D_Execution.organs.engine.lifecycle.call_dispatcher import CallDispatcher
from organs.D_Execution.organs.engine.lifecycle.cluster import ClusterCoordinator
from organs.D_Execution.organs.engine.lifecycle.events import SwarmEventEmitter
from organs.D_Execution.organs.engine.lifecycle.governance import SwarmGovernance
from organs.D_Execution.organs.engine.lifecycle.manager import (
    InvalidTransitionError,
    SwarmLifecycleManager,
    WorkerNotFoundError,
)
from organs.D_Execution.organs.engine.lifecycle.parallel_dispatch import ParallelDispatch
from organs.D_Execution.organs.engine.lifecycle.persistence import SwarmPersistence
from organs.D_Execution.organs.engine.lifecycle.state_machine import (
    SwarmStateMachine,
    ValidTransitions,
)
from organs.D_Execution.organs.engine.lifecycle.watchdog import SwarmWatchdog
from organs.D_Execution.organs.engine.lifecycle.worker_pool import WorkerPool

__all__ = [
    # Core
    "SwarmLifecycleManager",
    "InvalidTransitionError",
    "WorkerNotFoundError",
    # Sub-components
    "WorkerPool",
    "SwarmStateMachine",
    "ValidTransitions",
    "ClusterCoordinator",
    "SwarmPersistence",
    "SwarmWatchdog",
    "SwarmEventEmitter",
    "CallDispatcher",
    "SwarmGovernance",
    "ParallelDispatch",
]
