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
# Tool ≡ Tool
# 内涵 ≝ {Tool}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Tool)}
# 功能 ⊢ {Init_Tool, Execute_Tool, Validate_Tool}
# =============================================================================

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Execution/AGENTS.md
Layer: L3
---
Tool domain handler extracted from ExecutionCoordinator.
"""


from typing import Any


class ToolCallHandler:
    """Handles the "tool" domain calls.

    Responsibilities (SRP): tool dispatch delegation only.
    Extracted from ExecutionCoordinator._handle_tool_call().
    """

    def __init__(self, tool_dispatcher: object) -> None:
        self._dispatcher = tool_dispatcher

    async def handle(
        self, tool_id: str, action: str, params: dict[str, Any] | None
    ) -> dict[str, Any]:
        """Delegate tool calls to the configured dispatcher."""
        if not action:
            return {"status": "error", "message": "Tool action is required"}
        return self._dispatcher.call(tool_id, action, params)
