# ---
# domain: D-Gateway
# layer: interfaces/tools
# status: active
# ---
from __future__ import annotations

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
