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
# Test Snapshot Manager ≡ Test
# 内涵 ≝ {Test, Snapshot, Manager}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSnapshotManager)}
# 功能 ⊢ {Test_Snapshot, Snapshot_Manager, Manager_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: test
# status: active
# ---

import pickle
import sqlite3
from pathlib import Path

from nucleus.Z_Microkernel.infrastructure.session.snapshot_manager import (
    OptimizedSnapshotManager,
    StorageBackend,
)


def _insert_snapshot_row(
    db_path: Path,
    *,
    snapshot_id: str,
    metadata: str | None,
    data: bytes = b"\x80\x04N.",
) -> None:
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            """
            INSERT INTO snapshots (snapshot_id, timestamp, size_bytes, data, metadata)
            VALUES (?, ?, ?, ?, ?)
            """,
            (snapshot_id, "2026-03-13T00:00:00", len(data), data, metadata),
        )


class TestSnapshotManager:
    def test_list_snapshots_parses_json_metadata(self, tmp_path: Path) -> None:
        manager = OptimizedSnapshotManager(
            backend=StorageBackend.SQLITE,
            storage_path=str(tmp_path / "snapshots"),
        )
        db_path = tmp_path / "snapshots.db"
        _insert_snapshot_row(
            db_path,
            snapshot_id="snap-json",
            metadata='{"shared": false, "note": null, "count": 3}',
        )

        snapshots = manager.list_snapshots()

        assert len(snapshots) == 1
        assert snapshots[0].metadata == {"shared": False, "note": None, "count": 3}

    def test_list_snapshots_tolerates_invalid_metadata(self, tmp_path: Path) -> None:
        manager = OptimizedSnapshotManager(
            backend=StorageBackend.SQLITE,
            storage_path=str(tmp_path / "snapshots"),
        )
        db_path = tmp_path / "snapshots.db"
        _insert_snapshot_row(
            db_path,
            snapshot_id="snap-invalid",
            metadata="{not-valid-json",
        )

        snapshots = manager.list_snapshots()

        assert len(snapshots) == 1
        assert snapshots[0].metadata == {}

    def test_save_snapshot_migrates_legacy_sqlite_schema(self, tmp_path: Path) -> None:
        db_path = tmp_path / "snapshots.db"
        with sqlite3.connect(db_path) as conn:
            conn.execute(
                """
                CREATE TABLE snapshots (
                    snapshot_id TEXT PRIMARY KEY,
                    timestamp TEXT NOT NULL,
                    size_bytes INTEGER NOT NULL,
                    data BLOB NOT NULL,
                    metadata TEXT
                )
                """
            )

        manager = OptimizedSnapshotManager(
            backend=StorageBackend.SQLITE,
            storage_path=str(tmp_path / "snapshots"),
        )
        info = manager.save_snapshot("snap-current", {"status": "ok"}, metadata={"shared": False})

        with sqlite3.connect(db_path) as conn:
            columns = {row[1] for row in conn.execute("PRAGMA table_info(snapshots)")}
            stored_hash = conn.execute(
                "SELECT sha256 FROM snapshots WHERE snapshot_id = ?",
                ("snap-current",),
            ).fetchone()

        assert "sha256" in columns
        assert stored_hash is not None
        assert stored_hash[0] == info.sha256
        assert manager.load_snapshot("snap-current") == {"status": "ok"}

    def test_load_snapshot_supports_legacy_pickled_rows(self, tmp_path: Path) -> None:
        manager = OptimizedSnapshotManager(
            backend=StorageBackend.SQLITE,
            storage_path=str(tmp_path / "snapshots"),
        )
        db_path = tmp_path / "snapshots.db"
        payload = {"legacy": True, "count": 2}
        raw_payload = pickle.dumps(payload)

        with sqlite3.connect(db_path) as conn:
            conn.execute(
                """
                INSERT INTO snapshots (snapshot_id, timestamp, size_bytes, data, metadata)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    "snap-legacy-pickle",
                    "2026-03-13T00:00:00",
                    len(raw_payload),
                    raw_payload,
                    "{}",
                ),
            )

        assert manager.load_snapshot("snap-legacy-pickle") == payload
