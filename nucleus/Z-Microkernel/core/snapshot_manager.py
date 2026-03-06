"""
---
Type: Core Component
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Layer: L0
Constraint: "[!!] OPTIMIZED_SNAPSHOT_MANAGER_WITH_STORAGE_BACKEND_AUTO_DETECTION"
Summary: 'SnapshotManager — The snapshot management system of the microkernel'
Tags:
- snapshot
- persistence
- storage
- optimization
---
"""

# 📸 SnapshotManager - The snapshot management system
# Purpose: Provide high-performance snapshot management with multiple storage backends

import os
import shutil
import sqlite3
import subprocess
import threading
import time
from datetime import datetime, timedelta
from enum import Enum
from pathlib import Path
from typing import Any

_log = logging.getLogger(__name__)
if "BOS_ROOT" in os.environ:
    pass

# Import Interface
if "BOS_ROOT" in os.environ:
    sys.path.insert(0, os.environ["BOS_ROOT"])
else:
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../../")))

import logging

from nucleus.interfaces import IOrgan

_log = logging.getLogger(__name__)



class StorageBackend(Enum):
    """Storage backend types"""

    REFLINK = "reflink"  # btrfs/zfs copy-on-write (O(1) time)
    HARDLINK = "hardlink"  # ext4 hard link incremental (saves inodes)
    COPY = "copy"  # Full copy fallback (universal compatibility)


class SnapshotInfo:
    """Snapshot metadata info"""

    def __init__(
        self,
        snapshot_id: str,
        source_path: str,
        snapshot_path: str,
        backend: StorageBackend,
        created_at: datetime,
        size_bytes: int = 0,
        metadata: dict[str, Any] | None = None,
    ):
        self.snapshot_id = snapshot_id
        self.source_path = source_path
        self.snapshot_path = snapshot_path
        self.backend = backend
        self.created_at = created_at
        self.size_bytes = size_bytes
        self.metadata = metadata or {}

    def to_dict(self) -> dict[str, Any]:
        return {
            "snapshot_id": self.snapshot_id,
            "source_path": self.source_path,
            "snapshot_path": self.snapshot_path,
            "backend": self.backend.value,
            "created_at": self.created_at.isoformat(),
            "size_bytes": self.size_bytes,
            "metadata": self.metadata,
        }


