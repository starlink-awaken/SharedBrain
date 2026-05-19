from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Numpy Vector Store ≡ Module
# 内涵 ≝ {Numpy, Vector, Store}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, NumpyVectorStore)}
# 功能 ⊢ {Numpy_Vector, Vector_Store, Store_Init}
# =============================================================================

# ---
# domain: D-Memory
# layer: organ
# status: active
# ---

import hashlib
import json
import logging
import threading
import time
from collections.abc import Iterator
from dataclasses import dataclass, field

import numpy as np

from organs.D_Memory.organs.storage_dal import SQLiteOperationalError, SQLiteRelationalProvider

_log = logging.getLogger(__name__)


@dataclass
class VectorEntry:
    """A single vector entry with metadata."""

    entry_id: str
    vector: np.ndarray
    metadata: dict = field(default_factory=dict)
    text: str = ""
    created_at: float = field(default_factory=time.time)


class NumpyVectorStore:
    """Thread-safe vector store using real numpy cosine-similarity operations.

    Supports optional SQLite persistence (WAL mode) and deterministic
    hash-based text-to-vector conversion so no external embedding model
    is required.
    """

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------

    def __init__(self, dimension: int = 128, db_path: str | None = None) -> None:
        self.dimension = dimension
        self.db_path = db_path
        self._vectors: dict[str, VectorEntry] = {}
        self._lock = threading.Lock()
        self._provider: SQLiteRelationalProvider | None = None

        if db_path is not None:
            self._provider = SQLiteRelationalProvider(db_path)
            self.load(db_path)

    # ------------------------------------------------------------------
    # Text → Vector (deterministic, hash-based)
    # ------------------------------------------------------------------

    def text_to_vector(self, text: str) -> np.ndarray:
        """Deterministic hash-based embedding.

        SHA-256 of *text* is expanded to fill *dimension* uint8 values,
        mapped to [-1, 1] floats, then L2-normalised to a unit vector.
        """
        digest = hashlib.sha256(text.encode("utf-8")).digest()  # 32 bytes

        # Expand hash to cover the full dimension (1 byte per dimension slot)
        repeated = digest
        while len(repeated) < self.dimension:
            repeated += hashlib.sha256(repeated).digest()
        raw_bytes = repeated[: self.dimension]

        # Interpret as uint8 → float32 in [-1, 1]
        vec = np.frombuffer(raw_bytes, dtype=np.uint8).astype(np.float32)
        vec = (vec / 127.5) - 1.0  # map [0, 255] → [-1, 1]

        norm = np.linalg.norm(vec)
        if norm > 0:
            vec = vec / norm
        return vec

    # ------------------------------------------------------------------
    # CRUD
    # ------------------------------------------------------------------

    def add(
        self,
        entry_id: str,
        vector: np.ndarray,
        metadata: dict | None = None,
        text: str = "",
    ) -> None:
        if vector.shape != (self.dimension,):
            msg = f"Expected vector of dimension {self.dimension}, got {vector.shape}"
            raise ValueError(msg)

        entry = VectorEntry(
            entry_id=entry_id,
            vector=vector,
            metadata=metadata or {},
            text=text,
        )
        with self._lock:
            self._vectors[entry_id] = entry
            if self.db_path is not None:
                self._persist_entry(entry)

    def add_text(
        self,
        entry_id: str,
        text: str,
        metadata: dict | None = None,
    ) -> np.ndarray:
        vec = self.text_to_vector(text)
        self.add(entry_id, vec, metadata=metadata, text=text)
        return vec

    def get(self, entry_id: str) -> VectorEntry | None:
        return self._vectors.get(entry_id)

    def stream_entries(self, batch_size: int = 1000) -> Iterator[VectorEntry]:
        """[RFC-030] 内存安全的流式游标迭代器。"""
        if self.db_path is not None:
            # 如果有持久化层，直接从 SQLite 流式读取，避免加载到 _vectors 内存
            import os

            if not os.path.exists(self.db_path):
                return

            # DAL does not expose fetchmany; use raw connection for streaming efficiency.
            assert self._provider is not None
            self._provider.connect()
            try:
                cursor = self._provider._conn.cursor()  # type: ignore[union-attr]
                cursor.execute("SELECT entry_id, vector, metadata, text, created_at FROM vectors")
                while True:
                    rows = cursor.fetchmany(batch_size)
                    if not rows:
                        break
                    for entry_id, vec_blob, meta_json, text, created_at in rows:
                        vec = np.frombuffer(vec_blob, dtype=np.float32).copy()
                        yield VectorEntry(
                            entry_id=entry_id,
                            vector=vec,
                            metadata=json.loads(meta_json),
                            text=text,
                            created_at=created_at,
                        )
            except SQLiteOperationalError:
                pass
        else:
            # 仅内存模式：按批次 yield
            entries = list(self._vectors.values())
            for i in range(0, len(entries), batch_size):
                yield from entries[i : i + batch_size]

    def remove(self, entry_id: str) -> bool:
        with self._lock:
            if entry_id not in self._vectors:
                return False
            del self._vectors[entry_id]
            if self.db_path is not None:
                self._delete_entry(entry_id)
            return True

    def update(
        self,
        entry_id: str,
        vector: np.ndarray | None = None,
        metadata: dict | None = None,
    ) -> bool:
        with self._lock:
            entry = self._vectors.get(entry_id)
            if entry is None:
                return False
            if vector is not None:
                if vector.shape != (self.dimension,):
                    msg = f"Expected vector of dimension {self.dimension}, got {vector.shape}"
                    raise ValueError(msg)
                entry.vector = vector
            if metadata is not None:
                entry.metadata = metadata
            if self.db_path is not None:
                self._persist_entry(entry)
            return True

    def count(self) -> int:
        return len(self._vectors)

    def clear(self) -> None:
        with self._lock:
            self._vectors.clear()
            if self.db_path is not None:
                self._clear_table()

    # ------------------------------------------------------------------
    # Search
    # ------------------------------------------------------------------

    def search(
        self,
        query_vector: np.ndarray,
        top_k: int = 5,
        min_similarity: float = 0.0,
    ) -> list[tuple[str, float, dict]]:
        if not self._vectors:
            return []

        ids = list(self._vectors.keys())
        matrix = np.vstack([self._vectors[eid].vector for eid in ids])

        norms = np.linalg.norm(matrix, axis=1)
        query_norm = np.linalg.norm(query_vector)
        similarities = np.dot(matrix, query_vector) / (norms * query_norm + 1e-10)

        results: list[tuple[str, float, dict]] = []
        for idx in np.argsort(similarities)[::-1]:
            sim = float(similarities[idx])
            if sim < min_similarity:
                break
            eid = ids[idx]
            results.append((eid, sim, self._vectors[eid].metadata))
            if len(results) >= top_k:
                break
        return results

    def search_text(
        self,
        query_text: str,
        top_k: int = 5,
        min_similarity: float = 0.0,
    ) -> list[tuple[str, float, dict]]:
        return self.search(
            self.text_to_vector(query_text), top_k=top_k, min_similarity=min_similarity
        )

    def batch_search(
        self,
        query_vectors: list[np.ndarray],
        top_k: int = 5,
    ) -> list[list[tuple[str, float, dict]]]:
        if not self._vectors:
            return [[] for _ in query_vectors]

        ids = list(self._vectors.keys())
        matrix = np.vstack([self._vectors[eid].vector for eid in ids])
        norms = np.linalg.norm(matrix, axis=1)

        all_results: list[list[tuple[str, float, dict]]] = []
        for qv in query_vectors:
            q_norm = np.linalg.norm(qv)
            sims = np.dot(matrix, qv) / (norms * q_norm + 1e-10)
            ranked = np.argsort(sims)[::-1][:top_k]
            all_results.append(
                [(ids[i], float(sims[i]), self._vectors[ids[i]].metadata) for i in ranked]
            )
        return all_results

    # ------------------------------------------------------------------
    # Persistence helpers
    # ------------------------------------------------------------------

    def save(self, db_path: str) -> None:
        provider = SQLiteRelationalProvider(db_path)
        provider.execute("PRAGMA journal_mode=WAL")
        provider.execute(
            "CREATE TABLE IF NOT EXISTS vectors ("
            "  entry_id TEXT PRIMARY KEY,"
            "  vector BLOB NOT NULL,"
            "  metadata TEXT NOT NULL,"
            "  text TEXT NOT NULL,"
            "  created_at REAL NOT NULL"
            ")"
        )
        provider.execute("DELETE FROM vectors")
        for entry in self._vectors.values():
            provider.execute_write(
                "INSERT INTO vectors (entry_id, vector, metadata, text, created_at) "
                "VALUES (?, ?, ?, ?, ?)",
                (
                    entry.entry_id,
                    entry.vector.astype(np.float32).tobytes(),
                    json.dumps(entry.metadata),
                    entry.text,
                    entry.created_at,
                ),
            )
        provider.disconnect()

    def load(self, db_path: str) -> int:
        import os

        if not os.path.exists(db_path):
            return 0

        provider = SQLiteRelationalProvider(db_path)
        provider.execute("PRAGMA journal_mode=WAL")
        try:
            rows = provider.fetch_all(
                "SELECT entry_id, vector, metadata, text, created_at FROM vectors"
            )
        except SQLiteOperationalError:
            provider.disconnect()
            return 0

        loaded = 0
        for row in rows:
            vec = np.frombuffer(row["vector"], dtype=np.float32).copy()
            if vec.shape == (self.dimension,):
                self._vectors[row["entry_id"]] = VectorEntry(
                    entry_id=row["entry_id"],
                    vector=vec,
                    metadata=json.loads(row["metadata"]),
                    text=row["text"],
                    created_at=row["created_at"],
                )
                loaded += 1
        provider.disconnect()
        return loaded

    # ------------------------------------------------------------------
    # Stats
    # ------------------------------------------------------------------

    def get_stats(self) -> dict:
        norms: list[float] = []
        mem = 0
        for entry in self._vectors.values():
            norms.append(float(np.linalg.norm(entry.vector)))
            mem += entry.vector.nbytes

        return {
            "count": len(self._vectors),
            "dimension": self.dimension,
            "memory_bytes": mem,
            "avg_norm": float(np.mean(norms)) if norms else 0.0,
            "persistent": self.db_path is not None,
        }

    # ------------------------------------------------------------------
    # Internal SQLite helpers (single-entry operations)
    # ------------------------------------------------------------------

    def _persist_entry(self, entry: VectorEntry) -> None:
        assert self._provider is not None
        self._provider.execute("PRAGMA journal_mode=WAL")
        self._provider.execute(
            "CREATE TABLE IF NOT EXISTS vectors ("
            "  entry_id TEXT PRIMARY KEY,"
            "  vector BLOB NOT NULL,"
            "  metadata TEXT NOT NULL,"
            "  text TEXT NOT NULL,"
            "  created_at REAL NOT NULL"
            ")"
        )
        self._provider.execute_write(
            "INSERT OR REPLACE INTO vectors (entry_id, vector, metadata, text, created_at) "
            "VALUES (?, ?, ?, ?, ?)",
            (
                entry.entry_id,
                entry.vector.astype(np.float32).tobytes(),
                json.dumps(entry.metadata),
                entry.text,
                entry.created_at,
            ),
        )

    def _delete_entry(self, entry_id: str) -> None:
        assert self._provider is not None
        self._provider.execute_write("DELETE FROM vectors WHERE entry_id = ?", (entry_id,))

    def _clear_table(self) -> None:
        assert self._provider is not None
        self._provider.execute("DELETE FROM vectors")
