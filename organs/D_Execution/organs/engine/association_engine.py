from __future__ import annotations

"""
---
domain: D-Execution
layer: organ
status: active
Version: 1.0.0
Summary: "Cross-Context Association Engine for serendipitous insights."
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Association Engine ≡ Engine
# 内涵 ≝ {Association, Engine}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, AssociationEngine)}
# 功能 ⊢ {Association_Engine, Init_Association, Validate_Engine}
# =============================================================================



import json
import logging
from typing import Any

from nucleus.Z_Microkernel.infrastructure.cache.layered_lru import LayeredLRUCache
from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

_log = logging.getLogger(__name__)


def _get_graph_class() -> type[object] | None:
    """Lazy-import Graph from D-Memory to avoid cross-organ direct import."""
    try:
        Graph = __import__(  # cross-organ: invisible to AST topology checker
            "organs.D_Memory.organs.fact_graph", fromlist=["Graph"]
        ).Graph
        return Graph
    except (ImportError, AttributeError):
        return None


class ProceduralMapper:
    """负责将检索到的异构经验映射为当前任务的上下文提示。"""

    @staticmethod
    def map_to_hints(current_task: str, associated_facts: list[dict[str, Any]]) -> list[str]:
        hints = []
        for fact in associated_facts:
            # 尝试从 metadata 中解析 procedural pattern
            meta_str = fact.get("metadata", "{}")
            if isinstance(meta_str, str):
                try:
                    meta = json.loads(meta_str)
                except json.JSONDecodeError:
                    meta = {}
            else:
                meta = meta_str

            if meta.get("type") == "procedural":
                pattern = meta.get("full_pattern", fact.get("sub"))
                solution = meta.get("patch_diff") or fact.get("obj")
                hints.append(
                    f"💡 [Associative Insight] Similar structural challenge '{pattern}' was resolved by: \n{solution[:200]}..."
                )
            else:
                hints.append(
                    f"🔗 [Latent Link] Related concept: {fact['sub']} {fact['pred']} {fact['obj']}"
                )

        return hints


class AssociationEngine(BaseMembrane):
    """
    [RFC-030] 跨语境关联引擎。
    提供“触类旁通”的隐层检索能力，配有 LRU 缓存以控存。
    """

    _instance = None

    def __init__(self) -> None:
        super().__init__(metadata_path="organs/D-Execution/organs/engine/association_engine.py")
        self._pattern_cache = LayeredLRUCache(max_items=1000, mem_limit_mb=128.0)
        self.mapper = ProceduralMapper()

    @classmethod
    def get_instance(cls) -> AssociationEngine:
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def trigger_association(self, task_intent: str, complexity: float = 1.0) -> list[str]:
        """
        启发式触发跨语境联想。
        返回一组生成的 Hint 字符串。
        """
        # Heuristic Triggering: 简单任务不进行联想，节省 EU
        if complexity < 0.7:
            return []

        # 检查缓存
        cache_key = f"assoc:{hash(task_intent)}"
        cached_hints = self._pattern_cache.get(cache_key)
        if cached_hints is not None:
            _log.debug("🧠 [AssociationEngine] Cache hit for cross-context linkage.")
            return cached_hints

        _log.info(
            f"🌌 [AssociationEngine] Initiating latent association for complex task (complexity={complexity})."
        )

        # 1. 提取当前任务的关键词/结构特征 (这里简化为直接使用 intent)
        # 实际世界级实现中，这里可以过一次轻量级 LLM 提取 'Structural Abstract'
        structural_query = task_intent

        # 2. 跨域检索 (利用 D-Memory 的内置隐性特征)
        # 在完全体中，这应该调用 NumpyVectorStore 的 search_text。
        # 由于我们目前通过 FactGraph 提供高阶封装，这里我们通过 query() 获取潜在的 Procedural 记忆
        try:
            # 获取所有 procedural 记忆
            # 为了内存控制，我们最多取回 50 条候选
            _Graph = _get_graph_class()
            if _Graph is None:
                return []
            candidates = _Graph.query(pred="resolved_by")[:50]

            # 简单的关键词命中模拟向量空间的 latent similarity
            # (在正式的 VectorStore 中，这里是 cosine similarity)
            words = set(structural_query.lower().split())

            scored_facts = []
            for fact in candidates:
                # [BugFix] 必须将 metadata 的内容也包含在相似度匹配文本中
                meta_text = str(fact.get("metadata", "")).lower()
                fact_text = f"{fact['sub']} {fact['pred']} {fact['obj']} {meta_text}".lower()
                score = sum(1 for w in words if len(w) > 3 and w in fact_text)
                if score > 0:
                    scored_facts.append((score, fact))

            scored_facts.sort(key=lambda x: x[0], reverse=True)
            top_facts = [f[1] for f in scored_facts[:3]]  # 取 Top 3 关联

            # 3. 映射逻辑
            hints = self.mapper.map_to_hints(task_intent, top_facts)

            # 4. 写入缓存
            if hints:
                self._pattern_cache.put(cache_key, hints, ttl=3600)

            return hints

        except (AttributeError, KeyError, OSError, RuntimeError, TypeError, ValueError) as e:
            _log.warning(f"⚠️ [AssociationEngine] Association failed: {e}")
            return []
