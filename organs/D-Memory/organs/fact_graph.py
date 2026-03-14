from __future__ import annotations

import asyncio
import json
import logging
import os
import sqlite3
import time
import uuid
from typing import Any

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
from nucleus.Z_Microkernel.organs.paths import ProjectPaths
from nucleus.Z_Microkernel.utilities.sqlite_utils import managed_connection

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for fact_graph.py'
Tags:
- auto-metadata
Authority: organs/D-Memory/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Fact Graph ≡ Module
# 内涵 ≝ {Fact, Graph}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, FactGraph)}
# 功能 ⊢ {Fact_Graph, Init_Fact, Validate_Graph}
# =============================================================================


_log = logging.getLogger(__name__)


class FactGraph(BaseMembrane):
    """
    结构化事实图谱 (Fact Graph)
    利用 SQLite 实现轻量级 RDF (Triple) 存储与递归查询，提供大模型深度逻辑推理的知识图谱支持。
    """

    def __init__(self, db_path: str = None, loop: asyncio.AbstractEventLoop = None):
        super().__init__(metadata_path="organs/D-Memory/organs/fact_graph.py")
        root = os.environ.get("BOS_ROOT", os.getcwd())
        self.db_path = db_path or os.path.join(root, str(ProjectPaths.get_db_path("memory", "fact_graph.db")))
        self._loop = loop
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self._init_db()

    def _get_connection(self):
        conn = sqlite3.connect(self.db_path, timeout=10)
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA synchronous=NORMAL")
        conn.row_factory = sqlite3.Row
        return managed_connection(conn)

    def _init_db(self):
        """初始化三元组存储表 (PB-5: 增加生命周期元数据与平滑迁移)"""
        schema = """
        CREATE TABLE IF NOT EXISTS fact_triples (
            id TEXT PRIMARY KEY,
            sub TEXT NOT NULL,
            pred TEXT NOT NULL,
            obj TEXT NOT NULL,
            metadata TEXT,
            timestamp REAL DEFAULT (unixepoch('now', 'subsec')),
            importance REAL DEFAULT 1.0,
            access_count INTEGER DEFAULT 0,
            vector_clock TEXT,
            UNIQUE(sub, pred, obj) ON CONFLICT REPLACE
        );
        CREATE INDEX IF NOT EXISTS idx_sub ON fact_triples(sub);
        CREATE INDEX IF NOT EXISTS idx_pred ON fact_triples(pred);
        CREATE INDEX IF NOT EXISTS idx_obj ON fact_triples(obj);
        """
        with self._get_connection() as conn:
            conn.executescript(schema)

            # --- 平滑迁移逻辑 ---
            cursor = conn.execute("PRAGMA table_info(fact_triples)")
            columns = [row["name"] for row in cursor.fetchall()]

            if "importance" not in columns:
                _log.info("[FactGraph] Migrating: Adding 'importance' column")
                conn.execute("ALTER TABLE fact_triples ADD COLUMN importance REAL DEFAULT 1.0")

            if "access_count" not in columns:
                _log.info("[FactGraph] Migrating: Adding 'access_count' column")
                conn.execute("ALTER TABLE fact_triples ADD COLUMN access_count INTEGER DEFAULT 0")

            if "vector_clock" not in columns:
                _log.info("[FactGraph] Migrating: Adding 'vector_clock' column")
                conn.execute("ALTER TABLE fact_triples ADD COLUMN vector_clock TEXT")

            # --- 创建复合索引 (在列确保存在后) ---
            conn.execute("CREATE INDEX IF NOT EXISTS idx_lifecycle ON fact_triples(importance, timestamp)")

            conn.commit()

    def record_access(self, fact_id: str):
        """记录事实被访问的频率，用于热度计算。"""
        with self._get_connection() as conn:
            conn.execute(
                "UPDATE fact_triples SET access_count = access_count + 1 WHERE id = ?",
                (fact_id,)
            )
            conn.commit()

    def add_fact(self, sub: str, pred: str, obj: str, metadata: dict[str, Any] = None) -> str:
        """添加一条事实三元组"""
        return self.add_facts([(sub, pred, obj, metadata)])[0]

    def add_facts(self, facts: list[tuple[str, str, str, dict[str, Any] | None]]) -> list[str]:
        """[PB-5] 批量添加事实三元组，优化写入性能，并触发 P2P 同步。"""
        ids = []
        sync_payload = []
        with self._get_connection() as conn:
            conn.execute("BEGIN TRANSACTION")
            try:
                for sub, pred, obj, metadata in facts:
                    fact_id = str(uuid.uuid4())
                    meta_str = json.dumps(metadata) if metadata else "{}"
                    
                    # [PB-5] VectorClock Logic (Phase 1 Task 1)
                    # For now, use simple node-id:seq or timestamp
                    node_id = os.environ.get("BOS_NODE_ID", "local")
                    vc = json.dumps({node_id: int(time.time())})

                    conn.execute(
                        """
                        INSERT INTO fact_triples (id, sub, pred, obj, metadata, vector_clock)
                        VALUES (?, ?, ?, ?, ?, ?)
                        """,
                        (fact_id, sub, pred, obj, meta_str, vc),
                    )
                    ids.append(fact_id)
                    sync_payload.append({
                        "sub": sub, "pred": pred, "obj": obj, 
                        "metadata": metadata, "vector_clock": vc
                    })
                conn.commit()
            except Exception as e:
                conn.rollback()
                _log.error(f"[FactGraph] Batch insert failed: {e}")
                raise e
        
        # [PB-5] 触发受激同步 (Stimulated Sync)
        if sync_payload:
            try:
                from nucleus.Z_Microkernel.organs.uri_router import Router
                
                # [PB-5] 鲁棒性调度：确保在正确的 event loop 中运行异步任务
                def _do_broadcast():
                    # 在 loop 线程中执行
                    _log.info(f"[FactGraph] _do_broadcast executing for {len(sync_payload)} facts")
                    # 直接获取 Router 实例
                    from nucleus.Z_Microkernel.organs.uri_router import Router
                    # 使用 ensure_future 或 create_task
                    asyncio.ensure_future(Router.call("bos://gateway/p2p/broadcast", {"facts": sync_payload}))

                try:
                    # 优先使用显式注入的 loop，否则尝试获取当前 loop
                    loop = self._loop or asyncio.get_event_loop()
                    _log.info(f"[FactGraph] Scheduling broadcast on loop: {loop}")
                    loop.call_soon_threadsafe(_do_broadcast)
                except Exception as exc:
                    _log.debug(f"[FactGraph] Failed to schedule broadcast: {exc}")
            except (ImportError, RuntimeError, AttributeError):
                pass # Fail-safe: don't block if router is not available

        return ids

    def query(
        self, sub: str | None = None, pred: str | None = None, obj: str | None = None
    ) -> list[dict[str, Any]]:
        """基础查询：通过模式匹配获取三元组"""
        conditions = []
        params = []
        if sub:
            conditions.append("sub = ?")
            params.append(sub)
        if pred:
            conditions.append("pred = ?")
            params.append(pred)
        if obj:
            conditions.append("obj = ?")
            params.append(obj)

        where_clause = " AND ".join(conditions) if conditions else "1=1"
        query = f"SELECT * FROM fact_triples WHERE {where_clause}"

        with self._get_connection() as conn:
            rows = conn.execute(query, params).fetchall()
            return [dict(row) for row in rows]

    async def federated_query(self, params: dict[str, Any]) -> list[dict[str, Any]]:
        """[RFC-015] 联邦图查询：本地搜索 + 邻居广播 + 结果去重。"""
        sub = params.get("sub")
        pred = params.get("pred")
        obj = params.get("obj")
        hop_count = params.get("hop_count", 1)
        federated = params.get("federated", True)

        # 1. 本地查询
        results = self.query(sub, pred, obj)

        # 2. 如果本地结果不足且允许联邦
        if federated and hop_count > 0:
            try:
                from nucleus.Z_Microkernel.mesh.discovery.distributed_discovery import Discovery

                FederationRouter = __import__("organs.D_Gateway.organs.federation_router", fromlist=["FederationRouter"]).FederationRouter

                # 寻找支持知识查询的节点
                nodes = Discovery.lookup("bos://memory/fact/query")

                if nodes:
                    router = FederationRouter()
                    tasks = []
                    for node in nodes:
                        # 避免向自己广播 (此处简化处理)
                        # 构造转发参数，减少跳数
                        fwd_params = params.copy()
                        fwd_params["hop_count"] = hop_count - 1
                        fwd_params["federated"] = True

                        tasks.append(router.route_to_node(node["node_id"], {
                            "uri": "bos://memory/fact/query",
                            "params": fwd_params
                        }))

                    if tasks:
                        remote_responses = await asyncio.gather(*tasks, return_exceptions=True)
                        for resp in remote_responses:
                            if isinstance(resp, list):
                                results.extend(resp)
                            elif isinstance(resp, dict) and "triples" in resp:
                                results.extend(resp["triples"])
            except (
                ImportError,
                AttributeError,
                TypeError,
                ValueError,
                KeyError,
                TimeoutError,
                OSError,
                ConnectionError,
            ) as exc:
                _log.warning("Federated query broadcast failed: %s", exc)

        # 3. 结果去重与聚合 (LWW: 基于 timestamp)
        unique_results = {}
        for r in results:
            key = (r["sub"], r["pred"], r["obj"])
            if key not in unique_results or r.get("timestamp", 0) > unique_results[key].get("timestamp", 0):
                unique_results[key] = r

        return list(unique_results.values())

    # --- 异步通信契约 (Phase 3 Task 2) ---

    def record_artifact(
        self, task_id: str, artifact_name: str, artifact_content: Any, worker_id: str = "system"
    ) -> str:
        """记录中间产物到事实图谱"""
        metadata = {
            "worker_id": worker_id,
            "type": "artifact",
            "artifact_name": artifact_name,
            "content_summary": str(artifact_content)[:100] if artifact_content else "",
        }
        # (task_id) --[produces]--> (artifact_id)
        artifact_id = f"ART-{uuid.uuid4().hex[:8].upper()}"
        self.add_fact(task_id, "produces", artifact_id, metadata)

        # 记录产物详情 (artifact_id) --[is]--> (content)
        self.add_fact(artifact_id, "is", str(artifact_content), {"task_id": task_id})

        return artifact_id

    def record_experience(
        self, worker_id: str, task_id: str, experience: str, tags: list[str] = None
    ) -> str:
        """记录执行经验到事实图谱"""
        metadata = {"task_id": task_id, "type": "experience", "tags": tags or []}
        # (worker_id) --[learned]--> (experience_id)
        exp_id = f"EXP-{uuid.uuid4().hex[:8].upper()}"
        self.add_fact(worker_id, "learned", exp_id, metadata)

        # 记录经验内容
        self.add_fact(exp_id, "description", experience, {"worker_id": worker_id})

        return exp_id

    def record_error(self, task_id: str, error_msg: str, worker_id: str = "system") -> str:
        """记录错误信息到事实图谱"""
        metadata = {"worker_id": worker_id, "type": "error"}
        # (task_id) --[failed_with]--> (error_id)
        err_id = f"ERR-{uuid.uuid4().hex[:8].upper()}"
        self.add_fact(task_id, "failed_with", err_id, metadata)

        # 记录错误详情
        self.add_fact(err_id, "message", error_msg, {"task_id": task_id})

        return err_id

    def recursive_query(
        self, start_entity: str, max_depth: int = 3, direction: str = "forward"
    ) -> list[dict[str, Any]]:
        """
        利用 CTE 执行递归图查询，获取实体的深层依赖网络。
        direction: "forward" (找对象), "backward" (找主体), "both" (双向)
        """
        if direction not in ("forward", "backward", "both"):
            raise ValueError("Direction must be 'forward', 'backward', or 'both'")

        # SQLite Recursive CTE (Common Table Expression)
        cte_base = f"""
        WITH RECURSIVE
        graph_search(depth, sub, pred, obj, path) AS (
            -- 初始节点
            SELECT 1, sub, pred, obj, sub || '->' || obj
            FROM fact_triples
            WHERE {'sub' if direction in ('forward', 'both') else 'obj'} = ?
            {f"UNION SELECT 1, sub, pred, obj, obj || '<-' || sub FROM fact_triples WHERE obj = '{start_entity}'" if direction == 'both' else ""}

            UNION ALL

            -- 递归步
            SELECT gs.depth + 1, ft.sub, ft.pred, ft.obj, gs.path || '->' || ft.obj
            FROM fact_triples ft
            JOIN graph_search gs ON ft.sub = gs.obj
            WHERE gs.depth < ?
        )
        SELECT * FROM graph_search ORDER BY depth;
        """

        # 针对 backward 调整 CTE (简化的反向)
        if direction == "backward":
            cte_base = """
            WITH RECURSIVE
            graph_search(depth, sub, pred, obj, path) AS (
                SELECT 1, sub, pred, obj, obj || '<-' || sub
                FROM fact_triples WHERE obj = ?

                UNION ALL

                SELECT gs.depth + 1, ft.sub, ft.pred, ft.obj, gs.path || '<-' || ft.sub
                FROM fact_triples ft
                JOIN graph_search gs ON ft.obj = gs.sub
                WHERE gs.depth < ?
            )
            SELECT * FROM graph_search ORDER BY depth;
            """

        with self._get_connection() as conn:
            rows = conn.execute(cte_base, (start_entity, max_depth)).fetchall()
            return [dict(row) for row in rows]

    def validate_internal_state(self) -> bool:
        return os.path.exists(self.db_path)


_fact_graph_singleton: FactGraph | None = None
_fact_graph_overrides: dict[str, Any] = {}


def get_graph() -> FactGraph:
    global _fact_graph_singleton
    if _fact_graph_singleton is None:
        _fact_graph_singleton = FactGraph(**_fact_graph_overrides)
        _fact_graph_overrides.clear()
    return _fact_graph_singleton


def reset_graph() -> None:
    global _fact_graph_singleton
    _fact_graph_singleton = None
    _fact_graph_overrides.clear()


class _LazyFactGraphProxy:
    def __getattr__(self, item: str) -> Any:
        return getattr(get_graph(), item)

    def __setattr__(self, key: str, value: Any) -> None:
        if key.startswith("_"):
            object.__setattr__(self, key, value)
            return

        if _fact_graph_singleton is None:
            _fact_graph_overrides[key] = value
            return

        setattr(_fact_graph_singleton, key, value)


Graph = _LazyFactGraphProxy()
