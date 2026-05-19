from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Memory/AGENTS.md
Layer: L3
Domain: D-Memory
Summary: "Triple store — fact insertion, CRDT-aware merge, artifact/experience recording."
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Triple Store ≡ Module
# 内涵 ≝ {Triple, Store}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, TripleStore)}
# 功能 ⊢ {Triple_Store, Init_Triple, Validate_Store}
# =============================================================================



import asyncio
import collections
import functools
import hashlib
import importlib
import inspect
import json
import logging
import os
import re
import uuid
from typing import Any

from .crdt_engine import merge_clocks, parse_vector_clock, should_apply_update
from .storage_dal import SQLiteError

_log = logging.getLogger(__name__)


# Bounded in-memory caches — keyed by fact_id to avoid unbounded growth
_VC_CACHE: collections.OrderedDict[str, dict] = collections.OrderedDict()
_MAX_VC_CACHE_SIZE = 4096
_EDGE_CACHE: collections.OrderedDict[str, object] = collections.OrderedDict()
_MAX_EDGE_CACHE_SIZE = 4096


@functools.lru_cache(maxsize=1024)
def _json_loads_cached(s: str) -> dict:
    return json.loads(s)


def sanitize_fts5_query(text: str) -> str:
    """
    Sanitize user input before using it in an FTS5 MATCH clause.

    Preserves content inside double-quoted strings (which are safe in FTS5).
    Removes or neutralises dangerous FTS5 operators outside quoted strings:
    NEAR/, NOT, AND, OR, column: prefixes, and wildcard suffixes.

    Returns a string safe to embed in a prepared-statement parameter for FTS5.
    """
    if not text:
        return ""

    result: list[str] = []
    i = 0
    n = len(text)

    while i < n:
        if text[i] == '"':
            # Preserve quoted strings verbatim (FTS5 treats them as phrases)
            result.append('"')
            i += 1
            while i < n:
                if text[i] == '"' and (i + 1 >= n or text[i + 1] == '"'):
                    # Escaped quote or end of quoted region
                    if text[i] == '"' and i + 1 < n and text[i + 1] == '"':
                        result.append('""')
                        i += 2
                    else:
                        result.append('"')
                        i += 1
                        break
                else:
                    result.append(text[i])
                    i += 1
        elif text[i] in (" ", "\t", "\n"):
            result.append(text[i])
            i += 1
        elif re.match(r"^\w$", text[i], re.ASCII):
            # Allow alphanumeric characters
            result.append(text[i])
            i += 1
        elif text[i] in ("-", "_", ":", ".", "@", "#", "+"):
            # Allow safe punctuation (including wildcards *, ? treated as literals by FTS5)
            result.append(text[i])
            i += 1
        elif text[i] == "*":
            # Allow * (FTS5 prefix wildcard when at end of term)
            result.append(text[i])
            i += 1
        else:
            # Drop all other characters (FTS5 operators: AND, OR, NOT, NEAR/, etc.)
            i += 1

    return "".join(result).strip()
    return json.loads(s)


def _load_reputation_ledger() -> object | None:
    """Load reputation ledger with EventBus fallback."""
    # First try EventBus-based approach
    try:
        from nucleus.Z_Microkernel.organs.event_bus import get_event_bus

        get_event_bus()
        _log.debug("[FactGraph] EventBus available for reputation events")
        return _EventBusReputationProxy()
    except (ImportError, ModuleNotFoundError, AttributeError, OSError):
        pass

    # Fallback to direct import
    try:
        module = importlib.import_module("organs.D_Economy.organs.reputation_ledger")
    except (ImportError, ModuleNotFoundError, AttributeError) as exc:
        _log.debug("[FactGraph] ReputationLedger unavailable: %s", exc)
        return None

    ledger_cls = getattr(module, "ReputationLedger", None)
    if ledger_cls is None:
        _log.debug("[FactGraph] ReputationLedger unavailable: missing symbol")
        return None

    try:
        return ledger_cls()
    except (TypeError, ValueError, OSError, RuntimeError) as exc:
        _log.debug("[FactGraph] ReputationLedger unavailable: %s", exc)
        return None


