"""
---
domain: D-Execution
layer: organ
status: active
Version: 1.0.0
Summary: "Semantic Reranker for context optimization and token reduction."
---
"""
from __future__ import annotations

import logging
import asyncio
from typing import Any, Dict, List

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
from nucleus.Z_Microkernel.infrastructure.oracle.inference_oracle import InferenceOracle

_log = logging.getLogger(__name__)

class SemanticReranker(BaseMembrane):
    """
    [RFC-029] Semantic Reranker: 语义重排序引擎。
    通过动态策略（本地 vs 云端）压缩 LLM 上下文窗口。
    """

    def __init__(self):
        super().__init__(metadata_path="organs/D-Execution/organs/engine/reranker.py")
        self._oracle = InferenceOracle.get_instance()

    async def rerank(
        self, query: str, candidates: List[Dict[str, Any]], eu_budget: float = 1.0
    ) -> List[Dict[str, Any]]:
        """
        根据预算选择重排序策略。
        """
        if not candidates:
            return []

        # 策略阈值：超过 10 EU 则视为高价值任务，启用 LLM Reranker
        if eu_budget > 10.0:
            _log.info(f"🧠 [Reranker] High-value task (budget={eu_budget}). Using LLM-based reranking.")
            return await self._rerank_with_llm(query, candidates)
        else:
            _log.debug(f"⚡ [Reranker] Standard task (budget={eu_budget}). Using local vector-based reranking.")
            return self._rerank_with_vector(query, candidates)

    def _rerank_with_vector(self, query: str, candidates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        使用本地向量相似度进行重排序。
        (目前实现：基于 FactGraph 中自带的 importance 和检索相关度进行排序)
        """
        # 实际开发中，这里应调用 NumpyVectorStore。
        # 简化版：按照 Importance 降序排列，并对 Top 5 进行物理保留
        sorted_facts = sorted(candidates, key=lambda x: x.get("importance", 1.0), reverse=True)
        return sorted_facts[:10]  # 只保留前 10 条事实

    async def _rerank_with_llm(self, query: str, candidates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        调用大模型对上下文进行精细重排序。
        """
        # 构造 Ranking Prompt
        prompt = f"Given the query: '{query}', rate the relevance of each of the following facts from 0 to 10.\n"
        for i, f in enumerate(candidates):
            prompt += f"[{i}] {f['sub']} {f['pred']} {f['obj']}\n"
        
        prompt += "\nOutput ONLY a comma-separated list of indices sorted by relevance (e.g., 2,0,1)."

        res = await self._oracle.infer(prompt, provider_id=None)
        if res["status"] == "success":
            try:
                # 解析返回的索引列表
                indices = [int(i.strip()) for i in res["content"].split(",") if i.strip().isdigit()]
                reranked = []
                for idx in indices:
                    if 0 <= idx < len(candidates):
                        reranked.append(candidates[idx])
                return reranked[:15] # LLM 模式可以稍微宽容一点
            except (ValueError, AttributeError):
                _log.warning("⚠️ [Reranker] LLM ranking parse failed. Falling back to default order.")
        
        return candidates[:10]
