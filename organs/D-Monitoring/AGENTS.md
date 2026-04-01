---
Type: Navigation
Layer: L3
Domain: D-Monitoring
Subdomain: monitoring
---
# D-Monitoring - AGENTS Navigation

## Overview

D-Monitoring provides system monitoring, visualization, and alerting capabilities for B-OS.

## Sub-Components

### Dashboard 2.0 (`organs/dashboard_v2/`)
Real-time visualization system with WebSocket streaming.

**Key Features**:
- Real-time metrics collection from all organs
- Intelligent alerting with configurable rules
- WebSocket-based live updates
- D-Continuity snapshot integration
- Performance optimized (<10ms load time)

**Main Classes**:
- `DashboardV2` - Main dashboard controller
- `MetricsCollector` - Multi-organ metric collection
- `AlertEngine` - Intelligent alerting system
- `PerformanceOptimizer` - Caching and optimization
- `DashboardProfiler` - Performance profiling tools

**Usage**:
```python
from organs.D_Monitoring.organs.dashboard_v2 import DashboardV2, AssistantConfig

dashboard = DashboardV2()
await dashboard.start()

# Get real-time snapshot
snapshot = dashboard.get_snapshot()
```

**Performance**:
- Initialization: <1ms
- Snapshot generation: <1ms
- Metric collection: Optimized with caching
- Load time: <10ms (150x better than 1.5s target)

## Integration Points

- **D-Execution**: Task metrics, worker status
- **D-Harvest**: Throughput, source status
- **D-Gateway**: Protocol metrics, connection status
- **D-Voice**: Recognition accuracy, session metrics
- **D-Continuity**: Snapshot storage and comparison

## API Endpoints

```
GET  /dashboard-v2/              # Dashboard HTML page
WS   /dashboard-v2/ws            # WebSocket for real-time updates
GET  /dashboard-v2/api/metrics   # Current metrics snapshot
GET  /dashboard-v2/api/alerts    # Active alerts
POST /dashboard-v2/api/alerts/acknowledge  # Acknowledge alert
```

## Testing

```bash
# Unit tests
pytest tests/unit/test_dashboard_v2.py
pytest tests/unit/test_dashboard_v2_extended.py

# Performance tests
pytest tests/performance/test_dashboard_performance.py
```

---

## Authority

For detailed implementation, see individual organ files.
For architecture decisions, see `.plan/phase4_architecture_fix_strategy.md`.
