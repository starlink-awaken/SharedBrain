---
Type: API Reference
Layer: L3
Domain: D-Monitoring
Feature: Dashboard 2.0
Status: STABLE
Version: 2.0.0
---

# Dashboard 2.0 API Reference

Real-time monitoring dashboard with WebSocket streaming for B-OS system metrics.

## Overview

Dashboard 2.0 provides a unified view of system health across all B-OS organs with:
- Real-time metric collection and visualization
- Intelligent alerting with configurable rules
- WebSocket-based live updates
- Performance optimized (<10ms load time)

## Base URL

```
http://localhost:7420/dashboard-v2/
```

## Authentication

Dashboard 2.0 uses the standard B-OS authentication mechanism. Include the session token in request headers:

```http
Authorization: Bearer <session_token>
```

## Runtime Error / Approval Contract

Dashboard-adjacent callers that consume control-plane or governance responses must branch on the runtime `status` field:

- `success` — normal successful response
- `approval_required` — render an action-required/pending-decision state
- `error` — render a denied, invalid, or degraded state based on `code`, `component`, `detail`, and `severity`

For runtime error taxonomy and the frozen mapping used by approval/dashboard/governance work, see:

- [`docs/99-internal/03-adrs/ADR-015-runtime-error-taxonomy.md`](../../../99-internal/03-adrs/ADR-015-runtime-error-taxonomy.md)

Daemon-backed consumers should prefer the top-level error fields below and only fall back to the nested legacy `error` object for compatibility:

```json
{
  "status": "error",
  "code": "role_policy_denied",
  "message": "runtime policy decision",
  "component": "bos_daemon.rpc",
  "detail": {
    "effect": "deny",
    "role_id": "execution-operator"
  },
  "hint": "Optional operator hint",
  "retryable": false,
  "severity": "error",
  "error": {
    "code": "role_policy_denied",
    "component": "bos_daemon.rpc",
    "message": "runtime policy decision",
    "detail": {
      "effect": "deny",
      "role_id": "execution-operator"
    }
  }
}
```

Approval-gated flows are not errors and should preserve the proposal context:

```json
{
  "status": "approval_required",
  "proposal_id": "proposal-123",
  "approval_type": "operations"
}
```

## HTTP Endpoints

### Get Dashboard Page

```http
GET /dashboard-v2/
```

Returns the main dashboard HTML page with embedded JavaScript for WebSocket connections.

**Response**: `text/html`

---

### Get Current Metrics

```http
GET /dashboard-v2/api/metrics
```

Returns a snapshot of current system metrics from all connected organs.

**Response**: `application/json`

```json
{
  "timestamp": "2026-03-21T15:30:00Z",
  "organs": {
    "D-Execution": {
      "active_tasks": 12,
      "queued_tasks": 3,
      "worker_count": 4,
      "success_rate": 0.98
    },
    "D-Harvest": {
      "sources_active": 5,
      "items_per_minute": 245,
      "success_rate": 0.94
    },
    "D-Gateway": {
      "connections": 8,
      "messages_per_minute": 1200,
      "protocols": ["mcp", "http", "websocket"]
    },
    "D-Voice": {
      "active_sessions": 2,
      "recognition_accuracy": 0.89,
      "avg_latency_ms": 180
    }
  },
  "system": {
    "cpu_percent": 45.2,
    "memory_percent": 62.1,
    "uptime_seconds": 86400
  }
}
```

---

### Get Active Alerts

```http
GET /dashboard-v2/api/alerts
```

Returns all currently active alerts.

**Query Parameters**:
| Parameter | Type | Description |
|-----------|------|-------------|
| `severity` | string | Filter by severity: `critical`, `warning`, `info` |
| `organ` | string | Filter by organ name |

**Response**: `application/json`

```json
{
  "alerts": [
    {
      "id": "alert-001",
      "severity": "warning",
      "organ": "D-Harvest",
      "message": "Source 'twitter-api' rate limit approaching",
      "timestamp": "2026-03-21T15:25:00Z",
      "acknowledged": false
    }
  ],
  "total": 1,
  "critical_count": 0,
  "warning_count": 1
}
```

---

### Acknowledge Alert

```http
POST /dashboard-v2/api/alerts/acknowledge
```

Acknowledges one or more alerts.

**Request Body**: `application/json`

```json
{
  "alert_ids": ["alert-001", "alert-002"],
  "acknowledged_by": "user@example.com"
}
```

**Response**: `application/json`

```json
{
  "acknowledged": ["alert-001", "alert-002"],
  "failed": [],
  "timestamp": "2026-03-21T15:30:00Z"
}
```

---

### Get Alert History

```http
GET /dashboard-v2/api/alerts/history
```

Returns historical alert data.

**Query Parameters**:
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `hours` | integer | 24 | Hours of history to retrieve |
| `severity` | string | all | Filter by severity |

**Response**: `application/json`

---

### Get Performance Metrics

```http
GET /dashboard-v2/api/performance
```

Returns dashboard performance metrics.

**Response**: `application/json`

```json
{
  "load_time_ms": 8.5,
  "snapshot_generation_ms": 2.1,
  "websocket_latency_ms": 15.2,
  "cache_hit_rate": 0.87,
  "active_connections": 5
}
```

---

## WebSocket API

### Connection

```
WS /dashboard-v2/ws
```

Connect to the WebSocket endpoint for real-time updates.

**Protocol**: WebSocket (RFC 6455)  
**Encoding**: JSON

### Message Types

#### Client → Server

