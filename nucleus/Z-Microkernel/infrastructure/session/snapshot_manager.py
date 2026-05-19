from __future__ import annotations

"""
---
Type: Core Component
Status: ACTIVE
Version: 3.0.0
Owner: '@Prime'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Layer: L0
Constraint: "[!!] INFRASTRUCTURE_SESSION"
Summary: 'Snapshot Manager - Session state persistence and restoration'
Tags:
- snapshot
- persistence
- storage
- session
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Snapshot Manager ≡ Manager
# 内涵 ≝ {Snapshot, Manager}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, SnapshotManager)}
# 功能 ⊢ {Snapshot_Manager, Init_Snapshot, Validate_Manager}
# =============================================================================
# 📸 SnapshotManager — Session state management
# Canonical implementation in infrastructure/session layer after architecture consolidation
import ast
import json
import logging
import pickle
import sqlite3
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any

# DI Container support - 老王我把这个SB全局单例改成DI
try:
    from nucleus.Z_Microkernel.infrastructure.di_container import DIContainer as _DIContainer

    HAS_DI_CONTAINER = True
    DIContainer = _DIContainer
except ImportError:
    HAS_DI_CONTAINER = False
    DIContainer = None  # type: ignore

from nucleus.Z_Microkernel.utilities.sqlite_utils import managed_connection

_log = logging.getLogger(__name__)


class StorageBackend(Enum):
    """Storage backend types"""

    SQLITE = "sqlite"
    FILE = "file"
    MEMORY = "memory"


@dataclass
class SnapshotInfo:
    """Snapshot metadata"""

    snapshot_id: str
    timestamp: datetime
    size_bytes: int
    backend: StorageBackend
    metadata: dict[str, Any]
    sha256: str | None = None


class OptimizedSnapshotManager:
    """
    Optimized snapshot manager for session state persistence

    Supports multiple storage backends:
    - SQLite: Persistent database storage
    - File: Direct file system storage
    - Memory: In-memory storage (testing)
    """

    def __init__(
        self, backend: StorageBackend = StorageBackend.SQLITE, storage_path: str | None = None
    ):
        self.backend = backend
        self.storage_path = storage_path or ".bos/snapshots"
        self._memory_store: dict[str, str] = {}

        if backend == StorageBackend.SQLITE:
            self._init_sqlite()
        elif backend == StorageBackend.FILE:
            Path(self.storage_path).mkdir(parents=True, exist_ok=True)

    def _init_sqlite(self) -> None:
        """Initialize SQLite storage"""
        Path(self.storage_path).parent.mkdir(parents=True, exist_ok=True)
        db_path = f"{self.storage_path}.db"

        with managed_connection(sqlite3.connect(db_path)) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS snapshots (
                    snapshot_id TEXT PRIMARY KEY,
                    timestamp TEXT NOT NULL,
                    size_bytes INTEGER NOT NULL,
                    data BLOB NOT NULL,
                    metadata TEXT,
                    sha256 TEXT
                )
            """)
            columns = {
                row[1]
                for row in conn.execute("PRAGMA table_info(snapshots)")
            }
            if "sha256" not in columns:
                conn.execute("ALTER TABLE snapshots ADD COLUMN sha256 TEXT")

    @staticmethod
    def _serialize_metadata(metadata: dict[str, Any] | None) -> str:
        return json.dumps(metadata or {})

    @staticmethod
    def _deserialize_metadata(raw_metadata: str | None) -> dict[str, Any]:
        if not raw_metadata:
            return {}
        try:
            parsed = json.loads(raw_metadata)
        except json.JSONDecodeError:
            try:
                parsed = ast.literal_eval(raw_metadata)
            except (SyntaxError, ValueError):
                return {}
        return parsed if isinstance(parsed, dict) else {}

    def _compute_sha256(self, data: str | bytes) -> str:
        """Compute SHA256 hash of serialized snapshot bytes."""
        import hashlib

        snapshot_bytes = data.encode() if isinstance(data, str) else data
        return hashlib.sha256(snapshot_bytes).hexdigest()

    @staticmethod
    def _deserialize_snapshot_data(raw_data: str | bytes) -> Any:
        if isinstance(raw_data, bytes):
            try:
                return json.loads(raw_data.decode())
            except (UnicodeDecodeError, json.JSONDecodeError):
                try:
                    return pickle.loads(raw_data)
                except (
                    pickle.UnpicklingError,
                    EOFError,
                    ValueError,
                    TypeError,
                ) as exc:
                    raise ValueError("Snapshot payload is not valid JSON or legacy pickle data") from exc
        return json.loads(raw_data)

    def save_snapshot(
        self, snapshot_id: str, data: Any, metadata: dict[str, Any] | None = None
    ) -> SnapshotInfo:
        """Save a snapshot with SHA256 integrity hash"""
        serialized = json.dumps(data, default=str)
        size = len(serialized)
        timestamp = datetime.now()
        sha256_hash = self._compute_sha256(serialized)

        if self.backend == StorageBackend.SQLITE:
            db_path = f"{self.storage_path}.db"
            with managed_connection(sqlite3.connect(db_path)) as conn:
                conn.execute(
                    "INSERT OR REPLACE INTO snapshots (snapshot_id, timestamp, size_bytes, data, metadata, sha256) VALUES (?, ?, ?, ?, ?, ?)",
                    (
                        snapshot_id,
                        timestamp.isoformat(),
                        size,
                        serialized,
                        self._serialize_metadata(metadata),
                        sha256_hash,
                    ),
                )
        elif self.backend == StorageBackend.FILE:
            file_path = Path(self.storage_path) / f"{snapshot_id}.snapshot"
            file_path.write_text(serialized)
            sha256_path = Path(self.storage_path) / f"{snapshot_id}.snapshot.sha256"
            sha256_path.write_text(sha256_hash)
        else:  # MEMORY
            self._memory_store[snapshot_id] = serialized

        return SnapshotInfo(
            snapshot_id=snapshot_id,
            timestamp=timestamp,
            size_bytes=size,
            backend=self.backend,
            metadata=metadata or {},
            sha256=sha256_hash,
        )

    def load_snapshot(self, snapshot_id: str) -> Any:
        """Load a snapshot with SHA256 integrity verification"""
        if self.backend == StorageBackend.SQLITE:
            db_path = f"{self.storage_path}.db"
            with managed_connection(sqlite3.connect(db_path)) as conn:
                cursor = conn.execute(
                    "SELECT data, sha256 FROM snapshots WHERE snapshot_id = ?", (snapshot_id,)
                )
                row = cursor.fetchone()

            if not row:
                raise KeyError(f"Snapshot {snapshot_id} not found")

            data, stored_hash = row[0], row[1] if len(row) > 1 else None
            if stored_hash:
                computed = self._compute_sha256(data)
                if computed != stored_hash:
                    raise ValueError(f"Snapshot {snapshot_id} SHA256 mismatch — data may be corrupted")
            return self._deserialize_snapshot_data(data)
        elif self.backend == StorageBackend.FILE:
            file_path = Path(self.storage_path) / f"{snapshot_id}.snapshot"
            if not file_path.exists():
                raise KeyError(f"Snapshot {snapshot_id} not found")
            data = file_path.read_text()
            sha256_path = Path(self.storage_path) / f"{snapshot_id}.snapshot.sha256"
            if sha256_path.exists():
                stored_hash = sha256_path.read_text().strip()
                computed = self._compute_sha256(data)
                if computed != stored_hash:
                    raise ValueError(f"Snapshot {snapshot_id} SHA256 mismatch — data may be corrupted")
            return json.loads(data)
        else:  # MEMORY
            if snapshot_id not in self._memory_store:
                raise KeyError(f"Snapshot {snapshot_id} not found")
            return json.loads(self._memory_store[snapshot_id])

    def delete_snapshot(self, snapshot_id: str) -> bool:
        """Delete a snapshot"""
        if self.backend == StorageBackend.SQLITE:
            db_path = f"{self.storage_path}.db"
            with managed_connection(sqlite3.connect(db_path)) as conn:
                cursor = conn.execute("DELETE FROM snapshots WHERE snapshot_id = ?", (snapshot_id,))
                return cursor.rowcount > 0
        elif self.backend == StorageBackend.FILE:
            file_path = Path(self.storage_path) / f"{snapshot_id}.snapshot"
            if file_path.exists():
                file_path.unlink()
                return True
            return False
        else:  # MEMORY
            if snapshot_id in self._memory_store:
                del self._memory_store[snapshot_id]
                return True
            return False

    def list_snapshots(self) -> list[SnapshotInfo]:
        """List all snapshots"""
        snapshots = []

        if self.backend == StorageBackend.SQLITE:
            db_path = f"{self.storage_path}.db"
            with managed_connection(sqlite3.connect(db_path)) as conn:
                cursor = conn.execute(
                    "SELECT snapshot_id, timestamp, size_bytes, metadata, sha256 FROM snapshots"
                )
                for row in cursor.fetchall():
                    snapshots.append(
                        SnapshotInfo(
                            snapshot_id=row[0],
                            timestamp=datetime.fromisoformat(row[1]),
                            size_bytes=row[2],
                            backend=self.backend,
                            metadata=self._deserialize_metadata(row[3]),
                            sha256=row[4],
                        )
                    )
        elif self.backend == StorageBackend.FILE:
            for file_path in Path(self.storage_path).glob("*.snapshot"):
                stat = file_path.stat()
                snapshots.append(
                    SnapshotInfo(
                        snapshot_id=file_path.stem,
                        timestamp=datetime.fromtimestamp(stat.st_mtime),
                        size_bytes=stat.st_size,
                        backend=self.backend,
                        metadata={},
                    )
                )
        else:  # MEMORY
            for snapshot_id, data in self._memory_store.items():
                snapshots.append(
                    SnapshotInfo(
                        snapshot_id=snapshot_id,
                        timestamp=datetime.now(),
                        size_bytes=len(data),
                        backend=self.backend,
                        metadata={},
                    )
                )

        return snapshots


