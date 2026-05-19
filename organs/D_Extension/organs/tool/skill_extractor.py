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
# ---
# domain: D-Extension
# layer: organ
# status: active
# version: 1.0.0
# owner: "@Sisyphus"
# summary: "Skill extractor — extracts skill prototypes from successful task executions"
# authority: organs/D-Extension/AGENTS.md
# ---

import asyncio
import logging
import time
from typing import TYPE_CHECKING, Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

if TYPE_CHECKING:
    from nucleus.Z_Microkernel.organs.uri_router import Receipt

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Skill Extractor ≡ Module
# 内涵 ≝ {Skill, Extractor}
# 外延 ≝ {e | e ∈ D-Extension ∧ implements(e, SkillExtractor)}
# 功能 ⊢ {Skill_Extractor, Init_Skill, Validate_Extractor}
# =============================================================================


_log = logging.getLogger(__name__)


class SkillExtractor(BaseMembrane):
    """Skill extractor: Extracts skill prototypes from successful task executions.

    Responsible for analyzing successful task patterns and feeding them back
    to D-Genesis for archetype distillation and skill evolution.
    """

    def __init__(self) -> None:
        super().__init__(metadata_path="D-Extension/organs/tool/skill_extractor.py")

    def _handle_extract_from_task(
        self,
        params: dict[str, Any],
    ) -> dict[str, Any]:
        """Extract skill from a specific task record and feed back to Genesis.

        Args:
            params: Dictionary containing:
                - task_id: Unique identifier of the task
                - content: Task content/code to extract skill from
                - type: Task type/category (default: "generic")

        Returns:
            Dictionary with status, message, and genesis receipt if successful.
        """
        task_id: str | None = params.get("task_id")
        task_content: str | None = params.get("content")
        task_type: str = params.get("type", "generic")

        if not task_id or not task_content:
            return {"status": "error", "message": "Missing task_id or content"}

        _log.info(f"🧠 [SkillExtractor] High-value task detected: {task_id}. Starting skill feedback loop...")

        # Send skill data to D-Genesis via bos:// protocol
        try:
            from organs.D_Execution.organs.execution_coordinator import Coordinator

            genesis_uri: str = "bos://genesis/archetype/distill"
            genesis_params: dict[str, Any] = {
                "component_name": f"skill_{task_type}_{int(time.time())}",
                "sample_codes": [task_content],
                "metadata": {"source_task": task_id, "extracted_at": time.time()},
            }

            # Execute cross-domain call (Coordinator.call is async – run synchronously)
            receipt: Receipt = asyncio.run(Coordinator.call(genesis_uri, genesis_params))

            return {
                "status": "success",
                "message": "Skill feedback loop triggered",
                "genesis_receipt": receipt,
            }
        except (TypeError, ValueError, AttributeError) as e:
            _log.error("%s: %s", type(e).__name__, e)
            return {"status": "error", "message": f"Feedback loop failure: {str(e)}"}


# 全局单例
Extractor = SkillExtractor()