**Subscribe to Organ Metrics**:
```json
{
  "action": "subscribe",
  "organs": ["D-Execution", "D-Harvest", "D-Gateway", "D-Voice"]
}
```

**Unsubscribe**:
```json
{
  "action": "unsubscribe",
  "organs": ["D-Voice"]
}
```

**Ping (keepalive)**:
```json
{
  "action": "ping",
  "timestamp": 1711035000000
}
```

---

#### Server → Client

**Metrics Update**:
```json
{
  "type": "metrics",
  "timestamp": "2026-03-21T15:30:00Z",
  "data": {
    "organ": "D-Execution",
    "metrics": {
      "active_tasks": 12,
      "queued_tasks": 3
    }
  }
}
```

**Alert Notification**:
```json
{
  "type": "alert",
  "alert": {
    "id": "alert-003",
    "severity": "critical",
    "organ": "D-Gateway",
    "message": "Connection lost to peer node-5",
    "timestamp": "2026-03-21T15:30:05Z"
  }
}
```

**Pong Response**:
```json
{
  "type": "pong",
  "timestamp": 1711035000000,
  "server_time": 1711035000015
}
```

---

## Python SDK

### DashboardV2 Class

```python
from organs.D_Monitoring.organs.dashboard_v2 import DashboardV2, DashboardConfig

# Initialize
dashboard = DashboardV2(config=DashboardConfig(
    websocket_enabled=True,
    alert_cooldown_seconds=300,
    metrics_retention_hours=24
))

# Start the dashboard
await dashboard.start()

# Get current snapshot
snapshot = dashboard.get_snapshot()
print(f"Active tasks: {snapshot.organs['D-Execution'].active_tasks}")

# Register custom alert rule
dashboard.alert_engine.add_rule(
    name="high_cpu",
    condition=lambda m: m.system.cpu_percent > 80,
    severity="warning",
    cooldown_seconds=600
)
```

### MetricsCollector

```python
from organs.D_Monitoring.organs.dashboard_v2 import MetricsCollector

# Access via dashboard
collector = dashboard.metrics_collector

# Get metrics for specific organ
execution_metrics = collector.get_organ_metrics("D-Execution")

# Get historical data
history = collector.get_metric_history(
    organ="D-Harvest",
    metric="items_per_minute",
    hours=1
)
```

### AlertEngine

```python
from organs.D_Monitoring.organs.dashboard_v2 import AlertEngine, AlertRule

# Access via dashboard
alerts = dashboard.alert_engine

# Acknowledge alert
alerts.acknowledge("alert-001", acknowledged_by="admin@example.com")

# Get active alerts
active = alerts.get_active_alerts(severity="critical")

# Add batch rule
alerts.add_rule(AlertRule(
    name="batch_check",
    condition=lambda m: m.D_Harvest.items_per_minute < 100,
    severity="warning"
))
```

---

## Configuration

### DashboardConfig

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `websocket_enabled` | bool | True | Enable WebSocket streaming |
| `alert_cooldown_seconds` | int | 300 | Minimum time between duplicate alerts |
| `metrics_retention_hours` | int | 24 | How long to retain metric history |
| `max_websocket_connections` | int | 100 | Maximum concurrent WebSocket clients |
| `compression_enabled` | bool | True | Enable response compression |

### Alert Rules Configuration

```yaml
# config/dashboard/alerts.yaml
rules:
  - name: high_cpu_usage
    condition: "system.cpu_percent > 80"
    severity: warning
    cooldown_seconds: 600
    
  - name: harvest_failure
    condition: "D_Harvest.success_rate < 0.9"
    severity: critical
    cooldown_seconds: 300
    
  - name: gateway_disconnect
    condition: "D_Gateway.connections == 0"
    severity: critical
    cooldown_seconds: 60
```

---

## Performance Benchmarks

| Operation | Target | Achieved |
|-----------|--------|----------|
| Dashboard load | <1500ms | <10ms |
| Snapshot generation | <50ms | <2ms |
| WebSocket latency | <100ms | <20ms |
| Metric collection | <100ms | <50ms |

---

## Error Handling

### HTTP Status Codes

| Code | Meaning |
|------|---------|
| 200 | Success |
| 400 | Bad Request - invalid parameters |
| 401 | Unauthorized - invalid or missing token |
| 404 | Not Found - organ or alert not found |
| 429 | Too Many Requests - rate limited |
| 500 | Internal Server Error |

### Error Response Format

```json
{
  "error": {
    "code": "INVALID_PARAMETER",
    "message": "Invalid organ name 'D-Unknown'",
    "details": {
      "valid_organs": ["D-Execution", "D-Harvest", "D-Gateway", "D-Voice"]
    }
  }
}
```

---

## Examples

### cURL Examples

**Get metrics**:
```bash
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:7420/dashboard-v2/api/metrics
```

**Acknowledge alert**:
```bash
curl -X POST \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"alert_ids": ["alert-001"], "acknowledged_by": "admin"}' \
  http://localhost:7420/dashboard-v2/api/alerts/acknowledge
```

**WebSocket connection (wscat)**:
```bash
wscat -H "Authorization: Bearer $TOKEN" \
  -c ws://localhost:7420/dashboard-v2/ws
```

---

## See Also

- [D-Monitoring AGENTS.md](../../organs/D-Monitoring/AGENTS.md)
- [Dashboard 2.0 Extended Tests](../../tests/unit/test_dashboard_v2_extended.py)
- [Architecture Documentation](../20-architecture/dashboard-v2.md)
