"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Memory/AGENTS.md
Layer: L3
Domain: D-Memory
Summary: "Structured fact graph backed by SQLite triples with lifecycle metadata."
---
"""

from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 1.1.0
Owner: '@Kiro'
Layer: L3
Summary: 'FactGraph: Structured triple store with CRDT and stimulated sync.'
Authority: organs/D-Memory/AGENTS.md
---
"""

import asyncio
import functools
import inspect
import json
import logging
import os
import re
import sqlite3
import time
import uuid
from typing import Any

from nucleus.Z_Core.L0_Genome.path_resolver import PathResolver
from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

_log = logging.getLogger(__name__)

# [TRK-015] Edge caching for federated inference
from .nks.query_cache import QueryCache


@functools.lru_cache(maxsize=1024)
def _json_loads_cached(s: str) -> dict:
    return json.loads(s)

class FactGraph(BaseMembrane):
    """
    结构化事实图谱 (Fact Graph)
    利用 SQLite 实现轻量级 RDF (Triple) 存储与递归查询，提供大模型长效记忆与因果关联能力。
    """

    # Alphanumeric, hyphens, dots, and underscores allowed (hostnames use dots)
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
        self._vc_cache: dict[str, dict] = {} # [RFC-019] In-memory cache for vector clocks

        # [TRK-024] Universal Storage DAL
        from .storage_dal import SQLiteRelationalProvider
        self._storage = SQLiteRelationalProvider(self.db_path)

        # [TRK-015] Edge cache for federated query optimization
        self._edge_cache = QueryCache(default_ttl=300.0, max_size=500)

        self._init_db()

    def _validate_node_id(self) -> bool:
        """Return True if the current BOS_NODE_ID is valid or absent (defaults to 'local')."""
        node_id = os.environ.get("BOS_NODE_ID", "")
        if not node_id:
            _log.warning("[FactGraph] BOS_NODE_ID not set; defaulting to 'local'")
            return True
        return bool(self._NODE_ID_PATTERN.match(node_id))

    def _get_connection(self):
        """Deprecated: Use self._storage instead."""
        return self._storage.execute("SELECT 1").connection # Hack for legacy code compatibility if needed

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
            lamport_clock INTEGER DEFAULT 0,
            source_node_id TEXT,
            UNIQUE(sub, pred, obj) ON CONFLICT REPLACE
        );
        CREATE TABLE IF NOT EXISTS fact_embeddings (
            fact_id TEXT PRIMARY KEY,
            embedding BLOB NOT NULL,
            FOREIGN KEY(fact_id) REFERENCES fact_triples(id) ON DELETE CASCADE
        );
        CREATE INDEX IF NOT EXISTS idx_sub ON fact_triples(sub);
        CREATE INDEX IF NOT EXISTS idx_pred ON fact_triples(pred);
        CREATE INDEX IF NOT EXISTS idx_obj ON fact_triples(obj);
        """
        with self._storage.execute("SELECT 1").connection as conn:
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

            if "lamport_clock" not in columns:
                _log.info("[FactGraph] Migrating: Adding 'lamport_clock' column")
                conn.execute("ALTER TABLE fact_triples ADD COLUMN lamport_clock INTEGER DEFAULT 0")

            if "source_node_id" not in columns:
                _log.info("[FactGraph] Migrating: Adding 'source_node_id' column")
                conn.execute("ALTER TABLE fact_triples ADD COLUMN source_node_id TEXT")

            # --- 创建复合索引 (在列确保存在后) ---
            conn.execute("CREATE INDEX IF NOT EXISTS idx_lifecycle ON fact_triples(importance, timestamp)")

            conn.commit()

    def add_fact(self, sub: str, pred: str, obj: str, metadata: dict[str, Any] = None) -> str:
        """添加一条事实三元组"""
        return self.add_facts([(sub, pred, obj, metadata)])[0]

    def add_facts(self, facts: list[tuple[str, str, str, dict[str, Any] | None]], _remote_sync: bool = False) -> list[str]:
        """[PB-5/RFC-015] 批量添加/合并事实三元组。执行综合判定引擎 (Comprehensive Judgment)。"""
        ids = []
        sync_payload = []

        # 加载声誉账本 (动态导入)
        reputation_ledger = None
        try:
            ReputationLedgerMod = __import__("organs.D_Economy.organs.reputation_ledger", fromlist=["ReputationLedger"])
            reputation_ledger = ReputationLedgerMod.ReputationLedger()
        except (ImportError, AttributeError):
            pass

        with self._storage.execute("SELECT 1").connection as conn:
            conn.execute("BEGIN TRANSACTION")
            try:
                for sub, pred, obj, metadata in facts:
                    cursor = conn.execute(
                        "SELECT id, importance, lamport_clock, source_node_id, vector_clock FROM fact_triples WHERE sub=? AND pred=? AND obj=?",
                        (sub, pred, obj)
                    )
                    existing = cursor.fetchone()

                    # 提取传入的事实元数据
                    m = metadata or {}
                    in_importance = float(m.get("importance", 1.0))

                    # [RFC-019] 性能优化：优先从元数据提取 VC，否则尝试缓存
                    in_vc_raw = m.get("vector_clock")
                    if isinstance(in_vc_raw, dict):
                        in_vc = in_vc_raw
                    elif isinstance(in_vc_raw, str):
                        try:
                            in_vc = _json_loads_cached(in_vc_raw)
                        except (json.JSONDecodeError, ValueError):
                            _log.warning("[FactGraph] Invalid JSON vector_clock, using default: %s", in_vc_raw[:50])
                            in_vc = {}
                    else:
                        in_vc = {}

                    # [RFC-015] 如果是本地写，Lamport Clock 自增；如果是远程同步，使用传入值
                    if _remote_sync:
                        in_lamport = int(m.get("lamport_clock", 0))
                        in_node_id = m.get("source_node_id", "remote")
                    else:
                        in_lamport = (existing["lamport_clock"] or 0) + 1 if existing else 1
                        in_node_id = os.environ.get("BOS_NODE_ID", "local")

                        # 本地写入时，时钟滴答
                        in_vc[in_node_id] = in_vc.get(in_node_id, 0) + 1

                    if existing:
                        fact_id = existing["id"]
                        ex_importance = existing["importance"]
                        ex_lamport = existing["lamport_clock"]
                        ex_node_id = existing["source_node_id"]

                        # [RFC-019] 优先从内存缓存获取向量时钟
                        ex_vc = self._vc_cache.get(fact_id)
                        if ex_vc is None:
                            try:
                                ex_vc = json.loads(existing["vector_clock"] or "{}")
                                self._vc_cache[fact_id] = ex_vc
                            except json.JSONDecodeError:
                                ex_vc = {}

                        # --- CRDT 向量时钟合并与因果判定 (RFC-019) ---
                        # 判断 in_vc 是否严格主导 ex_vc (in_vc >= ex_vc 且 至少有一个 key 严格大于)
                        all_keys = set(in_vc.keys()) | set(ex_vc.keys())
                        in_dominates = all(in_vc.get(k, 0) >= ex_vc.get(k, 0) for k in all_keys) and any(in_vc.get(k, 0) > ex_vc.get(k, 0) for k in all_keys)
                        ex_dominates = all(ex_vc.get(k, 0) >= in_vc.get(k, 0) for k in all_keys) and any(ex_vc.get(k, 0) > in_vc.get(k, 0) for k in all_keys)

                        apply_update = False

                        if in_dominates:
                            apply_update = True  # 新数据是因果上的后来者
                        elif not ex_dominates:
                            # 发生并发冲突 (Concurrent)，进入仲裁
                            if in_lamport > ex_lamport:
                                apply_update = True
                            elif in_lamport == ex_lamport:
                                if in_importance > ex_importance:
                                    apply_update = True
                                elif in_importance == ex_importance:
                                    # 比对声誉
                                    in_rep = reputation_ledger.get_reputation(in_node_id) if reputation_ledger else 0.5
                                    ex_rep = reputation_ledger.get_reputation(ex_node_id) if reputation_ledger else 0.5
                                    if in_rep > ex_rep:
                                        apply_update = True
                                    elif in_rep == ex_rep:
                                        # Node ID 排序防止震荡 (LWW 兜底)
                                        if in_node_id > str(ex_node_id):
                                            apply_update = True

                        final_vc = ex_vc
                        if apply_update:
                            # 合并 Vector Clock
                            final_vc = {k: max(in_vc.get(k, 0), ex_vc.get(k, 0)) for k in all_keys}
                            self._vc_cache[fact_id] = final_vc # 更新缓存

                            vc_str = json.dumps(final_vc)
                            meta_str = json.dumps(metadata) if metadata else "{}"
                            conn.execute(
                                "UPDATE fact_triples SET metadata=?, vector_clock=?, lamport_clock=?, source_node_id=?, importance=? WHERE id=?",
                                (meta_str, vc_str, in_lamport, in_node_id, in_importance, fact_id)
                            )
                        ids.append(fact_id)
                    else:
                        # 新增事实
                        fact_id = str(uuid.uuid4())
                        vc_str = json.dumps(in_vc)
                        meta_str = json.dumps(metadata) if metadata else "{}"
                        conn.execute(
                            """
                            INSERT INTO fact_triples (id, sub, pred, obj, metadata, vector_clock, lamport_clock, source_node_id, importance)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                            """,
                            (fact_id, sub, pred, obj, meta_str, vc_str, in_lamport or 1, in_node_id, in_importance),
                        )
                        ids.append(fact_id)
                        self._vc_cache[fact_id] = in_vc
                        final_vc = in_vc

                    if not _remote_sync:
                        sync_payload.append({
                            "sub": sub, "pred": pred, "obj": obj,
                            "metadata": metadata,
                            "vector_clock": json.dumps(final_vc),
                            "lamport_clock": in_lamport or 1,
                            "source_node_id": in_node_id,
                            "importance": in_importance
                        })
                conn.commit()
            except (sqlite3.Error, TypeError, ValueError, OSError) as e:
                conn.rollback()
                _log.error(f"[FactGraph] Batch insert/merge failed: {e}")
                raise

        # [RFC-015] 触发向量嵌入更新 (后台)
        if ids:
            try:
                loop = self._loop or asyncio.get_event_loop()
                loop.run_in_executor(None, self._update_embeddings_background, ids)
            except (RuntimeError, AttributeError, OSError):
                pass

        # [PB-5] 触发受激同步 (Stimulated Sync)
        if sync_payload:
            try:
                from nucleus.Z_Microkernel.organs.uri_router import Router

                try:
                    loop = self._loop or asyncio.get_event_loop()
                    _log.info(f"[FactGraph] scheduling stimulated sync for {len(sync_payload)} facts")
                    result = Router.call("bos://gateway/p2p/broadcast", {"facts": sync_payload})
                    if inspect.isawaitable(result):
                        asyncio.run_coroutine_threadsafe(result, loop)
                    else:
                        loop.call_soon_threadsafe(lambda: result)
                except (RuntimeError, AttributeError, OSError) as exc:
                    _log.debug(f"[FactGraph] Failed to schedule broadcast: {exc}")
            except (ImportError, RuntimeError, AttributeError):
                pass

        # [TRK-015] Invalidate cache for affected patterns (substring match)
        for sub, pred, _obj, _metadata in facts:
            self._edge_cache.invalidate_pattern(f"fact:{sub}:{pred}:")

        return ids

    def create_index(self, column: str) -> bool:
        """[PB-5] 动态创建索引，响应 AI 自愈指令。"""
        if column not in ["sub", "pred", "obj", "importance", "timestamp", "access_count"]:
            _log.warning(f"[FactGraph] Invalid column for indexing: {column}")
            return False

        index_name = f"idx_dynamic_{column}"
        try:
            with self._storage.execute("SELECT 1").connection as conn:
                conn.execute(f"CREATE INDEX IF NOT EXISTS {index_name} ON fact_triples({column})")
                conn.commit()
            _log.info(f"✅ [FactGraph] Dynamic index created: {index_name}")
            return True
        except sqlite3.Error as e:
            _log.error(f"[FactGraph] Failed to create dynamic index: {e}")
            return False

    def record_artifact(self, task_id: str, name: str, content: Any, worker_id: str = "unknown") -> str:
        """记录任务产出的中间件或最终制品元数据。"""
        # [PB-5] Match contract test expectation (ART- prefix)
        art_id = f"ART-{uuid.uuid4().hex[:8]}"
        metadata = {
            "id": art_id,
            "name": name,
            "type": "artifact",
            "worker": worker_id,
            "size": len(str(content)),
            "content_sample": str(content)[:100],
            name: True # [PB-5] Match contract test expectation: name as key
        }
        # 1. 记录产出关系
        self.add_fact(task_id, "produces", art_id, metadata)
        # 2. 记录内容详情 (Contract Test Expectation)
        self.add_fact(art_id, "is", str(content), metadata)

        return art_id

    def record_experience(self, worker_id: str, task_id: str, experience: str, tags: list[str] = None) -> str:
        """将执行经验存入事实图，供未来学习。"""
        import hashlib
        exp_hash = hashlib.md5(experience.encode()).hexdigest()[:8]
        # [PB-5] Match contract test expectation (EXP- prefix)
        exp_id = f"EXP-{exp_hash}"

        metadata = {
            "id": exp_id,
            "type": "experience",
            "task": task_id,
            "tags": tags or [],
            "raw_experience": experience
        }
        # [PB-5] Match contract test expectation: tags as keys
        if tags:
            for tag in tags:
                metadata[tag] = True

        # 1. 记录学习关联
        self.add_fact(worker_id, "learned", exp_id, metadata)
        # 2. 记录内容描述 (Contract Test Expectation)
        self.add_fact(exp_id, "description", experience, metadata)

        return exp_id

    def record_error(self, task_id: str, error_msg: str, worker_id: str = "unknown") -> str:
        """记录任务执行中的错误事实。"""
        err_id = f"ERR-{uuid.uuid4().hex[:8]}"
        metadata = {"type": "error", "worker": worker_id, "message": error_msg}
        # Match TestFactGraphComms: (task_id, "failed_with", err_id)
        self.add_fact(task_id, "failed_with", err_id, metadata)
        return err_id

    def record_access(self, fact_id: str) -> None:
        """更新事实的访问计数。"""
        with self._storage.execute("SELECT 1").connection as conn:
            conn.execute(
                "UPDATE fact_triples SET access_count = access_count + 1 WHERE id = ?",
                (fact_id,),
            )
            conn.commit()

    async def federated_query(self, params: dict) -> dict:
        """联邦查询接口：整合本地与 P2P 邻居知识。"""
        sub = params.get("sub")
        pred = params.get("pred")
        obj = params.get("obj")

        local_results = self.query(sub, pred, obj)

        # [PB-6] 异步并行查询调度器 (Parallel Query Scheduler)
        if not params.get("_local_only"):
            # We don't await this; let it run in the background.
            loop = self._loop or asyncio.get_event_loop()
            try:
                loop.create_task(self._background_federated_sync(sub, pred, obj))
            except (RuntimeError, AttributeError, OSError) as e:
                _log.debug(f"[FactGraph] Failed to schedule background sync: {e}")

        return {
            "status": "success",
            "results": local_results,
            "count": len(local_results),
            "origin": os.environ.get("BOS_NODE_ID", "local"),
            "sync_triggered": not params.get("_local_only")
        }

    async def _background_federated_sync(self, sub: str, pred: str, obj: str):
        """后台向 P2P 邻居发起并行知识查询，结果通过 CRDT 引擎自动合并。"""
        try:
            from nucleus.Z_Microkernel.organs.uri_router import Router
            _log.info(f"🔄 [FactGraph] Initiating background federated sync for ({sub}, {pred}, {obj})...")

            # 广播查询请求
            response = await Router.call("bos://gateway/p2p/query_facts", {
                "sub": sub,
                "pred": pred,
                "obj": obj
            })

            if response and response.get("status") == "success":
                facts = response.get("results", [])
                if facts:
                    _log.info(f"📥 [FactGraph] Merging {len(facts)} remote facts from federated query.")
                    # Reuse add_facts bulk insert mechanism which handles CRDT clock checks
                    self.add_facts([
                        (f.get("sub"), f.get("pred"), f.get("obj"), f.get("metadata"))
                        for f in facts
                    ], _remote_sync=True)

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
            _log.debug(f"⚠️ [FactGraph] Background sync failed: {e}")

    def get_knowledge_digest(self) -> dict[str, Any]:
        """
        [RFC-015] 获取知识摘要：返回一个基于向量指纹的知识库快照。
        用于快速识别不同节点间的知识密度差异。
        """
        import numpy as np
        with self._storage.execute("SELECT 1").connection as conn:
            # 获取所有嵌入并计算均值指纹
            rows = conn.execute("SELECT embedding FROM fact_embeddings").fetchall()

            if not rows:
                fingerprint = []
            else:
                # 将 blob 转换回 numpy 数组并计算平均向量
                embeddings = [np.frombuffer(row["embedding"], dtype=np.float32) for row in rows]
                fingerprint = np.mean(embeddings, axis=0).tolist()

            # 获取元数据统计
            stats = conn.execute("""
                SELECT
                    COUNT(*) as total_count,
                    MAX(timestamp) as last_updated,
                    MAX(lamport_clock) as max_lamport
                FROM fact_triples
            """).fetchone()

        return {
            "status": "success",
            "node_id": os.environ.get("BOS_NODE_ID", "local"),
            "fingerprint": fingerprint,
            "stats": {
                "total_count": stats["total_count"],
                "last_updated": stats["last_updated"],
                "max_lamport": stats["max_lamport"]
            }
        }

    def _update_embeddings_background(self, fact_ids: list[str]):
        """后台更新事实的向量嵌入。"""
        try:
            from .embedding_engine import EmbeddingEngine
            engine = EmbeddingEngine()

            with self._storage.execute("SELECT 1").connection as conn:
                for fid in fact_ids:
                    # 获取三元组文本
                    row = conn.execute("SELECT sub, pred, obj FROM fact_triples WHERE id=?", (fid,)).fetchone()
                    if row:
                        text = f"{row['sub']} {row['pred']} {row['obj']}"
                        vector = engine.get_embedding(text)
                        if vector is not None:
                            conn.execute(
                                "INSERT OR REPLACE INTO fact_embeddings (fact_id, embedding) VALUES (?, ?)",
                                (fid, vector.astype('float32').tobytes())
                            )
                conn.commit()
        except (
            ImportError,
            AttributeError,
            LookupError,
            OSError,
            RuntimeError,
            TypeError,
            ValueError,
            sqlite3.Error,
        ) as e:
            _log.debug(f"[FactGraph] Background embedding update failed: {e}")

    def get_diff(self, params: dict[str, Any]) -> dict[str, Any]:
        """
        [RFC-015] 获取增量差异：返回自给定时间戳或 Lamport 时钟以来更新的所有事实。
        """
        since_ts = params.get("since_timestamp", 0.0)
        since_lamport = params.get("since_lamport", 0)

        sql = """
            SELECT id, sub, pred, obj, metadata, timestamp, importance, vector_clock, lamport_clock, source_node_id
            FROM fact_triples
            WHERE timestamp > ? OR lamport_clock > ?
        """

        with self._storage.execute("SELECT 1").connection as conn:
            cursor = conn.execute(sql, (since_ts, since_lamport))
            facts = []
            for row in cursor.fetchall():
                meta = json.loads(row["metadata"]) if row["metadata"] else {}

                # [RFC-015] 隐私过滤 (Privacy Filter)
                # 如果 visibility 显式设置为 local，则不参与联邦同步
                if meta.get("visibility") == "local":
                    continue

                facts.append({
                    "id": row["id"],
                    "sub": row["sub"],
                    "pred": row["pred"],
                    "obj": row["obj"],
                    "metadata": meta,
                    "timestamp": row["timestamp"],
                    "importance": row["importance"],
                    "vector_clock": json.loads(row["vector_clock"]) if row["vector_clock"] else {},
                    "lamport_clock": row["lamport_clock"],
                    "source_node_id": row["source_node_id"],
                })

        return {

            "status": "success",
            "facts": facts,
            "count": len(facts),
            "current_timestamp": time.time(),
            "max_lamport": max([f["lamport_clock"] for f in facts]) if facts else since_lamport
        }

    def apply_sync(self, params: dict[str, Any]) -> dict[str, Any]:
        """
        [RFC-015] 应用来自远程节点的同步数据。
        使用 CRDT LWW (Last-Write-Wins) 逻辑合并事实。
        """
        remote_facts = params.get("facts", [])
        if not remote_facts:
            return {"status": "success", "applied_count": 0}

        applied = 0
        skipped = 0

        # 准备批量添加的元组列表
        facts_to_add = []
        for rf in remote_facts:
            # 在这里我们可以执行更复杂的 CRDT 冲突检测
            # 目前 add_facts 已经具备了基本的 LWW 覆盖逻辑
            facts_to_add.append((
                rf["sub"],
                rf["pred"],
                rf["obj"],
                rf.get("metadata")
            ))
            applied += 1

        if facts_to_add:
            # 调用 add_facts，设置 _remote_sync=True 避免循环广播
            self.add_facts(facts_to_add, _remote_sync=True)

        # [TRK-015] Invalidate all fact cache after sync (substring match)
        self._edge_cache.invalidate_pattern("fact:")

        return {
            "status": "success",
            "applied_count": applied,
            "skipped_count": skipped
        }

    def query(

        self, sub: str | None = None, pred: str | None = None, obj: str | None = None
    ) -> list[dict[str, Any]]:
        """[TRK-015] 基础查询：通过模式匹配获取三元组（带边缘缓存）"""
        # [TRK-015] Generate cache key with "fact:" prefix for "fact:*" invalidation
        cache_key = f"fact:{sub}:{pred}:{obj}"

        # [TRK-015] Check cache first
        cached_result = self._edge_cache.get(cache_key)
        if cached_result is not None:
            return cached_result

        # Cache miss - execute query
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

        where_clause = " WHERE " + " AND ".join(conditions) if conditions else ""
        sql = f"SELECT id, sub, pred, obj, metadata, timestamp, importance, vector_clock, lamport_clock, source_node_id FROM fact_triples{where_clause}"

        with self._storage.execute("SELECT 1").connection as conn:
            cursor = conn.execute(sql, params)
            result = [
                {
                    "id": row["id"],
                    "sub": row["sub"],
                    "pred": row["pred"],
                    "obj": row["obj"],
                    "metadata": row["metadata"], # [PB-5] Return as string for backward-compatible json.loads()
                    "timestamp": row["timestamp"],
                    "importance": row["importance"],
                    "vector_clock": row["vector_clock"] if row["vector_clock"] else "{}",
                    "lamport_clock": row["lamport_clock"],
                    "source_node_id": row["source_node_id"],
                }
                for row in cursor.fetchall()
            ]

        # [TRK-015] Cache result with 300s TTL
        self._edge_cache.set(cache_key, result, ttl=300.0)

        return result

    def query_stream(
        self, sub: str | None = None, pred: str | None = None, obj: str | None = None, batch_size: int = 1000
    ):
        """[RFC-030] 内存安全查询：通过生成器按批次流式返回查询结果，避免 OOM。"""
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

        where_clause = " WHERE " + " AND ".join(conditions) if conditions else ""
        sql = f"SELECT id, sub, pred, obj, metadata, timestamp, importance, vector_clock, lamport_clock, source_node_id FROM fact_triples{where_clause}"

        with self._storage.execute("SELECT 1").connection as conn:
            cursor = conn.cursor()
            cursor.execute(sql, params)
            while True:
                rows = cursor.fetchmany(batch_size)
                if not rows:
                    break
                for row in rows:
                    yield {
                        "id": row["id"],
                        "sub": row["sub"],
                        "pred": row["pred"],
                        "obj": row["obj"],
                        "metadata": row["metadata"],
                        "timestamp": row["timestamp"],
                        "importance": row["importance"],
                        "vector_clock": row["vector_clock"] if row["vector_clock"] else "{}",
                        "lamport_clock": row["lamport_clock"],
                        "source_node_id": row["source_node_id"],
                    }

    def recursive_query(self, start_node: str, max_depth: int = 5, direction: str = "forward") -> list[dict[str, Any]]:
        """深度递归查询：追踪关联链路 (CTE 实现)"""

        # Determine join column based on direction
        if direction == "backward":
            # Search where OBJ matches, then join FT.OBJ = GS.SUB
            anchor_col = "obj"
            join_clause = "ft.obj = gs.sub"
        else:
            # Default to forward
            anchor_col = "sub"
            join_clause = "ft.sub = gs.obj"

        sql = f"""
        WITH RECURSIVE graph_search(depth, sub, pred, obj, path) AS (
            SELECT 1, sub, pred, obj,
                   CASE
                     WHEN '{direction}' == 'backward' THEN obj || '<-' || sub
                     ELSE sub || '->' || obj
                   END
            FROM fact_triples
            WHERE {anchor_col} = ?
            UNION ALL
            SELECT gs.depth + 1, ft.sub, ft.pred, ft.obj,
                   CASE
                     WHEN '{direction}' == 'backward' THEN gs.path || '<-' || ft.sub
                     ELSE gs.path || '->' || ft.obj
                   END
            FROM fact_triples ft
            JOIN graph_search gs ON {join_clause}
            WHERE gs.depth < ?
        )
        SELECT * FROM graph_search;
        """
        with self._storage.execute("SELECT 1").connection as conn:
            cursor = conn.execute(sql, (start_node, max_depth))
            return [dict(row) for row in cursor.fetchall()]

    def causal_query(self, start_node: str, max_depth: int = 5) -> list[dict[str, Any]]:
        """[REQ-L1] 因果链递归查询：优先追踪 results_in, caused_by, leads_to 等因果谓词。"""
        causal_preds = "('results_in', 'caused_by', 'leads_to', 'produces', 'triggers')"

        sql = f"""
        WITH RECURSIVE causal_chain(depth, sub, pred, obj, path, score) AS (
            SELECT 1, sub, pred, obj, sub || '->' || obj,
                   CASE WHEN pred IN {causal_preds} THEN 1.0 ELSE 0.5 END
            FROM fact_triples
            WHERE sub = ?
            UNION ALL
            SELECT cc.depth + 1, ft.sub, ft.pred, ft.obj, cc.path || '->' || ft.obj,
                   cc.score + CASE WHEN ft.pred IN {causal_preds} THEN 1.0 ELSE 0.5 END
            FROM fact_triples ft
            JOIN causal_chain cc ON ft.sub = cc.obj
            WHERE cc.depth < ?
        )
        SELECT * FROM causal_chain ORDER BY score DESC, depth ASC;
        """
        with self._storage.execute("SELECT 1").connection as conn:
            cursor = conn.execute(sql, (start_node, max_depth))
            return [dict(row) for row in cursor.fetchall()]

    # ==========================================================================
    # Phase 3: Adaptive Freshness (智能衰减算法)
    # ==========================================================================

    def compute_freshness_score(self, fact_id: str) -> float:
        """
        计算单个事实的新鲜度分数 (0.0 - 1.0)

        新鲜度算法考虑:
        - 时间衰减: 从创建时间开始按指数衰减
        - 访问加成: 频繁访问的事实保持新鲜
        - 重要性加权: 高重要性事实衰减更慢

        Returns:
            float: 新鲜度分数 (1.0 = 最新, 0.0 = 完全陈旧)
        """
        with self._storage.execute("SELECT 1").connection as conn:
            cursor = conn.execute(
                """SELECT timestamp, importance, access_count
                   FROM fact_triples WHERE id = ?""",
                (fact_id,)
            )
            row = cursor.fetchone()

            if not row:
                return 0.0

            timestamp = row["timestamp"]
            importance = row["importance"]
            access_count = row["access_count"]

        # 当前时间戳 (秒)
        now = time.time()
        age_seconds = now - timestamp
        age_days = age_seconds / 86400  # 转换为天数

        # 基础时间衰减 (指数衰减, 半衰期根据重要性调整)
        half_life = 30 * importance  # 重要性越高, 半衰期越长 (30天 * importance)
        time_decay = 2.0 ** (-age_days / half_life)

        # 访问加成 (对数刻度, 防止过度加成)
        access_bonus = min(0.3, 0.1 * (1 + access_count) ** 0.3)

        # 综合新鲜度分数
        freshness = time_decay + access_bonus
        return max(0.0, min(1.0, freshness))

    def apply_freshness_decay(
        self, threshold_days: int = 90, decay_factor: float = 0.5
    ) -> dict[str, int]:
        """
        批量应用新鲜度衰减, 降低陈旧事实的重要性

        Args:
            threshold_days: 衰减阈值天数 (默认90天)
            decay_factor: 衰减系数 (默认0.5, 即重要性减半)

        Returns:
            dict: 包含 updated_count 和 skipped_count 的统计信息
        """
        threshold_timestamp = time.time() - (threshold_days * 86400)

        with self._storage.execute("SELECT 1").connection as conn:
            conn.execute("BEGIN TRANSACTION")
            try:
                # 查找需要衰减的事实
                cursor = conn.execute(
                    """SELECT id, importance, access_count
                       FROM fact_triples
                       WHERE timestamp < ? AND access_count < 5""",
                    (threshold_timestamp,)
                )
                stale_facts = cursor.fetchall()

                updated = 0
                skipped = 0

                for fact in stale_facts:
                    fact_id = fact["id"]
                    current_importance = fact["importance"]
                    fact["access_count"]

                    # 计算新的重要性
                    new_importance = max(0.1, current_importance * decay_factor)

                    # 更新数据库
                    conn.execute(
                        """UPDATE fact_triples
                           SET importance = ?
                           WHERE id = ?""",
                        (new_importance, fact_id)
                    )
                    updated += 1

                conn.commit()

                _log.info(
                    f"[FactGraph] Applied freshness decay: {updated} updated, {skipped} skipped"
                )

                return {"updated_count": updated, "skipped_count": skipped}

            except sqlite3.Error as e:
                conn.rollback()
                _log.error(f"[FactGraph] Freshness decay failed: {e}")
                raise

    def query_by_freshness(
        self, min_freshness: float = 0.5, limit: int = 100
    ) -> list[dict[str, Any]]:
        """
        按新鲜度查询事实, 返回新鲜度高于阈值的事实

        Args:
            min_freshness: 最小新鲜度阈值 (0.0 - 1.0)
            limit: 最大返回数量

        Returns:
            list: 包含 freshness_score 字段的事实列表
        """
        # 获取所有候选事实
        with self._storage.execute("SELECT 1").connection as conn:
            cursor = conn.execute(
                """SELECT id, sub, pred, obj, metadata, timestamp,
                          importance, access_count
                   FROM fact_triples
                   ORDER BY timestamp DESC
                   LIMIT ?""",
                (limit * 2,)  # 获取更多候选以进行过滤
            )
            candidates = cursor.fetchall()

        # 计算新鲜度并过滤
        results = []
        for row in candidates:
            fact_id = row["id"]
            freshness = self.compute_freshness_score(fact_id)

            if freshness >= min_freshness:
                result = {
                    "id": fact_id,
                    "sub": row["sub"],
                    "pred": row["pred"],
                    "obj": row["obj"],
                    "metadata": row["metadata"],
                    "timestamp": row["timestamp"],
                    "importance": row["importance"],
                    "freshness_score": round(freshness, 3),
                }
                results.append(result)

                if len(results) >= limit:
                    break

        # 按新鲜度排序
        results.sort(key=lambda x: x["freshness_score"], reverse=True)
        return results

    # ==========================================================================
    # Phase 3: CRDT Distributed Sync (分布式CRDT知识同步)
    # ==========================================================================

    def generate_sync_snapshot(
        self, since_timestamp: float | None = None
    ) -> dict[str, Any]:
        """
        生成知识同步快照, 用于分布式节点间同步

        Args:
            since_timestamp: 只包含此时间戳之后更新的事实 (可选)

        Returns:
            dict: 包含 facts, snapshot_metadata, node_info 的同步快照
        """
        with self._storage.execute("SELECT 1").connection as conn:
            if since_timestamp:
                cursor = conn.execute(
                    """SELECT id, sub, pred, obj, metadata, vector_clock,
                              lamport_clock, source_node_id, importance, timestamp
                       FROM fact_triples
                       WHERE timestamp >= ?
                       ORDER BY timestamp ASC""",
                    (since_timestamp,)
                )
            else:
                cursor = conn.execute(
                    """SELECT id, sub, pred, obj, metadata, vector_clock,
                              lamport_clock, source_node_id, importance, timestamp
                       FROM fact_triples
                       ORDER BY timestamp ASC"""
                )

            facts = [dict(row) for row in cursor.fetchall()]

        # 生成快照元数据
        snapshot_metadata = {
            "snapshot_id": str(uuid.uuid4()),
            "generated_at": time.time(),
            "node_id": os.environ.get("BOS_NODE_ID", "local"),
            "fact_count": len(facts),
            "since_timestamp": since_timestamp,
        }

        return {
            "snapshot_metadata": snapshot_metadata,
            "facts": facts,
        }

    def merge_remote_snapshot(
        self, remote_snapshot: dict[str, Any]
    ) -> dict[str, Any]:
        """
        合并远程知识快照, 使用 CRDT 冲突解决机制

        Args:
            remote_snapshot: 远程快照 (来自 generate_sync_snapshot)

        Returns:
            dict: 包含 applied_count, conflict_count, skipped_count 的合并统计
        """
        metadata = remote_snapshot.get("snapshot_metadata", {})
        remote_facts = remote_snapshot.get("facts", [])
        remote_node_id = metadata.get("node_id", "remote")

        # 准备批量同步的事实
        facts_to_sync = []
        for fact in remote_facts:
            facts_to_sync.append((
                fact["sub"],
                fact["pred"],
                fact["obj"],
                {
                    "vector_clock": fact.get("vector_clock", "{}"),
                    "lamport_clock": fact.get("lamport_clock", 0),
                    "source_node_id": fact.get("source_node_id", remote_node_id),
                    "importance": fact.get("importance", 1.0),
                    # 不包含 metadata, 由 add_facts 处理
                }
            ))

        # 使用现有的 add_facts 方法进行同步 (标记为远程同步)
        try:
            merged_ids = self.add_facts(facts_to_sync, _remote_sync=True)

            # 记录同步日志
            sync_log_id = str(uuid.uuid4())
            _log.info(
                f"[FactGraph] Merged remote snapshot from {remote_node_id}: "
                f"{len(merged_ids)} facts processed"
            )

            # [TRK-015] Invalidate all fact cache after vector clock merge (substring match)
            self._edge_cache.invalidate_pattern("fact:")

            return {
                "sync_id": sync_log_id,
                "applied_count": len(merged_ids),
                "conflict_count": 0,  # CRDT 自动解决冲突
                "skipped_count": 0,
                "source_node": remote_node_id,
            }

        except Exception as e:  # noqa: BLE001
            _log.error(f"[FactGraph] Remote snapshot merge failed: {e}")
            return {
                "sync_id": str(uuid.uuid4()),
                "applied_count": 0,
                "conflict_count": 0,
                "skipped_count": len(remote_facts),
                "error": str(e),
            }

    def get_sync_conflicts(
        self, limit: int = 100
    ) -> list[dict[str, Any]]:
        """
        获取同步冲突日志 (用于调试和监控)

        Args:
            limit: 最大返回数量

        Returns:
            list: 冲突记录列表
        """
        # 当前实现中, CRDT 自动解决冲突, 此方法为扩展预留
        # 未来可以添加冲突日志表来记录无法自动解决的冲突
        return []

    def get_sync_status(self) -> dict[str, Any]:
        """
        获取当前同步状态

        Returns:
            dict: 包含节点信息、统计数据的同步状态
        """
        with self._storage.execute("SELECT 1").connection as conn:
            # 获取事实统计
            cursor = conn.execute(
                """SELECT
                    COUNT(*) as total_facts,
                    COUNT(DISTINCT source_node_id) as node_count,
                    MIN(timestamp) as oldest_timestamp,
                    MAX(timestamp) as newest_timestamp
                   FROM fact_triples"""
            )
            stats = cursor.fetchone()

            # 获取各节点的贡献统计
            cursor = conn.execute(
                """SELECT source_node_id, COUNT(*) as fact_count
                   FROM fact_triples
                   GROUP BY source_node_id
                   ORDER BY fact_count DESC"""
            )
            node_contributions = [
                {"node_id": row["source_node_id"], "fact_count": row["fact_count"]}
                for row in cursor.fetchall()
            ]

        return {
            "current_node": os.environ.get("BOS_NODE_ID", "local"),
            "total_facts": stats["total_facts"],
            "contributing_nodes": stats["node_count"],
            "oldest_fact_timestamp": stats["oldest_timestamp"],
            "newest_fact_timestamp": stats["newest_timestamp"],
            "node_contributions": node_contributions,
        }

    def get_cache_stats(self) -> dict[str, Any]:
        """
        [TRK-015] 获取边缘缓存统计信息

        Returns:
            dict: 包含缓存命中率、大小等指标的字典
        """
        return self._edge_cache.get_stats()

    def validate_internal_state(self) -> bool:
        """检查数据库连接性"""
        try:
            with self._storage.execute("SELECT 1").connection as conn:
                conn.execute("SELECT 1")
            return True
        except sqlite3.Error:
            return False


_fact_graph_singleton = None
_fact_graph_overrides = {}


def get_fact_graph() -> FactGraph:
    """获取全域事实图谱单例"""
    global _fact_graph_singleton
    if _fact_graph_singleton is None:
        _fact_graph_singleton = FactGraph(**_fact_graph_overrides)
    return _fact_graph_singleton


# [PB-5] Aliases for backward compatibility (Phase 4 Cleanup)
get_graph = get_fact_graph


def reset_graph():
    """Reset the global singleton (mainly for tests)."""
    global _fact_graph_singleton
    _fact_graph_singleton = None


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
