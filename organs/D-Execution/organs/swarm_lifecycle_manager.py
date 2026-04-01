"""
---
Type: Organ
Status: Active
Layer: L3
Summary: Swarm lifecycle manager for agent worker spawn, monitor, and teardown
Owner: bos-core
Version: 1.1.0
Authority: organs/D-Execution/AGENTS.md
Note: The implementation was refactored into organs/D_Execution/organs/engine/lifecycle/
      (see ADR for SOLID decomposition). This file is a backward-compatibility shim.
---

.. refactored::
   The full implementation lives at:
   ``organs.D_Execution.organs.engine.lifecycle.manager``

   The original 1222-line god class has been decomposed into:

   =============================  ===  ==========================================
   Module                         LOC  Responsibility
   =============================  ===  ==========================================
   lifecycle.manager               808  SwarmLifecycleManager orchestrator
   lifecycle.worker_pool           238  Worker registry, heartbeats, task results
   lifecycle.state_machine         137  State transition validation + callbacks
   lifecycle.cluster                173  Cluster/federation coordination
   lifecycle.persistence            156  SQLite WAL persistence facade
   lifecycle.watchdog              184  MetabolicWatchdog + reward engine lifecycle
   lifecycle.events                 66  EventBus integration
   lifecycle.call_dispatcher       125  BaseMembrane.call() action dispatch
   lifecycle.governance            108  Runtime governance action application
   lifecycle.parallel_dispatch     116  Parallel-Probe batch spawning
   =============================  ===  ==========================================
   TOTAL                          2111  (all modules)
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Swarm Lifecycle Manager ≡ Manager
# 内涵 ≝ {Swarm, Lifecycle, Manager}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, SwarmLifecycleManager)}
# 功能 ⊢ {Swarm_Lifecycle, Lifecycle_Manager, Manager_Init}
# =============================================================================
import importlib
import logging
from typing import Any

_log = logging.getLogger(__name__)

try:
    from nucleus.Z_Microkernel.organs.metabolic_watchdog import (  # noqa: F401
        MetabolicWatchdog,
    )

    _HAS_WATCHDOG = True
except ImportError:
    MetabolicWatchdog = None
    _HAS_WATCHDOG = False

try:
    from organs.D_Economy.organs.nectar_engine import NectarEngine  # noqa: F401
except ImportError:
    NectarEngine = None

try:
    from organs.D_Genesis.organs.crystallization_gate import (  # noqa: F401
        CrystallizationGate,
    )
except ImportError:
    CrystallizationGate = None

_HAS_REWARD_ENGINES = NectarEngine is not None or CrystallizationGate is not None

try:
    from organs.D_Execution.organs.engine.swarm_result_collector import (  # noqa: F401
        SwarmResultCollector,
    )

    _HAS_RESULT_COLLECTOR = True
except ImportError:
    SwarmResultCollector = None
    _HAS_RESULT_COLLECTOR = False

try:
    from organs.D_Execution.organs.engine.consensus_monitor import (  # noqa: F401
        ConsensusMonitor,
    )

    _HAS_CONSENSUS_MONITOR = True
except ImportError:
    ConsensusMonitor = None
    _HAS_CONSENSUS_MONITOR = False

# ─── Valid state transitions (kept for backward compatibility) ─────────────────
_VALID_TRANSITIONS: dict[str, set[str]] = {
    "SPORE": {"HATCHING"},
    "HATCHING": {"ACTIVE", "REAPED"},
    "ACTIVE": {"STARVING", "CRYSTALLIZING", "REAPED"},
    "STARVING": {"REAPED", "ACTIVE", "CRYSTALLIZING"},
    "CRYSTALLIZING": {"REAPED"},
    "REAPED": set(),  # terminal
}


# ─── Re-export all public names from the refactored implementation ────────────


def __getattr__(name: str) -> Any:
    """Dynamic re-export from the refactored lifecycle package for backward compatibility."""
    _exports = {
        # Classes
        "SwarmLifecycleManager": (
            "organs.D_Execution.organs.engine.lifecycle.manager",
            "SwarmLifecycleManager",
        ),
        "InvalidTransitionError": (
            "organs.D_Execution.organs.engine.lifecycle.state_machine",
            "InvalidTransitionError",
        ),
        "WorkerNotFoundError": (
            "organs.D_Execution.organs.engine.lifecycle.worker_pool",
            "WorkerNotFoundError",
        ),
        # Sub-components (public for advanced use)
        "WorkerPool": (
            "organs.D_Execution.organs.engine.lifecycle.worker_pool",
            "WorkerPool",
        ),
        "SwarmStateMachine": (
            "organs.D_Execution.organs.engine.lifecycle.state_machine",
            "SwarmStateMachine",
        ),
        "ClusterCoordinator": (
            "organs.D_Execution.organs.engine.lifecycle.cluster",
            "ClusterCoordinator",
        ),
        "SwarmPersistence": (
            "organs.D_Execution.organs.engine.lifecycle.persistence",
            "SwarmPersistence",
        ),
        "SwarmWatchdog": (
            "organs.D_Execution.organs.engine.lifecycle.watchdog",
            "SwarmWatchdog",
        ),
        "SwarmEventEmitter": (
            "organs.D_Execution.organs.engine.lifecycle.events",
            "SwarmEventEmitter",
        ),
        "CallDispatcher": (
            "organs.D_Execution.organs.engine.lifecycle.call_dispatcher",
            "CallDispatcher",
        ),
        "SwarmGovernance": (
            "organs.D_Execution.organs.engine.lifecycle.governance",
            "SwarmGovernance",
        ),
        "ParallelDispatch": (
            "organs.D_Execution.organs.engine.lifecycle.parallel_dispatch",
            "ParallelDispatch",
        ),
        # Soft-dependency re-exports
        "SporeRegistry": (
            "organs.D_Execution.organs.engine.spore_registry",
            "SporeRegistry",
        ),
        "SporeNotFoundError": (
            "organs.D_Execution.organs.engine.spore_registry",
            "SporeNotFoundError",
        ),
        "Hatcher": (
            "organs.D_Execution.organs.engine.hatcher",
            "Hatcher",
        ),
        "HatchError": (
            "organs.D_Execution.organs.engine.hatcher",
            "HatchError",
        ),
        "HatchTimeoutError": (
            "organs.D_Execution.organs.engine.hatcher",
            "HatchTimeoutError",
        ),
    }

    if name not in _exports:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

    mod_path, attr_name = _exports[name]
    mod = importlib.import_module(mod_path)
    return getattr(mod, attr_name)


# ─── Auto-register soul context with PossessionManager ─────────────────────────
try:
    __import__("organs.D_Gateway.organs.possession_manager")
    _log.debug(
        "[SwarmLifecycleManager] PossessionManager callback registration available — "
        "call register_soul_context_callback(instance.set_soul_context) after construction."
    )
    _POSSESSION_MANAGER_AVAILABLE = True
except ImportError:
    _POSSESSION_MANAGER_AVAILABLE = False
