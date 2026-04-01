# ---
# domain: D-Execution
# layer: test
# status: active
# ---
from __future__ import annotations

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
