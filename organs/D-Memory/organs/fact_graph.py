"""
---
Type: Organ
Status: ACTIVE
Version: 2.0.0
Authority: organs/D-Memory/AGENTS.md
Layer: L3
Domain: D-Memory
Summary: "FactGraph facade — composes TripleStore, FactQueryEngine, and CRDTEngine."
---
"""

from __future__ import annotations

import asyncio
import logging
import os
import re
from typing import Any

from nucleus.Z_Core.L0_Genome.path_resolver import PathResolver
from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

from .crdt_engine import CRDTEngine
from .fact_query_engine import FactQueryEngine
from .nks.query_cache import QueryCache
from .triple_store import TripleStore

_log = logging.getLogger(__name__)


class FactGraph(BaseMembrane):
    """Facade composing TripleStore + FactQueryEngine + CRDTEngine.

    All public methods are delegated to the appropriate sub-module while
    preserving the original API surface.
    """

    _NODE_ID_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")

    def __init__(self, db_path: str = None, loop: asyncio.AbstractEventLoop = None):
        super().__init__(metadata_path="organs/D-Memory/organs/fact_graph.py")
        node_id = os.environ.get("BOS_NODE_ID", "")
        if node_id and not self._NODE_ID_PATTERN.match(node_id):
            raise ValueError(
                f"Invalid BOS_NODE_ID format: '{node_id}'. "
                "Only alphanumeric characters and hyphens are allowed."
            )
        if not node_id:
            _log.warning("[FactGraph] BOS_NODE_ID not set; defaulting to 'local'")

        self.db_path = db_path or PathResolver.resolve_db("memory", "fact_graph.db")
        self._loop = loop
        self._vc_cache: dict[str, dict] = {}

        from .storage_dal import SQLiteRelationalProvider

        self._storage = SQLiteRelationalProvider(self.db_path)

        self._edge_cache = QueryCache(default_ttl=300.0, max_size=500)

        # Compose sub-modules (shared storage/cache references)
        self._store = TripleStore(
            self._storage,
            self._vc_cache,
            self._edge_cache,
            loop=self._loop,
        )
        self._query = FactQueryEngine(self._storage, self._edge_cache)
        self._crdt = CRDTEngine(self._storage, self._vc_cache, self._edge_cache)

    # ------------------------------------------------------------------
    # Validation helpers
    # ------------------------------------------------------------------

    def _validate_node_id(self) -> bool:
        """Return True if the current BOS_NODE_ID is valid or absent."""
        node_id = os.environ.get("BOS_NODE_ID", "")
        if not node_id:
            _log.warning("[FactGraph] BOS_NODE_ID not set; defaulting to 'local'")
            return True
        return bool(self._NODE_ID_PATTERN.match(node_id))

    def _init_db(self):
        """Delegate to TripleStore (exposed for legacy test access via Graph proxy)."""
        self._store._init_db()

    def _get_connection(self):
        """Deprecated: Use self._storage instead."""
        return self._storage.execute("SELECT 1").connection

    # ------------------------------------------------------------------
    # Storage delegates  →  TripleStore
    # ------------------------------------------------------------------

    def add_fact(self, sub: str, pred: str, obj: str, metadata: dict[str, Any] = None) -> str:
        return self._store.add_fact(sub, pred, obj, metadata)

    def add_facts(
        self,
        facts: list[tuple[str, str, str, dict[str, Any] | None]],
        _remote_sync: bool = False,
    ) -> list[str]:
        return self._store.add_facts(facts, _remote_sync=_remote_sync)

    def create_index(self, column: str) -> bool:
        return self._store.create_index(column)

    def record_artifact(
        self, task_id: str, name: str, content: Any, worker_id: str = "unknown"
    ) -> str:
        return self._store.record_artifact(task_id, name, content, worker_id)

    def record_experience(
        self, worker_id: str, task_id: str, experience: str, tags: list[str] = None
    ) -> str:
        return self._store.record_experience(worker_id, task_id, experience, tags)

    def record_error(self, task_id: str, error_msg: str, worker_id: str = "unknown") -> str:
        return self._store.record_error(task_id, error_msg, worker_id)

    def record_access(self, fact_id: str) -> None:
        self._store.record_access(fact_id)

    def validate_internal_state(self) -> bool:
        return self._store.validate_internal_state()

    # ------------------------------------------------------------------
    # Query delegates  →  FactQueryEngine
    # ------------------------------------------------------------------

    def query(
        self, sub: str | None = None, pred: str | None = None, obj: str | None = None
    ) -> list[dict[str, Any]]:
        return self._query.query(sub, pred, obj)

    def query_stream(
        self,
        sub: str | None = None,
        pred: str | None = None,
        obj: str | None = None,
        batch_size: int = 1000,
    ):
        return self._query.query_stream(sub, pred, obj, batch_size)

    def recursive_query(
        self, start_node: str, max_depth: int = 5, direction: str = "forward"
    ) -> list[dict[str, Any]]:
        return self._query.recursive_query(start_node, max_depth, direction)

    def causal_query(self, start_node: str, max_depth: int = 5) -> list[dict[str, Any]]:
        return self._query.causal_query(start_node, max_depth)

    def compute_freshness_score(self, fact_id: str) -> float:
        return self._query.compute_freshness_score(fact_id)

    def apply_freshness_decay(
        self, threshold_days: int = 90, decay_factor: float = 0.5
    ) -> dict[str, int]:
        return self._query.apply_freshness_decay(threshold_days, decay_factor)

    def query_by_freshness(
        self, min_freshness: float = 0.5, limit: int = 100
    ) -> list[dict[str, Any]]:
        return self._query.query_by_freshness(min_freshness, limit)

    def get_knowledge_digest(self) -> dict[str, Any]:
        return self._query.get_knowledge_digest()

    def get_cache_stats(self) -> dict[str, Any]:
        return self._query.get_cache_stats()

    def fts_search(self, query_text: str, limit: int = 100) -> list[dict[str, Any]]:
        """[PERF] FTS5 全文搜索 - 委托给 TripleStore"""
        return self._store.fts_search(query_text, limit)

    # ------------------------------------------------------------------
    # CRDT delegates  →  CRDTEngine
    # ------------------------------------------------------------------

    def get_diff(self, params: dict[str, Any]) -> dict[str, Any]:
        return self._crdt.get_diff(params)

    def apply_sync(self, params: dict[str, Any]) -> dict[str, Any]:
        return self._crdt.apply_sync(params, self._store.add_facts)

    def generate_sync_snapshot(self, since_timestamp: float | None = None) -> dict[str, Any]:
        return self._crdt.generate_sync_snapshot(since_timestamp)

    def merge_remote_snapshot(self, remote_snapshot: dict[str, Any]) -> dict[str, Any]:
        return self._crdt.merge_remote_snapshot(remote_snapshot, self._store.add_facts)

    def get_sync_conflicts(self, limit: int = 100) -> list[dict[str, Any]]:
        return self._crdt.get_sync_conflicts(limit)

    def get_sync_status(self) -> dict[str, Any]:
        return self._crdt.get_sync_status()

    # ------------------------------------------------------------------
    # Federated query (orchestrates query + sync)
    # ------------------------------------------------------------------

    async def federated_query(self, params: dict) -> dict:
        """联邦查询接口：整合本地与 P2P 邻居知识。"""
        sub = params.get("sub")
        pred = params.get("pred")
        obj = params.get("obj")

        local_results = self.query(sub, pred, obj)

        if not params.get("_local_only"):
            loop = self._loop or asyncio.get_event_loop()
            try:
                loop.create_task(self._background_federated_sync(sub, pred, obj))
            except (RuntimeError, AttributeError, OSError) as e:
                _log.debug("[FactGraph] Failed to schedule background sync: %s", e)

        return {
            "status": "success",
            "results": local_results,
            "count": len(local_results),
            "origin": os.environ.get("BOS_NODE_ID", "local"),
            "sync_triggered": not params.get("_local_only"),
        }

    async def _background_federated_sync(self, sub: str, pred: str, obj: str):
        """后台向 P2P 邻居发起并行知识查询。"""
        try:
            from nucleus.Z_Microkernel.organs.uri_router import Router

            _log.info(
                "🔄 [FactGraph] Initiating background federated sync for (%s, %s, %s)...",
                sub,
                pred,
                obj,
            )
            response = await Router.call(
                "bos://gateway/p2p/query_facts", {"sub": sub, "pred": pred, "obj": obj}
            )

            if response and response.get("status") == "success":
                facts = response.get("results", [])
                if facts:
                    _log.info(
                        "📥 [FactGraph] Merging %d remote facts from federated query.", len(facts)
                    )
                    self.add_facts(
                        [
                            (f.get("sub"), f.get("pred"), f.get("obj"), f.get("metadata"))
                            for f in facts
                        ],
                        _remote_sync=True,
                    )
        except (
            ImportError,
            ModuleNotFoundError,
            AttributeError,
            TypeError,
            ValueError,
            OSError,
            RuntimeError,
            TimeoutError,
            ConnectionError,
        ) as e:
            _log.debug("⚠️ [FactGraph] Background sync failed: %s", e)


# ======================================================================
# Singleton management
# ======================================================================

_fact_graph_singleton = None
_fact_graph_overrides: dict = {}


def get_fact_graph() -> FactGraph:
    """获取全域事实图谱单例"""
    global _fact_graph_singleton
    if _fact_graph_singleton is None:
        _fact_graph_singleton = FactGraph(**_fact_graph_overrides)
    return _fact_graph_singleton


get_graph = get_fact_graph


def reset_graph():
    """Reset the global singleton (mainly for tests)."""
    global _fact_graph_singleton
    _fact_graph_singleton = None
    _fact_graph_overrides.clear()


class _LazyFactGraphProxy:
    """惰性代理，延迟初始化"""

    def __getattr__(self, name: str) -> Any:
        return getattr(get_fact_graph(), name)

    def __setattr__(self, key, value):
        if key in ["_fact_graph_singleton", "_fact_graph_overrides"]:
            super().__setattr__(key, value)
            return
        if _fact_graph_singleton is None:
            _fact_graph_overrides[key] = value
            return
        setattr(_fact_graph_singleton, key, value)


Graph = _LazyFactGraphProxy()