class _EventBusReputationProxy:
    """EventBus-based proxy for reputation ledger operations."""

    def __init__(self) -> None:
        self._direct_ledger: object | None = None

    def _get_direct_ledger(self) -> object | None:
        if self._direct_ledger is not None:
            return self._direct_ledger

        try:
            module = importlib.import_module("organs.D_Economy.organs.reputation_ledger")
            ledger_cls = getattr(module, "ReputationLedger", None)
            if ledger_cls is None:
                return None
            self._direct_ledger = ledger_cls()
        except (ImportError, ModuleNotFoundError, AttributeError, OSError, RuntimeError):
            return None

        return self._direct_ledger

    def record_fact_importance(self, sub: str, pred: str, obj: str, importance: float) -> None:
        """Emit event for fact importance tracking."""
        try:
            from nucleus.Z_Microkernel.organs.event_bus import BosEvent, EventType, get_event_bus
            event = BosEvent(
                event_type=EventType.METRIC_RECORDED,
                source="triple_store",
                target="economy",
                payload={
                    "type": "fact_importance",
                    "sub": sub,
                    "pred": pred,
                    "obj": obj,
                    "importance": importance,
                },
            )
            get_event_bus().publish_sync(event)
        except (
            AttributeError,
            ImportError,
            ModuleNotFoundError,
            OSError,
            RuntimeError,
            TypeError,
            ValueError,
        ):
            pass  # Best-effort

    def get_reputation(self, node_id: str | None) -> float:
        """Return a reputation score compatible with ReputationLedger."""
        if not node_id:
            return 0.5

        ledger = self._get_direct_ledger()
        if ledger is None:
            return 0.5

        try:
            return float(ledger.get_reputation(node_id))
        except (AttributeError, TypeError, ValueError, OSError, RuntimeError):
            return 0.5

    def __bool__(self) -> bool:
        return True


def _load_router() -> object | None:
    try:
        module = importlib.import_module("nucleus.Z_Microkernel.organs.uri_router")
    except (ImportError, ModuleNotFoundError, AttributeError) as exc:
        _log.debug("[FactGraph] Router unavailable: %s", exc)
        return None

    router = getattr(module, "Router", None)
    if router is None:
        _log.debug("[FactGraph] Router unavailable: missing symbol")
        return None
    return router


