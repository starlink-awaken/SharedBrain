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
# Factgraph ≡ Module
# 内涵 ≝ {Factgraph}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Factgraph)}
# 功能 ⊢ {Init_Factgraph, Execute_Factgraph, Validate_Factgraph}
# =============================================================================

# ---
# domain: D-Gateway
# layer: interfaces/tools
# status: active
# ---

import logging
import time

from .models import Task

_log = logging.getLogger(__name__)


def _record_to_factgraph(event_type: str, task: Task, extra: dict | None = None) -> None:
    """Write a task event to FactGraph for digital twin continuity."""
    try:
        FactGraphWriter = __import__(
            "organs.D_Memory.organs.fact_graph_writer",
            fromlist=["FactGraphWriter"],
        ).FactGraphWriter
        writer = FactGraphWriter()
        fact = {
            "type": "task_event",
            "event": event_type,
            "task_id": task.id,
            "title": task.title,
            "status": task.status.value,
            "priority": task.priority.value,
            "source": task.source,
            "timestamp": time.time(),
            **(extra or {}),
        }
        writer.write_fact(fact)
    except (ImportError, AttributeError):
        _log.debug("[TasksTool] FactGraphWriter unavailable — task event not recorded")
