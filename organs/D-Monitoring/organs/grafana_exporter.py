"""
---
Type: Organ
Layer: L4
Domain: D-Monitoring
Status: ACTIVE
Updated: 2026-03-21
Authority: 5
Keywords: [grafana, dashboard, json, observability, prometheus, visualization]
---

GrafanaExporter — exports D-Monitoring metrics as Grafana JSON dashboard templates.

The exported dashboard is fully self-contained: it references the ``${DS_PROMETHEUS}``
variable so it works out-of-the-box when imported into any Grafana instance
with a configured Prometheus data source.

Generated panels
---------------
- SLO Compliance (gauge)
- P50 / P95 / P99 Latency (time series)
- Error Rate (time series)
- Request Throughput (time series)
- EU Token Consumption (time series)
- Active Alerts by Severity (stat)
- Daemon Uptime (stat)
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from typing import Any

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane


# ---------------------------------------------------------------------------
# Panel builder helpers
# ---------------------------------------------------------------------------

_DS_VAR = "${DS_PROMETHEUS}"
_PROM_NS = "bos"


def _uid() -> str:
    return uuid.uuid4().hex[:8]


def _now_iso() -> str:
    return datetime.now(tz=UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


# ---------------------------------------------------------------------------
# Individual panel builders
# ---------------------------------------------------------------------------

def _build_slo_panel() -> dict[str, Any]:
    return {
        "title": "SLO Compliance %",
        "type": "gauge",
        "gridPos": {"h": 8, "w": 8, "x": 0, "y": 0},
        "id": _uid(),
        "targets": [
            {
                "expr": f'100 * (1 - (sum(rate({_PROM_NS}_http_requests_total{{status_code=~"5.."}}[5m])) / sum(rate({_PROM_NS}_http_requests_total[5m]))))',
                "refId": "A",
                "datasource": {"type": "prometheus", "uid": _DS_VAR},
            }
        ],
        "fieldConfig": {
            "defaults": {
                "min": 0, "max": 100, "thresholds": {
                    "mode": "absolute",
                    "steps": [
                        {"color": "red", "value": None},
                        {"color": "orange", "value": 90},
                        {"color": "green", "value": 99},
                    ],
                },
                "unit": "percent",
            }
        },
        "options": {"orientation": "auto", "showThresholdLabels": False, "showThresholdMarkers": True},
    }


def _build_latency_panel(percentile: str) -> dict[str, Any]:
    field = f"p{percentile}_ms"
    expr = f"{_PROM_NS}_http_request_duration_seconds{{{field}=~\".+\"}} * 1000"
    titles = {"50": "P50 Latency", "95": "P95 Latency", "99": "P99 Latency"}
    colors = {"50": "#579afa", "95": "#ff9830", "99": "#f74e4e"}
    return {
        "title": titles.get(percentile, f"P{percentile} Latency"),
        "type": "timeseries",
        "gridPos": {"h": 8, "w": 8, "x": int(percentile) // 50 * 8, "y": 0},
        "id": _uid(),
        "targets": [
            {
                "expr": expr,
                "legendFormat": "{{endpoint}}",
                "refId": "A",
                "datasource": {"type": "prometheus", "uid": _DS_VAR},
            }
        ],
        "fieldConfig": {
            "defaults": {
                "unit": "ms",
                "custom": {"lineWidth": 2, "color": {"mode": "palette-classic"}},
                "thresholds": {
                    "mode": "absolute",
                    "steps": [
                        {"color": "green", "value": None},
                        {"color": "yellow", "value": 500},
                        {"color": "red", "value": 1000},
                    ],
                },
            }
        },
    }


def _build_error_rate_panel() -> dict[str, Any]:
    return {
        "title": "Error Rate %",
        "type": "timeseries",
        "gridPos": {"h": 8, "w": 12, "x": 0, "y": 8},
        "id": _uid(),
        "targets": [
            {
                "expr": f'100 * sum(rate({_PROM_NS}_http_requests_total{{status_code=~"5.."}}[5m])) / sum(rate({_PROM_NS}_http_requests_total[5m]))',
                "legendFormat": "5xx Error Rate %",
                "refId": "A",
                "datasource": {"type": "prometheus", "uid": _DS_VAR},
            },
            {
                "expr": f'100 * sum(rate({_PROM_NS}_http_requests_total{{status_code=~"4.."}}[5m])) / sum(rate({_PROM_NS}_http_requests_total[5m]))',
                "legendFormat": "4xx Error Rate %",
                "refId": "B",
                "datasource": {"type": "prometheus", "uid": _DS_VAR},
            },
        ],
        "fieldConfig": {
            "defaults": {
                "unit": "percent",
                "custom": {"lineWidth": 2},
                "thresholds": {
                    "mode": "absolute",
                    "steps": [
                        {"color": "green", "value": None},
                        {"color": "orange", "value": 5},
                        {"color": "red", "value": 15},
                    ],
                },
            }
        },
    }


def _build_throughput_panel() -> dict[str, Any]:
    return {
        "title": "Request Throughput (req/s)",
        "type": "timeseries",
        "gridPos": {"h": 8, "w": 12, "x": 12, "y": 8},
        "id": _uid(),
        "targets": [
            {
                "expr": f"sum(rate({_PROM_NS}_http_requests_total[5m])) by (endpoint)",
                "legendFormat": "{{endpoint}}",
                "refId": "A",
                "datasource": {"type": "prometheus", "uid": _DS_VAR},
            }
        ],
        "fieldConfig": {
            "defaults": {
                "unit": "reqps",
                "custom": {"lineWidth": 2},
            }
        },
    }


def _build_eu_panel() -> dict[str, Any]:
    return {
        "title": "EU Token Consumption",
        "type": "timeseries",
        "gridPos": {"h": 8, "w": 12, "x": 0, "y": 16},
        "id": _uid(),
        "targets": [
            {
                "expr": f"rate({_PROM_NS}_eu_spent_total[5m])",
                "legendFormat": "EU spent/s",
                "refId": "A",
                "datasource": {"type": "prometheus", "uid": _DS_VAR},
            },
            {
                "expr": f"{_PROM_NS}_eu_balance",
                "legendFormat": "EU Balance",
                "refId": "B",
                "datasource": {"type": "prometheus", "uid": _DS_VAR},
            },
        ],
        "fieldConfig": {
            "defaults": {
                "unit": "short",
                "custom": {"lineWidth": 2},
            }
        },
    }


def _build_uptime_panel() -> dict[str, Any]:
    return {
        "title": "Daemon Uptime",
        "type": "stat",
        "gridPos": {"h": 4, "w": 6, "x": 0, "y": 24},
        "id": _uid(),
        "targets": [
            {
                "expr": f"{_PROM_NS}_daemon_uptime_seconds",
                "legendFormat": "Uptime",
                "refId": "A",
                "datasource": {"type": "prometheus", "uid": _DS_VAR},
            }
        ],
        "fieldConfig": {
            "defaults": {
                "unit": "s",
                "thresholds": {
                    "mode": "absolute",
                    "steps": [
                        {"color": "green", "value": None},
                    ],
                },
            }
        },
        "options": {"colorMode": "value", "graphMode": "area"},
    }


def _build_active_alerts_panel() -> dict[str, Any]:
    return {
        "title": "Active Alerts",
        "type": "stat",
        "gridPos": {"h": 4, "w": 6, "x": 6, "y": 24},
        "id": _uid(),
        "targets": [
            {
                "expr": f"{_PROM_NS}_alert_count",
                "legendFormat": "Active Alerts",
                "refId": "A",
                "datasource": {"type": "prometheus", "uid": _DS_VAR},
            }
        ],
        "fieldConfig": {
            "defaults": {
                "thresholds": {
                    "mode": "absolute",
                    "steps": [
                        {"color": "green", "value": None},
                        {"color": "yellow", "value": 1},
                        {"color": "red", "value": 5},
                    ],
                },
            }
        },
    }


def _build_memory_panel() -> dict[str, Any]:
    return {
        "title": "Process Memory (RSS)",
        "type": "timeseries",
        "gridPos": {"h": 8, "w": 12, "x": 12, "y": 16},
        "id": _uid(),
        "targets": [
            {
                "expr": f"{_PROM_NS}_process_resident_memory_bytes / 1024 / 1024",
                "legendFormat": "RSS (MB)",
                "refId": "A",
                "datasource": {"type": "prometheus", "uid": _DS_VAR},
            }
        ],
        "fieldConfig": {
            "defaults": {
                "unit": "decibytes",
                "custom": {"lineWidth": 2},
            }
        },
    }


# ---------------------------------------------------------------------------
# GrafanaExporter
# ---------------------------------------------------------------------------

PANEL_BUILDERS: list[tuple[str, callable]] = [
    ("SLO Compliance", _build_slo_panel),
    ("P50 Latency", lambda: _build_latency_panel("50")),
    ("P95 Latency", lambda: _build_latency_panel("95")),
    ("P99 Latency", lambda: _build_latency_panel("99")),
    ("Error Rate", _build_error_rate_panel),
    ("Throughput", _build_throughput_panel),
    ("EU Consumption", _build_eu_panel),
    ("Uptime", _build_uptime_panel),
    ("Active Alerts", _build_active_alerts_panel),
    ("Memory RSS", _build_memory_panel),
]


class GrafanaExporter(BaseMembrane):
    """Exports D-Monitoring metrics as a Grafana JSON dashboard template.

    The resulting JSON can be imported directly into Grafana via
    "Dashboards → Import".  All panels reference ``${DS_PROMETHEUS}``
    as the data source variable.

    Args:
        dashboard_title: Display name of the dashboard.
        ds_variable: Data source variable name (default: ``${DS_PROMETHEUS}``).
    """

    def __init__(
        self,
        dashboard_title: str = "B-OS D-Monitoring",
        ds_variable: str = "${DS_PROMETHEUS}",
    ) -> None:
        super().__init__(metadata_path="organs/D-Monitoring/organs/grafana_exporter.py")
        self.dashboard_title = dashboard_title
        self._ds_var = ds_variable

    def export(self) -> dict[str, Any]:
        """Return the complete Grafana dashboard JSON model.

        Returns:
            A JSON-serializable dict conforming to the Grafana dashboard schema.
        """
        panels = [builder() for _, builder in PANEL_BUILDERS]

        return {
            "annotations": {
                "list": [
                    {
                        "builtIn": 1,
                        "datasource": {"type": "grafana", "uid": "-- Grafana --"},
                        "enable": True,
                        "hide": True,
                        "iconColor": "rgba(0, 211, 255, 1)",
                        "name": "Annotations & Alerts",
                        "type": "dashboard",
                    }
                ]
            },
            "editable": True,
            "fiscalYearStartMonth": 0,
            "graphTooltip": 0,
            "id": None,
            "links": [],
            "liveNow": False,
            "panels": panels,
            "refresh": "10s",
            "schemaVersion": 38,
            "style": "dark",
            "tags": ["bos", "monitoring", "observability"],
            "templating": {
                "list": [
                    {
                        "current": {},
                        "hide": 0,
                        "includeAll": False,
                        "label": "Prometheus",
                        "multi": False,
                        "name": "DS_PROMETHEUS",
                        "options": [],
                        "query": "prometheus",
                        "queryValue": "",
                        "refresh": 1,
                        "regex": "",
                        "skipUrlSync": False,
                        "type": "datasource",
                    }
                ]
            },
            "time": {"from": "now-1h", "to": "now"},
            "timepicker": {},
            "timezone": "browser",
            "title": self.dashboard_title,
            "uid": "bos-d-monitoring-" + _uid(),
            "version": 1,
            "weekStart": "",
        }

    def export_json(self, indent: int = 2) -> str:
        """Return the Grafana dashboard as a formatted JSON string.

        Args:
            indent: JSON indentation spaces (default 2). Use 0 for compact.

        Returns:
            Multi-line (or compact) JSON string of the dashboard.
        """
        import json
        return json.dumps(self.export(), indent=indent if indent else None)
