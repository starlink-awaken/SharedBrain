from __future__ import annotations

import asyncio
import logging
import time
from typing import Any

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for skill_extractor.py'
Tags:
- auto-metadata
Authority: organs/D-Execution/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Skill Extractor ≡ Module
# 内涵 ≝ {Skill, Extractor}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, SkillExtractor)}
# 功能 ⊢ {Skill_Extractor, Init_Skill, Validate_Extractor}
# =============================================================================


# skill_extractor.py
_log = logging.getLogger(__name__)


class SkillExtractor(BaseMembrane):
    """
    技能提取器 (SkillExtractor)：
    负责从成功的任务执行历史中提取潜在的技能原型，并将其回馈给 D-Genesis。
    """

    def __init__(self):
        super().__init__(metadata_path="D-Execution/organs/skill_extractor.py")

    def _handle_extract_from_task(self, params: dict[str, Any]) -> dict[str, Any]:
        """
        从特定任务记录中提取技能并回馈给 Genesis。
        """
        task_id = params.get("task_id")
        task_content = params.get("content")
        task_type = params.get("type", "generic")

        if not task_id or not task_content:
            return {"status": "error", "message": "Missing task_id or content"}

        _log.info("🧠 [SkillExtractor] 检测到高价值任务: {task_id}。启动技能回馈回路...")

        # 通过 bos:// 协议将技能数据发送给 D-Genesis
        try:
            # 使用基于包的导入
            from organs.D_Execution.organs.execution_coordinator import Coordinator

            genesis_uri = "bos://genesis/archetype/distill"
            genesis_params = {
                "component_name": f"skill_{task_type}_{int(time.time())}",
                "sample_codes": [task_content],
                "metadata": {"source_task": task_id, "extracted_at": time.time()},
            }

            # 执行跨域调用 (Coordinator.call is async – run it synchronously)
            receipt = asyncio.run(Coordinator.call(genesis_uri, genesis_params))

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
