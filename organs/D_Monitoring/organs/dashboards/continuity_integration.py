from __future__ import annotations

"""
---
Type: Organ
Layer: L3
Domain: D-Monitoring
Status: ACTIVE
Version: 2.0.0
Summary: D-Continuity snapshot integration for Dashboard V2
Authority: D-Monitoring/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Continuity Integration ≡ Module
# 内涵 ≝ {Continuity, Integration}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, ContinuityIntegration)}
# 功能 ⊢ {Continuity_Integration, Init_Continuity, Validate_Integration}
# =============================================================================



import json
import logging
import time
from dataclasses import dataclass, field
from typing import Any

from .dashboard_v2 import DashboardV2

logger = logging.getLogger(__name__)


@dataclass
class SnapshotMetadata:
    """Snapshot metadata."""
    snapshot_id: str
    timestamp: float
    session_id: str | None = None
    tags: list[str] = field(default_factory=list)
    description: str = ""


class ContinuitySnapshotIntegration:
    """Integrate D-Continuity snapshots with Dashboard V2.

    Features:
    1. Snapshot capture from dashboard state
    2. Snapshot comparison visualization
    3. Historical snapshot browser
    4. Snapshot-triggered alerts
    """

    def __init__(self, dashboard: DashboardV2 | None = None) -> None:
        self.dashboard = dashboard or DashboardV2()
        self._snapshots: dict[str, dict[str, Any]] = {}
        self._metadata: dict[str, SnapshotMetadata] = {}
        self._max_snapshots = 100

    def capture_snapshot(
        self,
        session_id: str | None = None,
        tags: list[str] | None = None,
        description: str = ""
    ) -> str:
        """Capture a snapshot of current dashboard state."""
        snapshot_id = f"snap-{int(time.time() * 1000)}"

        # Get current dashboard state
        snapshot = self.dashboard.get_snapshot()

        # Add metadata
        snapshot["_metadata"] = {
            "snapshot_id": snapshot_id,
            "timestamp": time.time(),
            "session_id": session_id,
            "tags": tags or [],
            "description": description
        }

        # Store snapshot
        self._snapshots[snapshot_id] = snapshot
        self._metadata[snapshot_id] = SnapshotMetadata(
            snapshot_id=snapshot_id,
            timestamp=time.time(),
            session_id=session_id,
            tags=tags or [],
            description=description
        )

        # Cleanup old snapshots
        self._cleanup_old_snapshots()

        logger.info("[ContinuityIntegration] Captured snapshot: %s", snapshot_id)
        return snapshot_id

    def get_snapshot(self, snapshot_id: str) -> dict[str, Any] | None:
        """Get a snapshot by ID."""
        return self._snapshots.get(snapshot_id)

    def list_snapshots(
        self,
        session_id: str | None = None,
        tags: list[str] | None = None,
        limit: int = 20
    ) -> list[SnapshotMetadata]:
        """List snapshots with optional filtering."""
        snapshots = list(self._metadata.values())

        # Filter by session
        if session_id:
            snapshots = [s for s in snapshots if s.session_id == session_id]

        # Filter by tags
        if tags:
            snapshots = [s for s in snapshots if any(t in s.tags for t in tags)]

        # Sort by timestamp (newest first)
        snapshots.sort(key=lambda s: s.timestamp, reverse=True)

        return snapshots[:limit]

    def compare_snapshots(self, snapshot_id_1: str, snapshot_id_2: str) -> dict[str, Any]:
        """Compare two snapshots and return differences."""
        snap1 = self._snapshots.get(snapshot_id_1, {})
        snap2 = self._snapshots.get(snapshot_id_2, {})

        if not snap1 or not snap2:
            return {"error": "One or both snapshots not found"}

        # Compare metrics
        metrics1 = snap1.get("metrics", {})
        metrics2 = snap2.get("metrics", {})

        differences = {}
        all_paths = set(metrics1.keys()) | set(metrics2.keys())

        for path in all_paths:
            points1 = metrics1.get(path, [])
            points2 = metrics2.get(path, [])

            val1 = points1[-1]["v"] if points1 else None
            val2 = points2[-1]["v"] if points2 else None

            if val1 != val2:
                differences[path] = {
                    "before": val1,
                    "after": val2,
                    "change": (val2 - val1) if val1 is not None and val2 is not None else None,
                    "change_percent": ((val2 - val1) / val1 * 100) if val1 and val1 != 0 else None
                }

        # Compare alerts
        alerts1 = {a["id"]: a for a in snap1.get("alerts", [])}
        alerts2 = {a["id"]: a for a in snap2.get("alerts", [])}

        new_alerts = [alerts2[k] for k in alerts2 if k not in alerts1]
        resolved_alerts = [alerts1[k] for k in alerts1 if k not in alerts2]

        return {
            "snapshot_1": snapshot_id_1,
            "snapshot_2": snapshot_id_2,
            "timestamp_1": snap1.get("timestamp"),
            "timestamp_2": snap2.get("timestamp"),
            "metric_differences": differences,
            "new_alerts": new_alerts,
            "resolved_alerts": resolved_alerts,
        }

    def get_snapshot_timeline(
        self,
        metric_path: str,
        start_time: float | None = None,
        end_time: float | None = None
    ) -> list[dict[str, Any]]:
        """Get timeline of a specific metric across snapshots."""
        timeline = []

        for snapshot_id, snapshot in self._snapshots.items():
            timestamp = snapshot.get("timestamp", 0)

            # Filter by time range
            if start_time and timestamp < start_time:
                continue
            if end_time and timestamp > end_time:
                continue

            metrics = snapshot.get("metrics", {})
            points = metrics.get(metric_path, [])

            if points:
                timeline.append({
                    "snapshot_id": snapshot_id,
                    "timestamp": timestamp,
                    "value": points[-1]["v"]
                })

        # Sort by timestamp
        timeline.sort(key=lambda x: x["timestamp"])

        return timeline

    def delete_snapshot(self, snapshot_id: str) -> bool:
        """Delete a snapshot."""
        if snapshot_id in self._snapshots:
            del self._snapshots[snapshot_id]
            del self._metadata[snapshot_id]
            logger.info("[ContinuityIntegration] Deleted snapshot: %s", snapshot_id)
            return True
        return False

    def export_snapshot(self, snapshot_id: str, format: str = "json") -> str | bytes:
        """Export snapshot to file format."""
        snapshot = self._snapshots.get(snapshot_id)
        if not snapshot:
            raise ValueError(f"Snapshot not found: {snapshot_id}")

        if format == "json":
            return json.dumps(snapshot, indent=2, default=str)
        else:
            raise ValueError(f"Unsupported format: {format}")

    def _cleanup_old_snapshots(self) -> None:
        """Remove oldest snapshots if over limit."""
        if len(self._snapshots) <= self._max_snapshots:
            return

        # Sort by timestamp and remove oldest
        sorted_ids = sorted(
            self._metadata.keys(),
            key=lambda k: self._metadata[k].timestamp
        )

        to_remove = len(self._snapshots) - self._max_snapshots
        for snapshot_id in sorted_ids[:to_remove]:
            del self._snapshots[snapshot_id]
            del self._metadata[snapshot_id]

        logger.debug("[ContinuityIntegration] Cleaned up %d old snapshots", to_remove)

    def get_snapshot_stats(self) -> dict[str, Any]:
        """Get snapshot statistics."""
        if not self._snapshots:
            return {
                "total_snapshots": 0,
                "time_range": None,
                "sessions": []
            }

        timestamps = [m.timestamp for m in self._metadata.values()]
        sessions = {m.session_id for m in self._metadata.values() if m.session_id}

        return {
            "total_snapshots": len(self._snapshots),
            "time_range": {
                "oldest": min(timestamps),
                "newest": max(timestamps)
            },
            "sessions": list(sessions),
            "storage_estimate_mb": sum(
                len(json.dumps(s)) for s in self._snapshots.values()
            ) / (1024 * 1024)
        }


class AutoSnapshotManager:
    """Automatic snapshot management based on events or schedule."""

    def __init__(self, integration: ContinuitySnapshotIntegration) -> None:
        self.integration = integration
        self._scheduled_snapshots: dict[str, dict[str, Any]] = {}
        self._running = False

    def schedule_snapshot(
        self,
        schedule_id: str,
        interval_seconds: float,
        tags: list[str] | None = None,
        description: str = ""
    ) -> None:
        """Schedule automatic snapshots."""
        self._scheduled_snapshots[schedule_id] = {
            "interval": interval_seconds,
            "tags": tags or ["scheduled"],
            "description": description,
            "last_snapshot": 0
        }
        logger.info("[AutoSnapshot] Scheduled %s every %.0fs", schedule_id, interval_seconds)

    async def start(self) -> None:
        """Start auto-snapshot manager."""
        self._running = True
        logger.info("[AutoSnapshot] Manager started")

        while self._running:
            now = time.time()

            for _schedule_id, config in self._scheduled_snapshots.items():
                if now - config["last_snapshot"] >= config["interval"]:
                    self.integration.capture_snapshot(
                        tags=config["tags"],
                        description=config["description"]
                    )
                    config["last_snapshot"] = now

            await asyncio.sleep(1)

    def stop(self) -> None:
        """Stop auto-snapshot manager."""
        self._running = False
        logger.info("[AutoSnapshot] Manager stopped")


# Import at end to avoid circular import
import asyncio