class TripleStore:
    """SQLite-backed triple storage with CRDT-aware merge logic."""

    def __init__(
        self,
        storage: object,
        vc_cache: dict[str, dict] | None = None,
        edge_cache: object | None = None,
        loop: asyncio.AbstractEventLoop | None = None,
    ) -> None:
        self._storage = storage
        self._vc_cache = vc_cache if vc_cache is not None else _VC_CACHE
        self._edge_cache = edge_cache
        self._loop = loop
        self._init_db()

    # ── Bounded in-process caches (evict oldest when full) ──────────────────

    def _get_vc(self, key: str) -> dict | None:
        """LRU-style get from bounded _VC_CACHE."""
        cache = self._vc_cache
        val = cache.get(key)
        if val is not None and isinstance(cache, collections.OrderedDict):
            # Move to end (most-recently-used) to aid eviction
            collections.OrderedDict.move_to_end(cache, key)
        return val

    def _set_vc(self, key: str, val: dict) -> None:
        """Bounded set: evict oldest 10% entries when at capacity."""
        cache = self._vc_cache
        if isinstance(cache, collections.OrderedDict) and len(cache) >= _MAX_VC_CACHE_SIZE:
            evict = _MAX_VC_CACHE_SIZE // 10
            for _ in range(evict):
                cache.pop(next(iter(cache)))
        cache[key] = val

    def _invalidate_edge(self, pattern: str) -> None:
        """Bounded edge-cache invalidation."""
        if self._edge_cache is not None and hasattr(self._edge_cache, "invalidate_pattern"):
            self._edge_cache.invalidate_pattern(pattern)
            return

        if len(_EDGE_CACHE) >= _MAX_EDGE_CACHE_SIZE:
            evict = _MAX_EDGE_CACHE_SIZE // 10
            for _ in range(evict):
                _EDGE_CACHE.pop(next(iter(_EDGE_CACHE)))
        # Invalidate keys matching pattern (prefix match)
        for k in list(_EDGE_CACHE.keys()):
            if k.startswith(pattern):
                del _EDGE_CACHE[k]

    def _init_db(self) -> None:
        """初始化三元组存储表 (PB-5: 增加生命周期元数据与平滑迁移)"""
        schema = """
        CREATE TABLE IF NOT EXISTS fact_triples (
            id TEXT PRIMARY KEY, sub TEXT NOT NULL, pred TEXT NOT NULL, obj TEXT NOT NULL,
            metadata TEXT, timestamp REAL DEFAULT (unixepoch('now', 'subsec')),
            importance REAL DEFAULT 1.0, access_count INTEGER DEFAULT 0,
            vector_clock TEXT, lamport_clock INTEGER DEFAULT 0, source_node_id TEXT,
            UNIQUE(sub, pred, obj) ON CONFLICT REPLACE);
        CREATE TABLE IF NOT EXISTS fact_embeddings (
            fact_id TEXT PRIMARY KEY, embedding BLOB NOT NULL,
            FOREIGN KEY(fact_id) REFERENCES fact_triples(id) ON DELETE CASCADE);
        CREATE INDEX IF NOT EXISTS idx_sub ON fact_triples(sub);
        CREATE INDEX IF NOT EXISTS idx_pred ON fact_triples(pred);
        CREATE INDEX IF NOT EXISTS idx_obj ON fact_triples(obj);
        """
        with self._storage.execute("SELECT 1").connection as conn:
            conn.executescript(schema)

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

            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_lifecycle ON fact_triples(importance, timestamp)"
            )

            # [PERF] Add composite indexes for common query patterns
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_sub_pred ON fact_triples(sub, pred)"
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_pred_obj ON fact_triples(pred, obj)"
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_timestamp_desc ON fact_triples(timestamp DESC)"
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_source_node ON fact_triples(source_node_id)"
            )

            # [PERF] Enable FTS5 full-text search for keyword queries
            self._enable_fts5_search(conn)

            conn.commit()

    def add_fact(self, sub: str, pred: str, obj: str, metadata: dict[str, Any] = None) -> str:
        """添加一条事实三元组"""
        return self.add_facts([(sub, pred, obj, metadata)])[0]

    def add_facts(
        self,
        facts: list[tuple[str, str, str, dict[str, Any] | None]],
        _remote_sync: bool = False,
    ) -> list[str]:
        """[PB-5/RFC-015] Batch insert/merge facts with CRDT conflict resolution."""
        ids: list[str] = []
        sync_payload: list[dict] = []

        reputation_ledger = _load_reputation_ledger()

        with self._storage.execute("SELECT 1").connection as conn:
            conn.execute("BEGIN TRANSACTION")
            try:
                for sub, pred, obj, metadata in facts:
                    cursor = conn.execute(
                        "SELECT id, importance, lamport_clock, source_node_id, vector_clock "
                        "FROM fact_triples WHERE sub=? AND pred=? AND obj=?",
                        (sub, pred, obj),
                    )
                    existing = cursor.fetchone()

                    m = metadata or {}
                    in_importance = float(m.get("importance", 1.0))
                    in_vc = parse_vector_clock(m.get("vector_clock"), _json_loads_cached)

                    if _remote_sync:
                        in_lamport = int(m.get("lamport_clock", 0))
                        in_node_id = m.get("source_node_id", "remote")
                    else:
                        in_lamport = (existing["lamport_clock"] or 0) + 1 if existing else 1
                        in_node_id = os.environ.get("BOS_NODE_ID", "local")
                        in_vc[in_node_id] = in_vc.get(in_node_id, 0) + 1

                    if existing:
                        fact_id = existing["id"]
                        ex_vc = self._get_vc(fact_id)
                        if ex_vc is None:
                            try:
                                ex_vc = json.loads(existing["vector_clock"] or "{}")
                                self._set_vc(fact_id, ex_vc)
                            except json.JSONDecodeError:
                                ex_vc = {}

                        apply_update = should_apply_update(
                            in_vc,
                            ex_vc,
                            in_lamport,
                            existing["lamport_clock"],
                            in_importance,
                            existing["importance"],
                            in_node_id,
                            existing["source_node_id"],
                            reputation_ledger,
                        )

                        merged_vc = merge_clocks(in_vc, ex_vc)
                        final_vc = ex_vc
                        if apply_update:
                            final_vc = merged_vc
                            self._set_vc(fact_id, final_vc)
                            vc_str = json.dumps(final_vc)
                            meta_str = json.dumps(metadata) if metadata else "{}"
                            conn.execute(
                                "UPDATE fact_triples SET metadata=?, vector_clock=?, "
                                "lamport_clock=?, source_node_id=?, importance=? WHERE id=?",
                                (meta_str, vc_str, in_lamport, in_node_id, in_importance, fact_id),
                            )
                        elif merged_vc != ex_vc:
                            final_vc = merged_vc
                            self._set_vc(fact_id, final_vc)
                            conn.execute(
                                "UPDATE fact_triples SET vector_clock=? WHERE id=?",
                                (json.dumps(final_vc), fact_id),
                            )
                        ids.append(fact_id)
                    else:
                        fact_id = str(uuid.uuid4())
                        vc_str = json.dumps(in_vc)
                        meta_str = json.dumps(metadata) if metadata else "{}"
                        conn.execute(
                            "INSERT INTO fact_triples "
                            "(id, sub, pred, obj, metadata, vector_clock, lamport_clock, source_node_id, importance) "
                            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                            (
                                fact_id,
                                sub,
                                pred,
                                obj,
                                meta_str,
                                vc_str,
                                in_lamport or 1,
                                in_node_id,
                                in_importance,
                            ),
                        )
                        ids.append(fact_id)
                        self._set_vc(fact_id, in_vc)
                        final_vc = in_vc

                    if not _remote_sync:
                        sync_payload.append(
                            {
                                "sub": sub,
                                "pred": pred,
                                "obj": obj,
                                "metadata": metadata,
                                "vector_clock": json.dumps(final_vc),
                                "lamport_clock": in_lamport or 1,
                                "source_node_id": in_node_id,
                                "importance": in_importance,
                            }
                        )
                conn.commit()
            except (SQLiteError, TypeError, ValueError, OSError) as e:
                conn.rollback()
                _log.error("[FactGraph] Batch insert/merge failed: %s", e)
                raise

        if ids:
            try:
                loop = self._loop or asyncio.get_running_loop()
                loop.run_in_executor(None, self._update_embeddings_background, ids)
            except (RuntimeError, AttributeError, OSError):
                pass

        if sync_payload:
            router = _load_router()
            if router is not None:
                try:
                    loop = self._loop or asyncio.get_running_loop()
                    _log.info(
                        "[FactGraph] scheduling stimulated sync for %d facts", len(sync_payload)
                    )
                    result = router.call("bos://gateway/p2p/broadcast", {"facts": sync_payload})
                    if inspect.isawaitable(result):
                        asyncio.run_coroutine_threadsafe(result, loop)
                    else:
                        loop.call_soon_threadsafe(lambda: result)
                except (RuntimeError, AttributeError, OSError) as exc:
                    _log.debug("[FactGraph] Failed to schedule broadcast: %s", exc)

        if self._edge_cache is not None and hasattr(self._edge_cache, "invalidate_all"):
            self._edge_cache.invalidate_all()
        else:
            for sub, pred, _obj, _metadata in facts:
                self._invalidate_edge(f"fact:{sub}:{pred}:")

        return ids

    def create_index(self, column: str) -> bool:
        """[PB-5] Dynamic index creation."""
        if column not in ["sub", "pred", "obj", "importance", "timestamp", "access_count"]:
            _log.warning("[FactGraph] Invalid column for indexing: %s", column)
            return False
        index_name = f"idx_dynamic_{column}"
        try:
            with self._storage.execute("SELECT 1").connection as conn:
                conn.execute(f"CREATE INDEX IF NOT EXISTS {index_name} ON fact_triples({column})")
                conn.commit()
            _log.info("✅ [FactGraph] Dynamic index created: %s", index_name)
            return True
        except SQLiteError as e:
            _log.error("[FactGraph] Failed to create dynamic index: %s", e)
            return False

    def record_artifact(
        self, task_id: str, name: str, content: object, worker_id: str = "unknown"
    ) -> str:
        """记录任务产出的制品元数据。"""
        art_id = f"ART-{uuid.uuid4().hex[:8]}"
        metadata = {
            "id": art_id,
            "name": name,
            "type": "artifact",
            "worker": worker_id,
            "size": len(str(content)),
            "content_sample": str(content)[:100],
            name: True,
        }
        self.add_fact(task_id, "produces", art_id, metadata)
        self.add_fact(art_id, "is", str(content), metadata)
        return art_id

    def record_experience(
        self, worker_id: str, task_id: str, experience: str, tags: list[str] = None
    ) -> str:
        """将执行经验存入事实图。"""
        exp_hash = hashlib.md5(experience.encode()).hexdigest()[:8]
        exp_id = f"EXP-{exp_hash}"
        metadata: dict[str, Any] = {
            "id": exp_id,
            "type": "experience",
            "task": task_id,
            "tags": tags or [],
            "raw_experience": experience,
        }
        if tags:
            for tag in tags:
                metadata[tag] = True
        self.add_fact(worker_id, "learned", exp_id, metadata)
        self.add_fact(exp_id, "description", experience, metadata)
        return exp_id

    def record_error(self, task_id: str, error_msg: str, worker_id: str = "unknown") -> str:
        """记录任务执行中的错误事实。"""
        err_id = f"ERR-{uuid.uuid4().hex[:8]}"
        metadata = {"type": "error", "worker": worker_id, "message": error_msg}
        self.add_fact(task_id, "failed_with", err_id, metadata)
        return err_id

    def record_access(self, fact_id: str) -> None:
        """更新事实的访问计数。"""
        with self._storage.execute("SELECT 1").connection as conn:
            conn.execute(
                "UPDATE fact_triples SET access_count = access_count + 1 WHERE id = ?", (fact_id,)
            )
            conn.commit()

    def delete(
        self, sub: str | None = None, pred: str | None = None, obj: str | None = None
    ) -> int:
        """Delete fact triples matching the provided pattern and return the row count."""
        conditions: list[str] = []
        params: list[str] = []
        if sub:
            conditions.append("sub = ?")
            params.append(sub)
        if pred:
            conditions.append("pred = ?")
            params.append(pred)
        if obj:
            conditions.append("obj = ?")
            params.append(obj)

        if not conditions:
            raise ValueError("FactGraph.delete requires at least one of sub, pred, or obj")

        where_clause = " WHERE " + " AND ".join(conditions)
        with self._storage.execute("SELECT 1").connection as conn:
            cursor = conn.execute(f"DELETE FROM fact_triples{where_clause}", tuple(params))
            conn.commit()

        if self._edge_cache is not None and hasattr(self._edge_cache, "invalidate_all"):
            self._edge_cache.invalidate_all()
        else:
            self._invalidate_edge("fact:")

        return int(cursor.rowcount or 0)

    def _update_embeddings_background(self, fact_ids: list[str]) -> None:
        """后台更新事实的向量嵌入。"""
        try:
            from .embedding_engine import EmbeddingEngine

            engine = EmbeddingEngine()
            open_connection = getattr(self._storage, "open_connection", None)
            if not callable(open_connection):
                _log.debug(
                    "[FactGraph] Background embedding update skipped: storage has no open_connection"
                )
                return

            with open_connection() as conn:
                for fid in fact_ids:
                    row = conn.execute(
                        "SELECT sub, pred, obj FROM fact_triples WHERE id=?", (fid,)
                    ).fetchone()
                    if row:
                        text = f"{row['sub']} {row['pred']} {row['obj']}"
                        vector = engine.get_embedding(text)
                        if vector is not None:
                            conn.execute(
                                "INSERT OR REPLACE INTO fact_embeddings (fact_id, embedding) VALUES (?, ?)",
                                (fid, vector.astype("float32").tobytes()),
                            )
        except (
            ImportError,
            AttributeError,
            LookupError,
            OSError,
            RuntimeError,
            TypeError,
            ValueError,
            SQLiteError,
        ) as e:
            _log.debug("[FactGraph] Background embedding update failed: %s", e)

    def validate_internal_state(self) -> bool:
        """检查数据库连接性"""
        try:
            with self._storage.execute("SELECT 1").connection as conn:
                conn.execute("SELECT 1")
            return True
        except SQLiteError:
            return False

    def _enable_fts5_search(self, conn: object) -> None:
        """
        [PERF] 启用 FTS5 全文搜索表

        创建虚拟表和触发器，支持高效的全文搜索

        注意：fact_triples.id 是 TEXT (UUID)，不能直接用作 FTS5 的 rowid
        因此我们在 FTS 表中额外存储 id 列用于关联
        """
        try:
            cursor = conn.execute(
                "SELECT 1 FROM sqlite_master WHERE type='table' AND name='fact_triples_fts' LIMIT 1"
            )
            fts_exists = cursor.fetchone() is not None

            if not fts_exists:
                # 创建 FTS5 虚拟表（不使用 content_rowid，因为 id 是 TEXT）
                # 我们直接在 FTS 表中存储 id 列
                conn.execute("""
                    CREATE VIRTUAL TABLE fact_triples_fts USING fts5(
                        id, sub, pred, obj
                    )
                """)

            # 历史 trigger 使用 FTS special delete，会导致 UPDATE 触发 SQL logic error。
            # 无论是新库还是旧库，这里都统一重建 trigger 并刷新 FTS 内容。
            conn.execute("DROP TRIGGER IF EXISTS fact_triples_fts_ins")
            conn.execute("DROP TRIGGER IF EXISTS fact_triples_fts_del")
            conn.execute("DROP TRIGGER IF EXISTS fact_triples_fts_upd")

            # 创建触发器同步数据
            conn.execute("""
                CREATE TRIGGER fact_triples_fts_ins AFTER INSERT ON fact_triples BEGIN
                    INSERT INTO fact_triples_fts(id, sub, pred, obj)
                    VALUES (NEW.id, NEW.sub, NEW.pred, NEW.obj);
                END
            """)

            conn.execute("""
                CREATE TRIGGER fact_triples_fts_del AFTER DELETE ON fact_triples BEGIN
                    DELETE FROM fact_triples_fts WHERE id = OLD.id;
                END
            """)

            conn.execute("""
                CREATE TRIGGER fact_triples_fts_upd AFTER UPDATE ON fact_triples BEGIN
                    DELETE FROM fact_triples_fts WHERE id = OLD.id;
                    INSERT INTO fact_triples_fts(id, sub, pred, obj)
                    VALUES (NEW.id, NEW.sub, NEW.pred, NEW.obj);
                END
            """)

            # 为现有数据重建 FTS 索引，确保旧库从坏 trigger 迁移后立即一致。
            conn.execute("DELETE FROM fact_triples_fts")
            conn.execute("""
                INSERT INTO fact_triples_fts(id, sub, pred, obj)
                SELECT id, sub, pred, obj FROM fact_triples
            """)

            _log.info("✅ [FactGraph] FTS5 full-text search enabled")
        except SQLiteError as e:
            _log.warning(f"⚠️ [FactGraph] FTS5 setup failed: {e}")

    def fts_search(self, query_text: str, limit: int = 100) -> list[dict[str, Any]]:
        """
        [PERF] 使用 FTS5 进行全文搜索

        Args:
            query_text: 搜索文本（支持 FTS5 语法）
            limit: 结果数量限制

        Returns:
            匹配的三元组列表
        """
        try:
            safe_query = sanitize_fts5_query(query_text)
            if not safe_query:
                return []
            with self._storage.execute("SELECT 1").connection as conn:
                sql = """
                    SELECT ft.id, ft.sub, ft.pred, ft.obj, ft.metadata,
                           ft.timestamp, ft.importance, ft.source_node_id,
                           bm25(fact_triples_fts) AS search_rank
                    FROM fact_triples_fts
                    JOIN fact_triples ft ON fact_triples_fts.id = ft.id
                    WHERE fact_triples_fts MATCH ?
                    ORDER BY search_rank DESC
                    LIMIT ?
                """
                cursor = conn.execute(sql, (safe_query, limit))
                return [dict(row) for row in cursor.fetchall()]
        except SQLiteError as e:
            _log.warning(f"[FactGraph] FTS search failed: {e}")
            return []
