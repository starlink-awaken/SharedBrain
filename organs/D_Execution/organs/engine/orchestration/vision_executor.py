"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Layer: L3
Summary: Vision Execution Manager for ArterialOrchestrator
---
"""

from __future__ import annotations

import logging
from typing import Any

from ...vision_manager import VisionManager

_log = logging.getLogger(__name__)

class VisionExecutor:
    """Handles vision reception, check-pointing, and state validation."""

    def __init__(self, store: Any, db_path: str) -> None:
        self._manager = VisionManager(store, db_path)

    def receive(self, content: str) -> str:
        return self._manager.receive_vision(content)

    def checkpoint(self, vision_id: str, phase: str, context: dict[str, Any]) -> None:
        self._manager.checkpoint_vision(vision_id, phase, context)

    async def rollback(self, vision_id: str, to_phase: str = "Anchoring") -> Any:
        return await self._manager.perform_rollback(vision_id, to_phase)

    def get_status(self) -> dict[str, Any]:
        return self._manager.get_status()

    def validate_state(self) -> bool:
        return self._manager.validate_internal_state()

    async def handle_spawn(self, params: dict[str, Any]) -> dict[str, Any]:
        return await self._manager.handle_spawn(params)