# Backward-compatibility alias
SnapshotManager = OptimizedSnapshotManager

# Global singleton
_global_snapshot_manager: OptimizedSnapshotManager | None = None


def get_snapshot_manager(
    backend: StorageBackend = StorageBackend.SQLITE, storage_path: str | None = None
) -> OptimizedSnapshotManager:
    """Get or create global snapshot manager.

    Uses DI container if available, otherwise falls back to global singleton.

    Args:
        backend: Storage backend type
        storage_path: Optional storage path

    Returns:
        The OptimizedSnapshotManager singleton instance
    """
    global _global_snapshot_manager  # noqa: PLW0603

    # Try DI container first - 老王我优先用DI
    if HAS_DI_CONTAINER and DIContainer is not None:
        try:
            container = DIContainer.get_instance()
            # Check if already registered with custom parameters
            if container.is_registered(OptimizedSnapshotManager):
                return container.resolve(OptimizedSnapshotManager)

            # Register with factory function that captures parameters
            def _create_manager() -> OptimizedSnapshotManager:
                return OptimizedSnapshotManager(backend, storage_path)

            container.register_singleton(OptimizedSnapshotManager, _create_manager)
            return container.resolve(OptimizedSnapshotManager)
        except Exception:  # noqa: BLE001
            # Fall back to global singleton on error
            pass

    # Legacy global singleton implementation
    if _global_snapshot_manager is None:
        _global_snapshot_manager = OptimizedSnapshotManager(backend, storage_path)

    return _global_snapshot_manager


__all__ = [
    "StorageBackend",
    "SnapshotInfo",
    "OptimizedSnapshotManager",
    "SnapshotManager",
    "get_snapshot_manager",
]
