from __future__ import annotations

"""
---
Type: Organ
Layer: L3
Domain: D-Monitoring
Status: ACTIVE
Version: 2.0.0
Summary: Dashboard V2 integration with existing Web Dashboard
Authority: D-Monitoring/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Web Dashboard Integration ≡ Dashboard
# 内涵 ≝ {Web, Dashboard, Integration}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, WebDashboardIntegration)}
# 功能 ⊢ {Web_Dashboard, Dashboard_Integration, Integration_Init}
# =============================================================================



import logging

try:
    from fastapi import APIRouter, FastAPI, Request, WebSocket, WebSocketDisconnect  # noqa: F401
    from fastapi.responses import HTMLResponse, JSONResponse
    FASTAPI_AVAILABLE = True
except ImportError:
    FASTAPI_AVAILABLE = False

from .alert_engine import AlertRule, AlertSeverity
from .dashboard_v2 import DashboardV2
from .frontend_components import DashboardFrontend

logger = logging.getLogger(__name__)


class WebDashboardIntegration:
    """Integrate Dashboard V2 with existing Web Dashboard.

    Features:
    1. WebSocket endpoint for real-time updates
    2. REST API for metrics and alerts
    3. Default alert rules
    4. Organ metric collectors
    """

    def __init__(self, dashboard_v2: DashboardV2 | None = None) -> None:
        self.dashboard = dashboard_v2 or DashboardV2()
        self.frontend = DashboardFrontend()
        self._started = False

    async def start(self) -> None:
        """Start Dashboard V2 services."""
        if self._started:
            return

        # Register default organ collectors
        self._register_organ_collectors()

        # Register default alert rules
        self._register_default_alert_rules()

        # Start dashboard
        await self.dashboard.start()
        self._started = True
        logger.info("[WebDashboardIntegration] Started")

    async def stop(self) -> None:
        """Stop Dashboard V2 services."""
        if not self._started:
            return

        await self.dashboard.stop()
        self._started = False
        logger.info("[WebDashboardIntegration] Stopped")

    def _register_organ_collectors(self) -> None:
        """Register metric collectors for all organs."""
        # D-Execution metrics
        self.dashboard.metrics.register_collector("D-Execution", self._collect_execution_metrics)

        # D-Harvest metrics
        self.dashboard.metrics.register_collector("D-Harvest", self._collect_harvest_metrics)

        # D-Gateway metrics
        self.dashboard.metrics.register_collector("D-Gateway", self._collect_gateway_metrics)

        # D-Voice metrics
        self.dashboard.metrics.register_collector("D-Voice", self._collect_voice_metrics)

        logger.info("[WebDashboardIntegration] Registered organ collectors")

    def _register_default_alert_rules(self) -> None:
        """Register default alert rules."""
        rules = [
            AlertRule(
                rule_id="cpu-high",
                name="CPU Usage High",
                metric_path="D-Execution/cpu_usage",
                operator=">",
                threshold=80.0,
                severity=AlertSeverity.WARNING
            ),
            AlertRule(
                rule_id="memory-high",
                name="Memory Usage High",
                metric_path="D-Execution/memory_usage",
                operator=">",
                threshold=85.0,
                severity=AlertSeverity.WARNING
            ),
            AlertRule(
                rule_id="harvest-failures",
                name="Harvest Failure Rate High",
                metric_path="D-Harvest/failure_rate",
                operator=">",
                threshold=0.1,
                severity=AlertSeverity.WARNING
            ),
            AlertRule(
                rule_id="gateway-errors",
                name="Gateway Error Rate High",
                metric_path="D-Gateway/error_rate",
                operator=">",
                threshold=0.05,
                severity=AlertSeverity.CRITICAL
            ),
        ]

        for rule in rules:
            self.dashboard.alerts.register_rule(rule)

        logger.info("[WebDashboardIntegration] Registered %d alert rules", len(rules))

    def _collect_execution_metrics(self) -> dict[str, float]:
        """Collect D-Execution metrics."""
        try:
            import psutil
            return {
                "cpu_usage": psutil.cpu_percent(interval=0.1),
                "memory_usage": psutil.virtual_memory().percent,
                "disk_usage": psutil.disk_usage('/').percent,
            }
        except ImportError:
            # Fallback if psutil not available
            return {
                "cpu_usage": 0.0,
                "memory_usage": 0.0,
                "disk_usage": 0.0,
            }

    def _collect_harvest_metrics(self) -> dict[str, float]:
        """Collect D-Harvest metrics."""
        # Placeholder - in production would query actual harvest system
        return {
            "queue_depth": 0.0,
            "success_rate": 0.95,
            "failure_rate": 0.05,
            "throughput": 0.0,
        }

    def _collect_gateway_metrics(self) -> dict[str, float]:
        """Collect D-Gateway metrics."""
        # Placeholder - in production would query actual gateway system
        return {
            "active_connections": 0.0,
            "request_rate": 0.0,
            "error_rate": 0.0,
            "latency_ms": 0.0,
        }

    def _collect_voice_metrics(self) -> dict[str, float]:
        """Collect D-Voice metrics."""
        # Placeholder - in production would query actual voice system
        return {
            "recognition_accuracy": 0.89,
            "active_sessions": 0.0,
            "processing_latency_ms": 0.0,
        }

    def get_router(self) -> object:
        """Get FastAPI router with Dashboard V2 endpoints."""
        if not FASTAPI_AVAILABLE:
            raise ImportError("FastAPI is required for Web Dashboard integration")

        from fastapi import APIRouter, WebSocketDisconnect

        router = APIRouter(prefix="/dashboard-v2", tags=["dashboard-v2"])

        @router.get("/", response_class=HTMLResponse)
        async def dashboard_page() -> str:
            """Serve Dashboard V2 HTML page."""
            return self.frontend.get_dashboard_html()

        @router.websocket("/ws")
        async def websocket_endpoint(websocket: WebSocket) -> None:
            """WebSocket endpoint for real-time updates."""
            await websocket.accept()
            self.dashboard.register_websocket(websocket)

            # Send initial snapshot
            snapshot = self.dashboard.get_snapshot()
            await websocket.send_json(snapshot)

            try:
                while True:
                    # Keep connection alive and handle client messages
                    data = await websocket.receive_json()

                    if data.get("action") == "ping":
                        await websocket.send_json({"type": "pong"})
                    elif data.get("action") == "get_snapshot":
                        snapshot = self.dashboard.get_snapshot()
                        await websocket.send_json(snapshot)
                    elif data.get("action") == "ack_alert":
                        alert_id = data.get("alert_id")
                        if alert_id:
                            self.dashboard.alerts.acknowledge_alert(alert_id)
                            await websocket.send_json({"type": "alert_acknowledged", "id": alert_id})

            except WebSocketDisconnect:
                self.dashboard.unregister_websocket(websocket)
            except (OSError, ValueError, KeyError) as e:
                logger.error("[WebSocket] Error: %s", str(e))
                self.dashboard.unregister_websocket(websocket)

        @router.get("/api/metrics")
        async def get_metrics() -> dict[str, object]:
            """Get current metrics snapshot."""
            return self.dashboard.get_snapshot()

        @router.get("/api/alerts")
        async def get_alerts(active_only: bool = True, severity: str | None = None) -> dict[str, list[dict[str, object]]]:
            """Get alerts."""
            sev = AlertSeverity(severity) if severity else None
            alerts = self.dashboard.alerts.get_active_alerts(sev) if active_only else self.dashboard.alerts._alerts
            return {
                "alerts": [
                    {
                        "id": a.alert_id,
                        "name": a.name,
                        "severity": a.severity.value,
                        "message": a.message,
                        "metric_value": a.metric_value,
                        "threshold": a.threshold,
                        "timestamp": a.timestamp,
                        "acknowledged": a.acknowledged
                    }
                    for a in alerts
                ]
            }

        @router.post("/api/alerts/acknowledge")
        async def acknowledge_alert(request: Request) -> dict[str, object] | JSONResponse:
            """Acknowledge an alert."""
            data = await request.json()
            alert_id = data.get("alert_id")
            if not alert_id:
                return JSONResponse({"error": "alert_id required"}, status_code=400)

            success = self.dashboard.alerts.acknowledge_alert(alert_id)
            return {"success": success}

        @router.post("/api/alerts/rules")
        async def create_alert_rule(request: Request) -> dict[str, object]:
            """Create a new alert rule."""
            data = await request.json()

            rule = AlertRule(
                rule_id=data["rule_id"],
                name=data["name"],
                metric_path=data["metric_path"],
                operator=data["operator"],
                threshold=data["threshold"],
                severity=AlertSeverity(data["severity"]),
                cooldown_seconds=data.get("cooldown_seconds", 300),
                enabled=data.get("enabled", True)
            )

            self.dashboard.alerts.register_rule(rule)
            return {"success": True, "rule_id": rule.rule_id}

        return router


# Singleton instance
_integration_instance: WebDashboardIntegration | None = None


def get_dashboard_integration() -> WebDashboardIntegration:
    """Get or create the singleton dashboard integration instance."""
    global _integration_instance
    if _integration_instance is None:
        _integration_instance = WebDashboardIntegration()
    return _integration_instance
