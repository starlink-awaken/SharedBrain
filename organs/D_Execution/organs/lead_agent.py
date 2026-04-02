"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L3
Summary: 'LeadAgent: The cognitive entry point for vision decomposition and orchestration.'
---
"""

from __future__ import annotations

import json
import logging
from typing import Any

from nucleus.Z_Microkernel.gateways.cognitive_gateway import Gateway
from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

_log = logging.getLogger(__name__)

class LeadAgent(BaseMembrane):
    """
    [TRK-030] 首席智能体 (LeadAgent)
    负责将高层愿景 (Vision) 分解为可执行的子任务树。
    """

    def __init__(self):
        super().__init__(metadata_path="organs/D-Execution/organs/lead_agent.py")

    async def classify_intent(self, vision: str) -> str:
        """
        识别愿景的核心意图。
        """
        _log.info("🧠 [LeadAgent] Classifying intent for: %s", vision[:50])

        prompt = (
            "You are the Lead Agent of SharedBrain B-OS.\n"
            f"Classify the following vision into one of these intents: MEMORY_WRITE, MEMORY_QUERY, SYSTEM_UPDATE, FILE_OPS, EXPLORATION.\n"
            f"Vision: {vision}\n"
            "Return ONLY the intent ID."
        )

        response = Gateway.call(prompt, iq_req=8.0, spec="classifier")
        if response.get("status") == "success":
            return response["content"].strip()

        return "UNKNOWN"

    async def decompose_vision(self, vision: str) -> list[dict[str, Any]]:
        """
        将复杂愿景分解为结构化的子任务。
        """
        _log.info("🌿 [LeadAgent] Decomposing vision...")

        prompt = (
            "Decompose the following B-OS vision into a sequence of atomic sub-tasks.\n"
            "Return a JSON list of tasks. Each task must have: 'id', 'action', 'params', and optional 'depends_on'.\n"
            f"Vision: {vision}\n"
            "Output valid JSON only."
        )

        response = Gateway.call(prompt, iq_req=9.0, spec="architect")
        if response.get("status") == "success":
            return self._extract_json_array(response["content"])

        return []

    def _extract_json_array(self, text: str) -> list[dict[str, Any]]:
        """
        从文本中鲁棒地提取 JSON 数组。
        """
        import re
        try:
            # 1. 尝试匹配 Markdown 代码块
            match = re.search(r"```(?:json)?\s*(\[.*\])\s*```", text, re.DOTALL)
            if match:
                return json.loads(match.group(1))
            
            # 2. 尝试匹配第一个 [ 到最后一个 ]
            match = re.search(r"(\[.*\])", text, re.DOTALL)
            if match:
                return json.loads(match.group(1))
            
            # 3. 最后尝试直接解析
            return json.loads(text)
        except (json.JSONDecodeError, TypeError, IndexError) as e:
            _log.error("❌ [LeadAgent] Failed to extract JSON array: %s. Text: %s", e, text[:100])
            return []
