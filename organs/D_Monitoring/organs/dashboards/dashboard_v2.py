from __future__ import annotations

"""
---
Type: Organ
Layer: L3
Domain: D-Monitoring
Status: ACTIVE
Version: 2.0.0
Summary: Dashboard 2.0 - Real-time visualization with WebSocket streaming
Authority: D-Monitoring/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Dashboard V2 ≡ Dashboard
# 内涵 ≝ {Dashboard, V2}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, DashboardV2)}
# 功能 ⊢ {Dashboard_V2, Init_Dashboard, Validate_V2}
# =============================================================================



import asyncio
import json
import logging
import time
from typing import Any

from .alert_engine import AlertEngine
from .metrics_collector import MetricsCollector

logger = logging.getLogger(__name__)


class DashboardV2:
    """Dashboard 2.0 — Real-time visualization with alerting.

    Features:
    1. Real-time metrics streaming via WebSocket
    2. Intelligent alerting with rule engine
    3. Customizable layouts
    4. Multi-organ visibility
    """

    def __init__(self) -> None:
        self.metrics = MetricsCollector()
        self.alerts = AlertEngine()
        self._websockets: set[Any] = set()
        self._running = False
        self._broadcast_interval = 1.0

    async def start(self) -> None:
        """Start dashboard services."""
        self._running = True

        asyncio.create_task(self.metrics.start_collection(interval_seconds=5.0))
        asyncio.create_task(self._alert_loop())
        asyncio.create_task(self._websocket_broadcaster())

        logger.info("[DashboardV2] Started")

    async def stop(self) -> None:
        """Stop dashboard services."""
        self._running = False
        self.metrics.stop_collection()
        logger.info("[DashboardV2] Stopped")

    async def _alert_loop(self) -> None:
        """Continuously evaluate metrics against alert rules."""
        while self._running:
            try:
                for metric_path, points in self.metrics.get_all_metrics().items():
                    if points:
                        latest = points[-1]
                        self.alerts.evaluate(metric_path, latest.value)

                await asyncio.sleep(1.0)
            except (ValueError, KeyError, RuntimeError) as e:
                logger.error("[DashboardV2] Alert loop error: %s", str(e))
                await asyncio.sleep(5.0)

    async def _websocket_broadcaster(self) -> None:
        """Broadcast metrics to connected WebSocket clients."""
        while self._running:
            try:
                if self._websockets:
                    data = self._build_broadcast_data()
                    message = json.dumps(data)

                    disconnected = set()
                    for ws in self._websockets:
                        try:
                            if hasattr(ws, 'send_text'):
                                await ws.send_text(message)
                            elif hasattr(ws, 'send'):
                                await ws.send(message)
                        except (OSError, ConnectionError, RuntimeError):
                            disconnected.add(ws)

                    self._websockets -= disconnected

                await asyncio.sleep(self._broadcast_interval)
            except (OSError, ValueError, RuntimeError) as e:
                logger.error("[DashboardV2] Broadcaster error: %s", str(e))
                await asyncio.sleep(5.0)

    def _build_broadcast_data(self) -> dict[str, Any]:
        """Build broadcast message."""
        return {
            "type": "metrics_update",
            "timestamp": time.time(),
            "metrics": {
                path: [{"t": p.timestamp, "v": p.value} for p in points[-10:]]
                for path, points in self.metrics.get_all_metrics().items()
            },
            "alerts": [
                {
                    "id": a.alert_id,
                    "name": a.name,
                    "severity": a.severity.value,
                    "message": a.message,
                    "timestamp": a.timestamp
                }
                for a in self.alerts.get_active_alerts()
            ]
        }

    def register_websocket(self, websocket: object) -> None:
        """Register a WebSocket connection."""
        self._websockets.add(websocket)
        logger.info("[DashboardV2] WebSocket registered (total=%d)", len(self._websockets))

    def unregister_websocket(self, websocket: object) -> None:
        """Unregister a WebSocket connection."""
        self._websockets.discard(websocket)
        logger.info("[DashboardV2] WebSocket unregistered (total=%d)", len(self._websockets))

    def get_snapshot(self) -> dict[str, Any]:
        """Get current dashboard snapshot."""
        return {
            "timestamp": time.time(),
            "metrics": {
                path: [{"t": p.timestamp, "v": p.value} for p in points[-50:]]
                for path, points in self.metrics.get_all_metrics().items()
            },
            "alerts": [
                {
                    "id": a.alert_id,
                    "name": a.name,
                    "severity": a.severity.value,
                    "message": a.message,
                    "acknowledged": a.acknowledged
                }
                for a in self.alerts._alerts[-20:]
            ],
            "active_connections": len(self._websockets)
        }
