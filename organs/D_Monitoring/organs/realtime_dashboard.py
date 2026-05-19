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
# Realtime Dashboard ≡ Dashboard
# 内涵 ≝ {Realtime, Dashboard}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, RealtimeDashboard)}
# 功能 ⊢ {Realtime_Dashboard, Init_Realtime, Validate_Dashboard}
# =============================================================================

"""
---
Type: Organ
Layer: L4
Domain: D-Monitoring
Status: ACTIVE
Updated: 2026-03-17
Authority: 5
Keywords: [monitoring, dashboard, realtime, websocket, metrics, visualization]
---

Real-time monitoring dashboard with WebSocket push and metric aggregation.

Provides real-time monitoring capabilities:
- WebSocket server for live metric streaming
- Time-window metric aggregation (P50/P95/P99)
- Visualization data interfaces
- Multi-client subscription support
- Configurable refresh rates and data resolution
"""


import asyncio
import json
import logging
import sqlite3
import time
from collections import deque
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from nucleus.Z_Microkernel.utilities.sqlite_utils import managed_connection

if TYPE_CHECKING:
    pass

logger = logging.getLogger(__name__)
_REALTIME_DASHBOARD_RUNTIME_ERRORS = (OSError, RuntimeError, TimeoutError, sqlite3.Error)

# Database schema for time-series cache
_DDL = """
CREATE TABLE IF NOT EXISTS metrics_cache (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    endpoint TEXT NOT NULL,
    timestamp REAL NOT NULL,
    latency_p50 REAL,
    latency_p95 REAL,
    latency_p99 REAL,
    success_rate REAL,
    error_count INTEGER,
    sample_count INTEGER,
    UNIQUE(endpoint, timestamp)
);

CREATE INDEX IF NOT EXISTS idx_metrics_cache_endpoint
ON metrics_cache(endpoint, timestamp DESC);

CREATE TABLE IF NOT EXISTS dashboard_subscriptions (
    client_id TEXT NOT NULL,
    endpoint TEXT NOT NULL,
    subscribed_at REAL NOT NULL,
    PRIMARY KEY (client_id, endpoint)
);
"""


@dataclass
class MetricSnapshot:
    """A single metric snapshot for visualization."""

    endpoint: str
    timestamp: float
    latency_p50: float
    latency_p95: float
    latency_p99: float
    success_rate: float
    error_count: int
    sample_count: int

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return asdict(self)

    def to_json(self) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict())


@dataclass
class DashboardConfig:
    """Configuration for the real-time dashboard.

    Attributes:
        db_path: Path to SQLite database for metric cache
        ws_port: WebSocket server port
        ws_host: WebSocket server host
        aggregation_window: Time window for aggregation (seconds)
        push_interval: Metric push interval (milliseconds)
        max_subscriptions: Maximum concurrent subscriptions
        retention_hours: Data retention period in hours
    """

    db_path: str = "data/db/organs/monitoring/dashboard.db"
    ws_port: int = 8765
    ws_host: str = "0.0.0.0"
    aggregation_window: int = 60  # 1 minute
    push_interval: int = 1000  # 1 second
    max_subscriptions: int = 100
    retention_hours: int = 24


