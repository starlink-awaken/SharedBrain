from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L3
Summary: 'LeadAgent: The cognitive entry point for vision decomposition and orchestration.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Lead Agent ≡ Agent
# 内涵 ≝ {Lead, Agent}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, LeadAgent)}
# 功能 ⊢ {Lead_Agent, Init_Lead, Validate_Agent}
# =============================================================================



import importlib
import json
import logging
from typing import Any

from nucleus.Z_Microkernel.gateways.cognitive_gateway import Gateway
from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

_log = logging.getLogger(__name__)


def _get_swarm_memory_bridge_cls() -> type[Any]:
    try:
        memory_module = importlib.import_module("organs.D_Memory.organs.swarm_bridge")
    except (ImportError, ModuleNotFoundError, AttributeError) as exc:
        raise ImportError("swarm_bridge unavailable") from exc
    bridge_cls = getattr(memory_module, "SwarmMemoryBridge", None)
    if bridge_cls is None:
        raise AttributeError("swarm_bridge module missing SwarmMemoryBridge")
    return bridge_cls

class LeadAgent(BaseMembrane):
    """
    [TRK-030] 首席智能体 (LeadAgent)
    负责将高层愿景 (Vision) 分解为可执行的子任务树。
    """

    def __init__(self) -> None:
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
        [TRK-041] 引入蜂巢联想记忆：在分解前请求邻居的智慧。
        """
        _log.info("🌿 [LeadAgent] Decomposing vision...")

        # 1. 尝试获取分布式联想智慧
        swarm_wisdom = ""
        try:
            # 实际生产中应先将 vision 转换为 embedding，此处模拟调用
            # 假设我们已经有了从 vision 提取关键特征并转为向量的能力
            bridge = _get_swarm_memory_bridge_cls()()
            # 模拟一个默认 embedding (384维)
            mock_embedding = [0.0] * 384
            associations = await bridge.broadcast_semantic_query(mock_embedding)

            if associations:
                _log.info("🧠 [LeadAgent] Injecting %d swarm associations into context.", len(associations))
                wisdom_lines = [f"- From {a['node_id']}: {a['fact']} (Relevance: {a['relevance_score']:.2f})"
                               for a in associations]
                swarm_wisdom = "\n### SWARM WISDOM (Lessons from Neighbors):\n" + "\n".join(wisdom_lines)
        except (OSError, ConnectionError, TimeoutError, ValueError) as e:
            _log.debug("⚠️ [LeadAgent] Swarm association failed or timed out: %s", e)

        prompt = (
            "You are the Lead Agent of SharedBrain B-OS. Your goal is to decompose a complex vision into atomic sub-tasks.\n"
            f"{swarm_wisdom}\n"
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
