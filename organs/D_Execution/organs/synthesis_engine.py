"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L3
Summary: 'SynthesisEngine: Merges and validates multi-agent execution results.'
---
"""

from __future__ import annotations

import logging
from typing import Any

from nucleus.Z_Microkernel.gateways.cognitive_gateway import Gateway
from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

_log = logging.getLogger(__name__)

class SynthesisEngine(BaseMembrane):
    """
    [TRK-030] 结果合成引擎 (SynthesisEngine)
    将多个 Sub-Agent 的执行结果汇总并生成最终响应。
    """

    def __init__(self) -> None:
        super().__init__(metadata_path="organs/D-Execution/organs/synthesis_engine.py")

    async def synthesize(self, original_vision: str, results: list[dict[str, Any]]) -> str:
        """
        利用 LLM 对多个任务结果进行语义合成。
        """
        _log.info("📊 [SynthesisEngine] Synthesizing final response for vision...")

        prompt = (
            "You are the Synthesis Engine of SharedBrain B-OS.\n"
            f"Original Vision: {original_vision}\n"
            f"Sub-Task Results: {results}\n"
            "Generate a concise, coherent summary of what was achieved and the final status."
        )

        response = Gateway.call(prompt, iq_req=8.0, spec="synthesizer")
        if response.get("status") == "success":
            return response["content"].strip()

        return f"Synthesis failed: {response.get('message', 'Unknown error')}"

    def is_complete(self, results: list[dict[str, Any]]) -> bool:
        """
        检查是否所有子任务都已完成（非 pending 状态）。
        """
        return all(r.get("status") not in ["pending", "running"] for r in results)