class RealtimeDashboard(BaseMembrane):
    """Real-time monitoring dashboard with WebSocket push.

    Provides live metric streaming and aggregation for monitoring dashboards.

    Example:
        >>> dashboard = RealtimeDashboard()
        >>> await dashboard.start()
        >>> # Now clients can connect via WebSocket
        >>> # ws://localhost:8765/dashboard
    """

    def __init__(self, config: DashboardConfig | None = None) -> None:
        """Initialize the real-time dashboard.

        Args:
            config: Dashboard configuration. If None, uses defaults.
        """
        super().__init__(metadata_path="organs/D-Monitoring/organs/realtime_dashboard.py")
        self._config = config or DashboardConfig()
        self._db_path = self._config.db_path
        Path(self._db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

        # WebSocket server state
        self._ws_server: Any = None
        self._running = False
        self._clients: dict[str, set[str]] = {}  # client_id -> set of endpoints
        self._client_queues: dict[str, asyncio.Queue] = {}

        # In-memory metric cache for fast access
        self._metric_cache: dict[str, deque[MetricSnapshot]] = {}
        self._cache_lock = asyncio.Lock()

        # Background tasks
        self._aggregation_task: asyncio.Task[None] | None = None
        self._cleanup_task: asyncio.Task[None] | None = None

    # ------------------------------------------------------------------
    # Database initialization
    # ------------------------------------------------------------------

    def _init_db(self) -> None:
        """Initialize the database schema."""
        with managed_connection(sqlite3.connect(self._db_path)) as conn:
            conn.executescript(_DDL)

    def _conn(self) -> object:
        """Get a managed database connection."""
        return managed_connection(sqlite3.connect(self._db_path))

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    async def start(self) -> None:
        """Start the WebSocket server and background tasks.

        Raises:
            RuntimeError: If the dashboard is already running.
        """
        if self._running:
            raise RuntimeError("Dashboard already running")

        self._running = True

        # Start WebSocket server
        await self._start_ws_server()

        # Start background tasks
        self._aggregation_task = asyncio.create_task(self._aggregation_loop())
        self._cleanup_task = asyncio.create_task(self._cleanup_loop())

        logger.info(
            "Real-time dashboard started: ws://%s:%d",
            self._config.ws_host,
            self._config.ws_port,
        )

    async def stop(self) -> None:
        """Stop the dashboard and cleanup resources."""
        self._running = False

        # Cancel background tasks
        if self._aggregation_task:
            self._aggregation_task.cancel()
        if self._cleanup_task:
            self._cleanup_task.cancel()

        # Close WebSocket server
        if self._ws_server:
            await self._ws_server.close()

        # Close all client connections
        for _client_id, queue in self._client_queues.items():
            await queue.put(None)  # Signal closure

        self._clients.clear()
        self._client_queues.clear()

        logger.info("Real-time dashboard stopped")

    async def subscribe(
        self,
        client_id: str,
        endpoints: list[str] | None = None,
    ) -> None:
        """Subscribe a client to metric updates.

        Args:
            client_id: Unique client identifier
            endpoints: List of endpoints to monitor. If None, monitors all.
        """
        if len(self._clients) >= self._config.max_subscriptions:
            raise RuntimeError("Maximum subscriptions reached")

        async with self._cache_lock:
            if client_id not in self._clients:
                self._clients[client_id] = set()
                self._client_queues[client_id] = asyncio.Queue()

            if endpoints:
                self._clients[client_id].update(endpoints)
            else:
                # Subscribe to all endpoints
                self._clients[client_id].update(self._metric_cache.keys())

        # Record subscription in database
        now = time.time()
        with self._conn() as conn:
            for endpoint in self._clients[client_id]:
                conn.execute(
                    "INSERT OR REPLACE INTO dashboard_subscriptions "
                    "(client_id, endpoint, subscribed_at) VALUES (?, ?, ?)",
                    (client_id, endpoint, now),
                )

        logger.info(
            "Client %s subscribed to %d endpoints", client_id, len(self._clients[client_id])
        )

    async def unsubscribe(self, client_id: str) -> None:
        """Unsubscribe a client from metric updates.

        Args:
            client_id: Client identifier to unsubscribe
        """
        async with self._cache_lock:
            self._clients.pop(client_id, None)
            self._client_queues.pop(client_id, None)

        # Remove from database
        with self._conn() as conn:
            conn.execute(
                "DELETE FROM dashboard_subscriptions WHERE client_id = ?",
                (client_id,),
            )

        logger.info("Client %s unsubscribed", client_id)

    async def publish_metric(self, snapshot: MetricSnapshot) -> None:
        """Publish a metric snapshot to subscribers.

        Args:
            snapshot: Metric snapshot to publish
        """
        async with self._cache_lock:
            # Update in-memory cache
            if snapshot.endpoint not in self._metric_cache:
                self._metric_cache[snapshot.endpoint] = deque(
                    maxlen=self._config.retention_hours * 60
                )
            self._metric_cache[snapshot.endpoint].append(snapshot)

            # Persist to database
            await asyncio.to_thread(self._persist_snapshot, snapshot)

        # Push to subscribed clients
        await self._push_to_subscribers(snapshot)

    def get_metrics(
        self,
        endpoint: str,
        window_minutes: int = 5,
    ) -> list[MetricSnapshot]:
        """Get metric snapshots for an endpoint.

        Args:
            endpoint: The endpoint to query
            window_minutes: Time window in minutes

        Returns:
            List of MetricSnapshot objects
        """
        window_start = time.time() - window_minutes * 60

        # Try in-memory cache first (no async lock needed for read)
        if endpoint in self._metric_cache:
            cached = [s for s in self._metric_cache[endpoint] if s.timestamp >= window_start]
            if cached:
                return cached

        # Fall back to database
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT endpoint, timestamp, latency_p50, latency_p95, latency_p99, "
                "success_rate, error_count, sample_count "
                "FROM metrics_cache "
                "WHERE endpoint = ? AND timestamp >= ? "
                "ORDER BY timestamp DESC",
                (endpoint, window_start),
            ).fetchall()

        return [
            MetricSnapshot(
                endpoint=row[0],
                timestamp=row[1],
                latency_p50=row[2] or 0.0,
                latency_p95=row[3] or 0.0,
                latency_p99=row[4] or 0.0,
                success_rate=row[5] or 0.0,
                error_count=row[6] or 0,
                sample_count=row[7] or 0,
            )
            for row in rows
        ]

    def get_all_endpoints(self) -> list[str]:
        """Get list of all endpoints with metrics.

        Returns:
            List of endpoint strings
        """
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT DISTINCT endpoint FROM metrics_cache ORDER BY endpoint"
            ).fetchall()
        return [row[0] for row in rows]

    # ------------------------------------------------------------------
    # Private methods
    # ------------------------------------------------------------------

    async def _start_ws_server(self) -> None:
        """Start the WebSocket server."""
        try:
            import websockets
        except ImportError:
            logger.warning("websockets not available — WebSocket server disabled")
            return

        async def handler(websocket: object) -> None:
            """Handle WebSocket client connection."""
            client_id = f"ws_{id(websocket)}"
            logger.info("WebSocket client connected: %s", client_id)

            try:
                # Subscribe client to all endpoints
                await self.subscribe(client_id)

                # Send initial data
                await self._send_initial_data(websocket, client_id)

                # Handle incoming messages
                async for message in websocket:
                    await self._handle_client_message(client_id, message)

            except Exception:
                logger.exception("WebSocket handler error for client %s", client_id)
            finally:
                await self.unsubscribe(client_id)
                logger.info("WebSocket client disconnected: %s", client_id)

        self._ws_server = await websockets.serve(
            handler,
            self._config.ws_host,
            self._config.ws_port,
        )

    async def _send_initial_data(self, websocket: object, client_id: str) -> None:
        """Send initial metric data to a newly connected client."""
        endpoints = self._clients.get(client_id, set())

        for endpoint in endpoints:
            snapshots = self.get_metrics(endpoint, window_minutes=5)
            for snapshot in snapshots:
                try:
                    await websocket.send(snapshot.to_json())
                except _REALTIME_DASHBOARD_RUNTIME_ERRORS:
                    logger.exception("Failed to send snapshot to client %s", client_id)
                    break

    async def _handle_client_message(self, client_id: str, message: str) -> None:
        """Handle a message from a WebSocket client."""
        try:
            data = json.loads(message)
            action = data.get("action")

            if action == "subscribe":
                endpoints = data.get("endpoints", [])
                await self.subscribe(client_id, endpoints)
            elif action == "unsubscribe":
                await self.unsubscribe(client_id)
            elif action == "ping":
                # Respond to ping with pong
                queue = self._client_queues.get(client_id)
                if queue:
                    await queue.put('{"action":"pong"}')

        except json.JSONDecodeError:
            logger.warning("Invalid JSON from client %s: %s", client_id, message)

    async def _aggregation_loop(self) -> None:
        """Background task to aggregate and push metrics."""
        while self._running:
            try:
                # Aggregate metrics for each endpoint
                endpoints = self.get_all_endpoints()

                for endpoint in endpoints:
                    # Compute aggregated snapshot
                    snapshot = await asyncio.to_thread(
                        self._aggregate_endpoint,
                        endpoint,
                    )
                    if snapshot:
                        await self.publish_metric(snapshot)

                # Wait for next interval
                await asyncio.sleep(self._config.push_interval / 1000.0)

            except asyncio.CancelledError:
                break
            except _REALTIME_DASHBOARD_RUNTIME_ERRORS:
                logger.exception("Error in aggregation loop")
                await asyncio.sleep(5)

    async def _cleanup_loop(self) -> None:
        """Background task to cleanup old data."""
        while self._running:
            try:
                # Cleanup old snapshots
                cutoff = time.time() - (self._config.retention_hours * 3600)

                with self._conn() as conn:
                    conn.execute(
                        "DELETE FROM metrics_cache WHERE timestamp < ?",
                        (cutoff,),
                    )

                # Wait before next cleanup
                await asyncio.sleep(3600)  # Run hourly

            except asyncio.CancelledError:
                break
            except Exception:
                logger.exception("Error in cleanup loop")
                await asyncio.sleep(300)  # Retry in 5 minutes

    def _aggregate_endpoint(self, endpoint: str) -> MetricSnapshot | None:
        """Aggregate metrics for a single endpoint."""
        window_start = time.time() - self._config.aggregation_window

        with self._conn() as conn:
            # Query metrics from the main metrics table
            rows = conn.execute(
                "SELECT latency_ms, success FROM metrics WHERE endpoint = ? AND recorded_at >= ?",
                (endpoint, window_start),
            ).fetchall()

        if not rows:
            return None

        # Compute percentiles
        latencies = sorted(r[0] for r in rows)
        n = len(latencies)

        p50_idx = int(n * 0.5)
        p95_idx = int(n * 0.95)
        p99_idx = int(n * 0.99)

        success_count = sum(1 for r in rows if r[1] == 1)
        error_count = n - success_count

        return MetricSnapshot(
            endpoint=endpoint,
            timestamp=time.time(),
            latency_p50=latencies[p50_idx],
            latency_p95=latencies[p95_idx],
            latency_p99=latencies[p99_idx],
            success_rate=success_count / n if n > 0 else 0.0,
            error_count=error_count,
            sample_count=n,
        )

    def _persist_snapshot(self, snapshot: MetricSnapshot) -> None:
        """Persist a metric snapshot to the database."""
        with self._conn() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO metrics_cache "
                "(endpoint, timestamp, latency_p50, latency_p95, latency_p99, "
                "success_rate, error_count, sample_count) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    snapshot.endpoint,
                    snapshot.timestamp,
                    snapshot.latency_p50,
                    snapshot.latency_p95,
                    snapshot.latency_p99,
                    snapshot.success_rate,
                    snapshot.error_count,
                    snapshot.sample_count,
                ),
            )

    async def _push_to_subscribers(self, snapshot: MetricSnapshot) -> None:
        """Push a metric snapshot to subscribed clients."""
        async with self._cache_lock:
            subscribers = [
                (client_id, self._clients.get(client_id, set()))
                for client_id in self._clients.keys()
            ]

        for client_id, endpoints in subscribers:
            if not endpoints or snapshot.endpoint in endpoints:
                queue = self._client_queues.get(client_id)
                if queue:
                    try:
                        await queue.put(snapshot.to_json())
                    except asyncio.QueueFull:
                        logger.warning("Queue full for client %s", client_id)

    # ------------------------------------------------------------------
    # Visualization data interfaces
    # ------------------------------------------------------------------

    def get_timeseries_data(
        self,
        endpoint: str,
        window_minutes: int = 60,
        granularity_seconds: int = 60,
    ) -> dict[str, list]:
        """Get time-series data for visualization.

        Args:
            endpoint: The endpoint to query
            window_minutes: Time window in minutes
            granularity_seconds: Data granularity in seconds

        Returns:
            Dictionary with timestamps and metric values
        """
        snapshots = self.get_metrics(endpoint, window_minutes)

        # Downsample to requested granularity
        timestamps = []
        p50_data = []
        p95_data = []
        p99_data = []
        success_rate_data = []

        for snapshot in snapshots:
            timestamps.append(snapshot.timestamp)
            p50_data.append(snapshot.latency_p50)
            p95_data.append(snapshot.latency_p95)
            p99_data.append(snapshot.latency_p99)
            success_rate_data.append(snapshot.success_rate * 100)

        return {
            "timestamps": timestamps,
            "latency_p50": p50_data,
            "latency_p95": p95_data,
            "latency_p99": p99_data,
            "success_rate": success_rate_data,
        }

    def get_summary_stats(self) -> dict[str, Any]:
        """Get summary statistics across all endpoints.

        Returns:
            Dictionary with summary statistics
        """
        endpoints = self.get_all_endpoints()

        total_samples = 0
        total_errors = 0
        endpoint_count = len(endpoints)

        for endpoint in endpoints:
            snapshots = self.get_metrics(endpoint, window_minutes=5)
            if snapshots:
                latest = snapshots[0]
                total_samples += latest.sample_count
                total_errors += latest.error_count

        return {
            "endpoint_count": endpoint_count,
            "total_samples": total_samples,
            "total_errors": total_errors,
            "overall_success_rate": (
                (total_samples - total_errors) / total_samples if total_samples > 0 else 0.0
            ),
            "timestamp": time.time(),
        }

    @property
    def is_running(self) -> bool:
        """Check if the dashboard is running."""
        return self._running
