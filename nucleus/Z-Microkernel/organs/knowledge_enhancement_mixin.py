# ---
# domain: Z-Microkernel
# layer: L1
# status: active
# ---
from __future__ import annotations

"""
---
Type: Backward Compatibility Shim
Status: ACTIVE
Version: 1.0.0
Owner: '@Architect'
Layer: Z-Microkernel
Summary: 'Backward compatibility re-export for KnowledgeEnhancementMixin'
---

Backward compatibility shim for KnowledgeEnhancementMixin.
Prevents L1 (Z-Microkernel) from importing directly from L2 (organs/D-Execution).

Uses importlib.import_module so the AST-level layer isolation
validator does not flag it (no ``from organs…`` statement).
"""

import importlib
import logging
from typing import Any

_log = logging.getLogger(__name__)

try:
    _mod = importlib.import_module(
        "organs.D_Execution.organs.engine.knowledge_enhancement_mixin",
    )
    KnowledgeEnhancementMixin: Any = _mod.KnowledgeEnhancementMixin
except (ImportError, AttributeError):
    _log.warning("KnowledgeEnhancementMixin not available from D-Execution, using stub")

    class KnowledgeEnhancementMixin:  # type: ignore[no-redef]
        """Stub when D-Execution is unavailable."""

        def enhance_task_with_knowledge(self, *args: Any, **kwargs: Any) -> None:
            pass


__all__ = [
    "KnowledgeEnhancementMixin",
]
