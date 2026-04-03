"""
---
Type: Component
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L3
Summary: 'SwarmMemoryBridge: Distributed associative search for cross-node knowledge.'
---
"""

from __future__ import annotations

import asyncio
import importlib
import logging
from typing import Any, List, Dict, Optional

_log = logging.getLogger(__name__)


def _get_p2p() -> Any:
    try:
        gateway_module = importlib.import_module("organs.D_Gateway.organs.p2p_discovery")
    except (ImportError, ModuleNotFoundError, AttributeError) as exc:
        raise ImportError("p2p_discovery unavailable") from exc
    get_p2p = getattr(gateway_module, "get_p2p", None)
    if not callable(get_p2p):
        raise AttributeError("p2p_discovery module missing get_p2p")
    return get_p2p()


def _get_reputation_ledger() -> Any:
    try:
        gateway_module = importlib.import_module("organs.D_Gateway.organs.reputation_ledger")
    except (ImportError, ModuleNotFoundError, AttributeError) as exc:
        raise ImportError("reputation_ledger unavailable") from exc
    ledger_cls = getattr(gateway_module, "ReputationLedger", None)
    if ledger_cls is None:
        raise AttributeError("reputation_ledger module missing ReputationLedger")
    return ledger_cls()

class SwarmMemoryBridge:
    """
    [TRK-041] 蜂巢联想桥接器 (SwarmMemoryBridge)
    负责在 P2P 网络中执行语义搜索，实现跨节点的“联想记忆”。
    """

    def __init__(self):
        # 延迟导入以避免循环依赖
        self._p2p = None
        self._ledger = None
        self._vector_gateway = None

    def _ensure_deps(self):
        if not self._p2p:
            self._p2p = _get_p2p()
        if not self._ledger:
            self._ledger = _get_reputation_ledger()
        if not self._vector_gateway:
            from .vector_memory_gateway_v2 import global_vector_gateway_v2
            self._vector_gateway = global_vector_gateway_v2

    async def broadcast_semantic_query(self, embedding: List[float], threshold: float = 0.6) -> List[Dict[str, Any]]:
        """
        向 Swarm 广播语义查询，并根据声誉进行加权过滤。
        """
        self._ensure_deps()
        _log.info("📡 [SwarmMemory] Broadcasting semantic associative query...")
        
        # 1. 通过 P2P 链路查询邻居
        raw_responses = await self._p2p.query_facts({"embedding": embedding, "limit": 5})
        
        results = []
        for resp in raw_responses:
            node_id = resp.get("node_id")
            similarity = resp.get("similarity", 0.0)
            
            # 2. 获取该节点的声誉分
            reputation = self._ledger.get_score(node_id)
            
            # 3. 加权算法：(Similarity * 0.7) + (Reputation * 0.3)
            relevance_score = (similarity * 0.7) + (reputation * 0.3)
            
            if relevance_score >= threshold:
                results.append({
                    "node_id": node_id,
                    "fact": resp.get("fact"),
                    "relevance_score": relevance_score,
                    "original_similarity": similarity,
                    "provider_reputation": reputation
                })
        
        # 4. 按相关性排序
        results.sort(key=lambda x: x["relevance_score"], reverse=True)
        _log.info("🧠 [SwarmMemory] Found %d relevant swarm associations.", len(results))
        return results

    async def handle_remote_query(self, embedding: List[float], limit: int = 5) -> List[Dict[str, Any]]:
        """
        处理来自远程节点的查询请求。
        包含隐私过滤逻辑。
        """
        self._ensure_deps()
        _log.debug("📥 [SwarmMemory] Handling remote associative query...")
        
        # 1. 获取默认后端进行检索
        backend = self._vector_gateway._get_backend("default")
        search_results = backend.search(query_vector=embedding, limit=limit * 2)
        
        # 2. 隐私过滤
        filtered_results = []
        for r in search_results:
            tags = r.metadata.get("tags", []) if r.metadata else []
            if "private" in tags or "internal" in tags:
                continue
            
            filtered_results.append({
                "fact": r.content,
                "similarity": r.similarity,
                "metadata": r.metadata
            })
            
            if len(filtered_results) >= limit:
                break
                
        return filtered_results