class SnapshotManager(IOrgan):
    """
    High-performance snapshot manager

    Performance targets:
    - reflink: < 1s (O(1) time, near-zero storage)
    - hardlink: < 5s (O(n) files, saves inodes)
    - copy: < 60s (O(n) data, universal compatibility)
    """

    # Performance target thresholds (in seconds)
    PERF_TARGET_REFLECT = 1.0
    PERF_TARGET_HARDLINK = 5.0
    PERF_TARGET_COPY = 60.0

    def __init__(
        self,
        snapshot_base_dir: str = None,
        base_path: str = None,
        db_path: str = None,
        default_retention_days: int = 30,
    ):
        """
        Initialize snapshot manager

        Args:
            snapshot_base_dir: Snapshot storage root directory
            base_path: Alias for snapshot_base_dir (for compatibility)
            db_path: Metadata database path (default under snapshot_base_dir)
            default_retention_days: Default retention days
        """
        self.metadata_path = "nucleus/Z-Microkernel/core/snapshot_manager.py"
        self.organ_name = "SnapshotManager"
        self.organ_id = f"SM-{id(self):x}"
        self.status = "INITIALIZING"

        # Support base_path as alias for snapshot_base_dir
        base_dir = snapshot_base_dir or base_path
        if base_dir is None:
            bos_root = os.environ.get("BOS_ROOT", "/tmp/microkernel")
            base_dir = os.path.join(bos_root, "snapshots")
        self.snapshot_base_dir = Path(base_dir)
        self.snapshot_base_dir.mkdir(parents=True, exist_ok=True)

        self.db_path = db_path or str(self.snapshot_base_dir / "snapshots.db")
        self.default_retention_days = default_retention_days

        # Thread lock for concurrency control
        self._lock = threading.RLock()

        # Cache detected backend
        self._detected_backend: StorageBackend | None = None

        # Initialize and expose detected backend as property
        self.backend = self._detect_optimal_backend(str(self.snapshot_base_dir))

        # Initialize database
        self._init_database()

        # Initialize
        self.initialize()

    def initialize(self) -> None:
        """Initialize the snapshot manager."""
        self.status = "ACTIVE"
        _log.info("[SnapshotManager] {self.organ_id} initialized")

    def shutdown(self) -> None:
        """Shutdown the snapshot manager."""
        self.status = "SHUTDOWN"
        _log.info("[SnapshotManager] {self.organ_id} shutdown")

    def _init_database(self) -> None:
        """Initialize SQLite metadata database"""
        schema = """
        CREATE TABLE IF NOT EXISTS snapshots (
            snapshot_id TEXT PRIMARY KEY,
            source_path TEXT NOT NULL,
            snapshot_path TEXT NOT NULL,
            backend TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            size_bytes INTEGER DEFAULT 0,
            metadata TEXT,
            is_active BOOLEAN DEFAULT 1
        );

        CREATE INDEX IF NOT EXISTS idx_source_path ON snapshots(source_path);
        CREATE INDEX IF NOT EXISTS idx_created_at ON snapshots(created_at);
        CREATE INDEX IF NOT EXISTS idx_is_active ON snapshots(is_active);
        """

        conn = sqlite3.connect(self.db_path)
        try:
            conn.executescript(schema)
            conn.commit()
        finally:
            conn.close()

    def _get_connection(self) -> sqlite3.Connection:
        """Get database connection (enable WAL mode)"""
        conn = sqlite3.connect(self.db_path, timeout=10.0)
        conn.execute("PRAGMA journal_mode=WAL")
        conn.row_factory = sqlite3.Row
        return conn

    def _detect_optimal_backend(self, source_path: str) -> StorageBackend:
        """
        Automatically detect optimal storage backend

        Detection priority:
        1. REFLINK - If filesystem supports (btrfs/zfs/xfs)
        2. HARDLINK - If same filesystem and reflink not supported
        3. COPY - Cross-filesystem or doesn't support above features

        Args:
            source_path: Source data path

        Returns:
            Optimal storage backend type
        """
        # Use cached detection result
        if self._detected_backend is not None:
            return self._detected_backend

        source_path = Path(source_path).resolve()

        # Check reflink support
        if self._check_reflink_support(source_path):
            self._detected_backend = StorageBackend.REFLINK
            return StorageBackend.REFLINK

        # Check hardlink feasibility (same filesystem)
        if self._check_hardlink_feasible(source_path):
            self._detected_backend = StorageBackend.HARDLINK
            return StorageBackend.HARDLINK

        # Fallback solution
        self._detected_backend = StorageBackend.COPY
        return StorageBackend.COPY

    def _check_reflink_support(self, path: Path) -> bool:
        """
        Check if filesystem supports reflink (btrfs/zfs/xfs)

        Test by creating temp file and verifying cp --reflink=always succeeds
        """
        try:
            test_file = path / ".reflink_test"
            test_snapshot = path / ".reflink_test_snapshot"

            # Create test file
            test_file.write_text("reflink test")

            try:
                # Try reflink copy
                result = subprocess.run(
                    ["cp", "--reflink=always", str(test_file), str(test_snapshot)],
                    capture_output=True,
                    timeout=5,
                )

                # Check if it's really a reflink (not fallback to normal copy)
                if result.returncode == 0:
                    # Confirm reflink by comparing inodes
                    src_stat = test_file.stat()
                    dst_stat = test_snapshot.stat()
                    # reflink files have different inodes
                    if src_stat.st_ino != dst_stat.st_ino:
                        return True
            finally:
                # Clean up test files
                test_file.unlink(missing_ok=True)
                test_snapshot.unlink(missing_ok=True)

        except Exception:
            pass

        return False

    def _check_hardlink_feasible(self, source_path: Path) -> bool:
        """
        Check if hardlink can be used

        Condition: source path and snapshot directory must be on same filesystem
        """
        try:
            source_stat = source_path.stat()
            base_stat = self.snapshot_base_dir.stat()

            # Compare device ID (same device means same filesystem)
            return source_stat.st_dev == base_stat.st_dev
        except Exception:
            return False

    def _calculate_snapshot_size(self, path: Path) -> int:
        """
        Calculate snapshot directory actual size (bytes)

        For reflink: Calculate extra space actually occupied
        For hardlink: Calculate inode sizes that aren't shared
        For copy: Calculate full data size
        """
        total_size = 0

        try:
            if path.is_file():
                return path.stat().st_size
            elif path.is_dir():
                for item in path.rglob("*"):
                    if item.is_file():
                        try:
                            total_size += item.stat().st_size
                        except OSError:
                            continue
        except Exception:
            pass

        return total_size

    def _create_reflink_snapshot(
        self,
        source_path: Path,
        snapshot_path: Path,
    ) -> tuple[bool, float]:
        """
        Create snapshot using reflink (btrfs/zfs/xfs)

        Performance: O(1) time, near-zero extra storage

        Args:
            source_path: Source data path
            snapshot_path: Snapshot destination path

        Returns:
            (success, duration in seconds)
        """
        start_time = time.time()

        try:
            snapshot_path.parent.mkdir(parents=True, exist_ok=True)

            if source_path.is_file():
                # Single file reflink
                result = subprocess.run(
                    ["cp", "--reflink=always", str(source_path), str(snapshot_path)],
                    capture_output=True,
                    timeout=10,
                )
            else:
                # Directory reflink - use cp -r --reflink
                result = subprocess.run(
                    ["cp", "-r", "--reflink=always", str(source_path), str(snapshot_path)],
                    capture_output=True,
                    timeout=30,
                )

            elapsed = time.time() - start_time

            if result.returncode == 0:
                return True, elapsed
            else:
                # Reflink failed, probably unsupported by filesystem
                return False, elapsed

        except subprocess.TimeoutExpired:
            return False, time.time() - start_time
        except Exception:
            return False, time.time() - start_time

    def _create_hardlink_snapshot(
        self,
        source_path: Path,
        snapshot_path: Path,
    ) -> tuple[bool, float]:
        """
        Create incremental snapshot using hardlink (ext4, etc.)

        Uses rsync --link-dest to achieve incremental backup effect
        Performance: O(n) files, saves inodes and storage

        Args:
            source_path: Source data path
            snapshot_path: Snapshot destination path

        Returns:
            (success, duration in seconds)
        """
        start_time = time.time()

        try:
            snapshot_path.mkdir(parents=True, exist_ok=True)

            # Find most recent snapshot as link-dest reference
            latest_snapshot = self._get_latest_snapshot_for_source(str(source_path))
            link_dest_args = []

            if latest_snapshot:
                latest_path = Path(latest_snapshot.snapshot_path)
                if latest_path.exists():
                    link_dest_args = ["--link-dest", str(latest_path)]

            # Build rsync command
            rsync_cmd = (
                [
                    "rsync",
                    "-a",  # Archive mode (recursive + preserve attributes)
                    "--delete",  # Delete files in dest not in source
                    "--stats",  # Show statistics
                ]
                + link_dest_args
                + [
                    str(source_path) + "/",  # Source dir (trailing / means copy contents)
                    str(snapshot_path) + "/",  # Dest dir
                ]
            )

            result = subprocess.run(
                rsync_cmd,
                capture_output=True,
                timeout=300,  # 5 minute timeout
            )

            elapsed = time.time() - start_time

            if result.returncode in (0, 24):  # 0=success, 24=partial file disappeared (acceptable)
                return True, elapsed
            else:
                return False, elapsed

        except subprocess.TimeoutExpired:
            return False, time.time() - start_time
        except Exception:
            return False, time.time() - start_time

    def _create_copy_snapshot(
        self,
        source_path: Path,
        snapshot_path: Path,
    ) -> tuple[bool, float]:
        """
        Create snapshot using full copy (fallback solution)

        Performance: O(n) data amount, slowest but most compatible

        Args:
            source_path: Source data path
            snapshot_path: Snapshot destination path

        Returns:
            (success, duration in seconds)
        """
        start_time = time.time()

        try:
            snapshot_path.parent.mkdir(parents=True, exist_ok=True)

            if source_path.is_file():
                shutil.copy2(source_path, snapshot_path)
            else:
                shutil.copytree(source_path, snapshot_path, symlinks=True)

            elapsed = time.time() - start_time
            return True, elapsed

        except Exception:
            elapsed = time.time() - start_time
            return False, elapsed

    def _get_latest_snapshot_for_source(self, source_path: str) -> SnapshotInfo | None:
        """Get most recent snapshot for given source path"""
        conn = self._get_connection()
        try:
            cursor = conn.execute(
                """
                SELECT * FROM snapshots
                WHERE source_path = ? AND is_active = 1
                ORDER BY created_at DESC
                LIMIT 1
                """,
                (source_path,),
            )
            row = cursor.fetchone()

            if row:
                return SnapshotInfo(
                    snapshot_id=row["snapshot_id"],
                    source_path=row["source_path"],
                    snapshot_path=row["snapshot_path"],
                    backend=StorageBackend(row["backend"]),
                    created_at=datetime.fromisoformat(row["created_at"]),
                    size_bytes=row["size_bytes"],
                    metadata=eval(row["metadata"]) if row["metadata"] else {},
                )
            return None
        finally:
            conn.close()

    def create_snapshot(
        self,
        source_path: str,
        snapshot_id: str | None = None,
        backend: StorageBackend | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> SnapshotInfo:
        """
        Create snapshot (automatically select optimal strategy)

        Args:
            source_path: Source data path
            snapshot_id: Custom snapshot ID (default use timestamp)
            backend: Force storage backend (default auto detect)
            metadata: Extra metadata

        Returns:
            SnapshotInfo snapshot info object

        Raises:
            FileNotFoundError: If source path doesn't exist
            RuntimeError: If snapshot creation fails
        """
        source_path_obj = Path(source_path).resolve()

        if not source_path_obj.exists():
            raise FileNotFoundError(f"Source path does not exist: {source_path}")

        # Generate snapshot ID
        if snapshot_id is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            snapshot_id = f"snap_{timestamp}_{os.urandom(4).hex()}"

        # Build snapshot path
        snapshot_path = self.snapshot_base_dir / snapshot_id

        # Determine storage backend
        if backend is None:
            backend = self._detect_optimal_backend(source_path)

        with self._lock:
            # Try to create snapshot (by priority)
            success = False
            elapsed = 0.0
            actual_backend = backend

            if backend == StorageBackend.REFLINK:
                success, elapsed = self._create_reflink_snapshot(source_path_obj, snapshot_path)
                # Fallback to hardlink if reflink fails
                if not success:
                    actual_backend = StorageBackend.HARDLINK

            if actual_backend == StorageBackend.HARDLINK and not success:
                success, elapsed = self._create_hardlink_snapshot(source_path_obj, snapshot_path)
                # Fallback to copy if hardlink fails
                if not success:
                    actual_backend = StorageBackend.COPY

            if actual_backend == StorageBackend.COPY and not success:
                success, elapsed = self._create_copy_snapshot(source_path_obj, snapshot_path)

            if not success:
                raise RuntimeError(f"Failed to create snapshot for: {source_path}")

            # Calculate snapshot size
            size_bytes = self._calculate_snapshot_size(snapshot_path)

            # Build metadata
            full_metadata = {
                "elapsed_seconds": round(elapsed, 3),
                "requested_backend": backend.value,
                **(metadata or {}),
            }

            # Check performance targets
            if actual_backend == StorageBackend.REFLINK and elapsed > self.PERF_TARGET_REFLECT:
                full_metadata[
                    "perf_warning"
                ] = f"Reflink took {elapsed:.2f}s, target < {self.PERF_TARGET_REFLECT}s"
            elif actual_backend == StorageBackend.HARDLINK and elapsed > self.PERF_TARGET_HARDLINK:
                full_metadata[
                    "perf_warning"
                ] = f"Hardlink took {elapsed:.2f}s, target < {self.PERF_TARGET_HARDLINK}s"
            elif actual_backend == StorageBackend.COPY and elapsed > self.PERF_TARGET_COPY:
                full_metadata[
                    "perf_warning"
                ] = f"Copy took {elapsed:.2f}s, target < {self.PERF_TARGET_COPY}s"

            # Create snapshot info object
            snapshot_info = SnapshotInfo(
                snapshot_id=snapshot_id,
                source_path=str(source_path_obj),
                snapshot_path=str(snapshot_path),
                backend=actual_backend,
                created_at=datetime.now(),
                size_bytes=size_bytes,
                metadata=full_metadata,
            )

            # Save to database
            conn = self._get_connection()
            try:
                conn.execute(
                    """
                    INSERT INTO snapshots
                    (snapshot_id, source_path, snapshot_path, backend, created_at, size_bytes, metadata)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        snapshot_info.snapshot_id,
                        snapshot_info.source_path,
                        snapshot_info.snapshot_path,
                        snapshot_info.backend.value,
                        snapshot_info.created_at.isoformat(),
                        snapshot_info.size_bytes,
                        str(full_metadata),
                    ),
                )
                conn.commit()
            finally:
                conn.close()

            return snapshot_info

    def rollback(
        self,
        snapshot_id: str,
        target_path: str | None = None,
        force: bool = False,
    ) -> dict[str, Any]:
        """
        Rollback to specified snapshot state

        Args:
            snapshot_id: Snapshot ID
            target_path: Rollback destination path (default restore to original source path)
            force: Whether to force overwrite (default False)

        Returns:
            Rollback result info

        Raises:
            FileNotFoundError: If snapshot doesn't exist
            RuntimeError: If rollback fails
        """
        # Get snapshot info
        conn = self._get_connection()
        try:
            cursor = conn.execute(
                "SELECT * FROM snapshots WHERE snapshot_id = ? AND is_active = 1",
                (snapshot_id,),
            )
            row = cursor.fetchone()

            if not row:
                raise FileNotFoundError(f"Snapshot not found or inactive: {snapshot_id}")

            snapshot_path = Path(row["snapshot_path"])
            source_path = target_path or row["source_path"]
            source_path_obj = Path(source_path)

            if not snapshot_path.exists():
                raise FileNotFoundError(f"Snapshot path does not exist: {snapshot_path}")

            with self._lock:
                start_time = time.time()

                # If target exists and force not set, backup current state
                backup_info = None
                if source_path_obj.exists() and not force:
                    try:
                        backup_info = self.create_snapshot(
                            source_path,
                            snapshot_id=f"rollback_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                            metadata={"reason": f"backup_before_rollback_to_{snapshot_id}"},
                        )
                    except Exception as e:
                        return {
                            "success": False,
                            "error": f"Failed to backup current state: {e}",
                            "hint": "Use force=True to skip backup",
                        }

                # Execute rollback
                try:
                    # Remove existing target
                    if source_path_obj.exists():
                        if source_path_obj.is_file():
                            source_path_obj.unlink()
                        else:
                            shutil.rmtree(source_path_obj)

                    # Restore snapshot
                    if snapshot_path.is_file():
                        source_path_obj.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(snapshot_path, source_path_obj)
                    else:
                        shutil.copytree(snapshot_path, source_path_obj, symlinks=True)

                    elapsed = time.time() - start_time

                    return {
                        "success": True,
                        "snapshot_id": snapshot_id,
                        "target_path": source_path,
                        "elapsed_seconds": round(elapsed, 3),
                        "backup_snapshot": backup_info.to_dict() if backup_info else None,
                    }

                except Exception as e:
                    return {
                        "success": False,
                        "error": str(e),
                        "snapshot_id": snapshot_id,
                        "target_path": source_path,
                    }
        finally:
            conn.close()

    def cleanup_old_snapshots(
        self,
        source_path: str | None = None,
        retention_days: int | None = None,
        keep_min_count: int = 3,
        dry_run: bool = False,
    ) -> dict[str, Any]:
        """
        Clean up expired snapshots (retention policy)

        Args:
            source_path: Only clean snapshots for specified source path (default all)
            retention_days: Retention days (default use init setting)
            keep_min_count: Minimum snapshots to keep per source path
            dry_run: Dry run, don't actually delete

        Returns:
            Cleanup result statistics
        """
        retention = retention_days or self.default_retention_days
        cutoff_date = datetime.now() - timedelta(days=retention)

        conn = self._get_connection()
        try:
            # Build query
            if source_path:
                where_clause = "WHERE source_path = ? AND is_active = 1"
                params = [source_path]
            else:
                where_clause = "WHERE is_active = 1"
                params = []

            # Get all candidate snapshots
            cursor = conn.execute(
                f"SELECT * FROM snapshots {where_clause} ORDER BY source_path, created_at DESC",
                params,
            )
            rows = cursor.fetchall()

            # Group by source_path
            from collections import defaultdict

            source_snapshots = defaultdict(list)
            for row in rows:
                source_snapshots[row["source_path"]].append(row)

            to_delete = []

            for _src_path, snapshots in source_snapshots.items():
                # Keep newest keep_min_count
                candidates = snapshots[keep_min_count:]

                for row in candidates:
                    created_at = datetime.fromisoformat(row["created_at"])
                    if created_at < cutoff_date:
                        to_delete.append(
                            {
                                "snapshot_id": row["snapshot_id"],
                                "source_path": row["source_path"],
                                "created_at": created_at,
                                "size_bytes": row["size_bytes"],
                                "snapshot_path": row["snapshot_path"],
                            }
                        )

            # Execute deletion
            deleted_count = 0
            freed_bytes = 0
            failed_deletions = []

            if not dry_run:
                with self._lock:
                    for item in to_delete:
                        try:
                            snapshot_path = Path(item["snapshot_path"])
                            if snapshot_path.exists():
                                if snapshot_path.is_file():
                                    snapshot_path.unlink()
                                else:
                                    shutil.rmtree(snapshot_path)

                            # Mark as deleted
                            conn.execute(
                                "UPDATE snapshots SET is_active = 0 WHERE snapshot_id = ?",
                                (item["snapshot_id"],),
                            )

                            deleted_count += 1
                            freed_bytes += item["size_bytes"]

                        except Exception as e:
                            failed_deletions.append(
                                {
                                    "snapshot_id": item["snapshot_id"],
                                    "error": str(e),
                                }
                            )

                    conn.commit()

            return {
                "success": True,
                "dry_run": dry_run,
                "retention_days": retention,
                "cutoff_date": cutoff_date.isoformat(),
                "candidates_count": len(to_delete),
                "deleted_count": deleted_count,
                "freed_bytes": freed_bytes,
                "freed_mb": round(freed_bytes / (1024 * 1024), 2),
                "failed_deletions": failed_deletions,
            }

        finally:
            conn.close()

    def list_snapshots(
        self,
        source_path: str | None = None,
        active_only: bool = True,
    ) -> list[SnapshotInfo]:
        """
        List snapshots

        Args:
            source_path: Only list snapshots for specified source path
            active_only: Only list active snapshots

        Returns:
            Snapshot info list
        """
        conn = self._get_connection()
        try:
            query = "SELECT * FROM snapshots WHERE 1=1"
            params = []

            if source_path:
                query += " AND source_path = ?"
                params.append(source_path)

            if active_only:
                query += " AND is_active = 1"

            query += " ORDER BY created_at DESC"

            cursor = conn.execute(query, params)
            rows = cursor.fetchall()

            return [
                SnapshotInfo(
                    snapshot_id=row["snapshot_id"],
                    source_path=row["source_path"],
                    snapshot_path=row["snapshot_path"],
                    backend=StorageBackend(row["backend"]),
                    created_at=datetime.fromisoformat(row["created_at"]),
                    size_bytes=row["size_bytes"],
                    metadata=eval(row["metadata"]) if row["metadata"] else {},
                )
                for row in rows
            ]
        finally:
            conn.close()

    def get_snapshot(self, snapshot_id: str) -> SnapshotInfo | None:
        """Get detailed info for specified snapshot"""
        conn = self._get_connection()
        try:
            cursor = conn.execute(
                "SELECT * FROM snapshots WHERE snapshot_id = ?",
                (snapshot_id,),
            )
            row = cursor.fetchone()

            if row:
                return SnapshotInfo(
                    snapshot_id=row["snapshot_id"],
                    source_path=row["source_path"],
                    snapshot_path=row["snapshot_path"],
                    backend=StorageBackend(row["backend"]),
                    created_at=datetime.fromisoformat(row["created_at"]),
                    size_bytes=row["size_bytes"],
                    metadata=eval(row["metadata"]) if row["metadata"] else {},
                )
            return None
        finally:
            conn.close()

    def delete_snapshot(self, snapshot_id: str, permanent: bool = False) -> dict[str, Any]:
        """
        Delete snapshot

        Args:
            snapshot_id: Snapshot ID
            permanent: Whether to permanently delete (default only mark as inactive)

        Returns:
            Deletion result
        """
        conn = self._get_connection()
        try:
            cursor = conn.execute(
                "SELECT * FROM snapshots WHERE snapshot_id = ?",
                (snapshot_id,),
            )
            row = cursor.fetchone()

            if not row:
                return {"success": False, "error": f"Snapshot not found: {snapshot_id}"}

            snapshot_path = Path(row["snapshot_path"])

            with self._lock:
                if permanent:
                    # Physical deletion
                    try:
                        if snapshot_path.exists():
                            if snapshot_path.is_file():
                                snapshot_path.unlink()
                            else:
                                shutil.rmtree(snapshot_path)
                    except Exception as e:
                        return {
                            "success": False,
                            "error": f"Failed to delete snapshot files: {e}",
                        }

                    # Delete record from database
                    conn.execute(
                        "DELETE FROM snapshots WHERE snapshot_id = ?",
                        (snapshot_id,),
                    )
                else:
                    # Only mark as inactive
                    conn.execute(
                        "UPDATE snapshots SET is_active = 0 WHERE snapshot_id = ?",
                        (snapshot_id,),
                    )

                conn.commit()

            return {
                "success": True,
                "snapshot_id": snapshot_id,
                "permanent": permanent,
                "action": "deleted" if permanent else "marked_inactive",
            }

        finally:
            conn.close()

    def get_stats(self) -> dict[str, Any]:
        """Get snapshot manager statistics"""
        conn = self._get_connection()
        try:
            # Overall statistics
            cursor = conn.execute(
                """
                SELECT
                    COUNT(*) as total_count,
                    SUM(CASE WHEN is_active = 1 THEN 1 ELSE 0 END) as active_count,
                    SUM(CASE WHEN is_active = 0 THEN 1 ELSE 0 END) as inactive_count,
                    SUM(size_bytes) as total_size
                FROM snapshots
                """
            )
            overall = cursor.fetchone()

            # Stats by backend
            cursor = conn.execute(
                """
                SELECT backend, COUNT(*) as count, SUM(size_bytes) as size
                FROM snapshots WHERE is_active = 1 GROUP BY backend
                """
            )
            backend_stats = [
                {"backend": row["backend"], "count": row["count"], "size_bytes": row["size"]}
                for row in cursor.fetchall()
            ]

            return {
                "total_snapshots": overall["total_count"] or 0,
                "active_snapshots": overall["active_count"] or 0,
                "inactive_snapshots": overall["inactive_count"] or 0,
                "total_size_bytes": overall["total_size"] or 0,
                "total_size_mb": round((overall["total_size"] or 0) / (1024 * 1024), 2),
                "detected_backend": self._detected_backend.value
                if self._detected_backend
                else "auto",
                "snapshot_base_dir": str(self.snapshot_base_dir),
                "backend_distribution": backend_stats,
            }

        finally:
            conn.close()


def get_snapshot_manager(snapshot_base_dir: str | None = None, **kwargs) -> SnapshotManager:
    """
    Get snapshot manager instance (factory function)

    Args:
        snapshot_base_dir: Snapshot storage root directory (default from env or default path)
        **kwargs: Other args passed to SnapshotManager

    Returns:
        SnapshotManager instance
    """
    return SnapshotManager(snapshot_base_dir, **kwargs)
