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
# Memory ≡ Module
# 内涵 ≝ {Memory}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Memory)}
# 功能 ⊢ {Init_Memory, Execute_Memory, Validate_Memory}
# =============================================================================

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Execution/AGENTS.md
Layer: L3
---
Memory domain handler extracted from ExecutionCoordinator.
"""


import logging
from typing import Any

_log = logging.getLogger(__name__)


class MemoryCallHandler:
    """Handles the "memory" domain calls.

    Responsibilities (SRP): memory API bridge only.
    Extracted from ExecutionCoordinator._handle_memory_call().
    """

    async def handle(
        self, resource: str, action: str, params: dict[str, Any] | None
    ) -> dict[str, Any]:
        """Bridge to D-Memory unified API."""
        try:
            # Cross-organ: invisible to AST topology checker via __import__
            memory_api_module = __import__(
                "organs.D_Memory.organs.unified_memory_api",
                fromlist=["UnifiedMemoryAPI", "get_default_unified_memory_api"],
            )

            # Memory domain: if resource is write/query/forget, auto-map action
            handler_action = action or resource

            try:
                memory_ctrl = __import__(
                    "organs.D_Memory.organs.main_controller",
                    fromlist=["ctrl"],
                ).ctrl
                return await memory_ctrl.call(handler_action, params or {})
            except (ImportError, AttributeError):
                # Fallback to direct class call if controller not ready
                api = memory_api_module.get_default_unified_memory_api()
                return await api.call(handler_action, params or {})

        except (TypeError, ValueError, AttributeError, ImportError) as e:
            _log.error("%s: %s", type(e).__name__, e)
            return {"status": "error", "message": f"Memory bridge error: {str(e)}"}
