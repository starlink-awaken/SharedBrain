# ---
# domain: D-KnowledgeIntegration
# layer: organ
# status: active
# ---
"""
HarvestContextInjector — 将收割知识注入 Agent 任务 Prompt

实现 IEnhancedContextInjector 接口，从 FactGraph 检索相关知识
并构建高保真上下文，供 D-Execution 的任务编排使用。
"""

from __future__ import annotations

import json
import logging
import time
from typing import Any

from organs.D_KnowledgeIntegration.core.interfaces import (
    IEnhancedContextInjector,
    IKnowledgeQueryService,
    get_freshness_manager,
    get_knowledge_query_service,
)

_log = logging.getLogger(__name__)

# Maximum triples to inject to avoid prompt bloat
_MAX_INJECT_TRIPLES = 20
# Maximum prompt section length (chars)
_MAX_KNOWLEDGE_SECTION = 2000


class HarvestContextInjector(IEnhancedContextInjector):
    """
    将 D-Harvest 收割的知识注入任务 Prompt。

    工作流:
    1. 根据 persona + task_msg 推导知识查询
    2. 从 FactGraph 检索相关三元组
    3. 按时效性过滤
    4. 格式化为 Prompt 片段并注入
    """

    def __init__(self, factgraph: Any) -> None:
        self._factgraph = factgraph
        self._query_service: IKnowledgeQueryService = get_knowledge_query_service(factgraph)
        self._freshness = get_freshness_manager(factgraph)
        self._inject_count = 0

    async def inject_harvest_context(
        self,
        persona: str,
        task_msg: dict,
        workspace_path: str,
        knowledge_query: str | None = None,
    ) -> str:
        """生成包含 Harvest 知识的高保真提示。"""
        t0 = time.monotonic()

        # 1. Build knowledge query from task context
        query = knowledge_query or self._derive_query(persona, task_msg)
        if not query:
            return self._build_prompt(persona, task_msg, workspace_path, [])

        # 2. Retrieve relevant knowledge
        triples = await self._retrieve_knowledge(query)

        # 3. Filter by freshness
        fresh_triples = self._filter_fresh(triples)

        # 4. Build enhanced prompt
        prompt = self._build_prompt(persona, task_msg, workspace_path, fresh_triples)

        elapsed_ms = (time.monotonic() - t0) * 1000
        self._inject_count += 1
        _log.info(
            "ContextInjector: injected %d triples in %.1fms (total injections: %d)",
            len(fresh_triples),
            elapsed_ms,
            self._inject_count,
        )
        return prompt

    def _derive_query(self, persona: str, task_msg: dict) -> str:
        """从 persona 和任务消息推导知识查询关键词。"""
        parts: list[str] = []
        if persona:
            parts.append(persona)
        content = task_msg.get("content", "")
        if isinstance(content, str) and content:
            # Extract first 100 chars as search context
            parts.append(content[:100])
        task_type = task_msg.get("type", "")
        if task_type:
            parts.append(task_type)
        return " ".join(parts).strip()

    async def _retrieve_knowledge(self, query: str) -> list[tuple]:
        """从 FactGraph 检索相关三元组。"""
        try:
            results = await self._query_service.query_knowledge(
                query=query,
                query_type="semantic",
                limit=_MAX_INJECT_TRIPLES,
                time_window_hours=168,  # Last 7 days
            )
            return results
        except (ImportError, AttributeError, TypeError, ValueError, OSError, RuntimeError) as exc:
            _log.warning("Knowledge retrieval failed (degrading gracefully): %s", exc)
            return []

    def _filter_fresh(self, triples: list) -> list:
        """过滤掉过时的知识三元组。"""
        fresh = []
        for t in triples:
            subject = t.subject if hasattr(t, "subject") else (t[0] if t else "")
            try:
                if self._freshness.is_fresh(str(subject)):
                    fresh.append(t)
            except (AttributeError, TypeError, ValueError, KeyError):
                # On freshness check failure, include the triple
                fresh.append(t)
        return fresh[:_MAX_INJECT_TRIPLES]

    def _build_prompt(
        self,
        persona: str,
        task_msg: dict,
        workspace_path: str,
        triples: list,
    ) -> str:
        """构建包含知识上下文的完整 Prompt。"""
        sections: list[str] = []

        # Role section
        if persona:
            sections.append(f"## Role\nYou are: {persona}")

        # Task section
        content = task_msg.get("content", "")
        if content:
            sections.append(f"## Task\n{content}")

        # Workspace context
        if workspace_path:
            sections.append(f"## Workspace\nPath: {workspace_path}")

        # Knowledge context (from Harvest)
        if triples:
            knowledge_lines = ["## Relevant Knowledge (from D-Harvest)"]
            for t in triples:
                if hasattr(t, "subject"):
                    line = f"- {t.subject} → {t.predicate} → {t.obj}"
                elif isinstance(t, (tuple, list)) and len(t) >= 3:
                    line = f"- {t[0]} → {t[1]} → {t[2]}"
                else:
                    line = f"- {t}"
                knowledge_lines.append(line)
                if len("\n".join(knowledge_lines)) > _MAX_KNOWLEDGE_SECTION:
                    break
            sections.append("\n".join(knowledge_lines))

        # Task metadata
        meta = {k: v for k, v in task_msg.items() if k != "content" and v}
        if meta:
            sections.append(
                f"## Context\n```json\n{json.dumps(meta, ensure_ascii=False, indent=2)}\n```"
            )

        return "\n\n".join(sections)

    def get_stats(self) -> dict:
        """返回注入统计。"""
        return {
            "total_injections": self._inject_count,
        }


def get_context_injector(factgraph: Any | None = None) -> HarvestContextInjector:
    """工厂函数：获取 HarvestContextInjector 实例。"""
    if factgraph is None:
        try:
            import importlib

            _fg_mod = importlib.import_module("organs.D_Memory.organs.fact_graph")
            factgraph = _fg_mod.FactGraph()
        except (ImportError, AttributeError):
            return HarvestContextInjector(None)
    return HarvestContextInjector(factgraph)
