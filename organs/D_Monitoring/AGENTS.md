---
Type: ModuleNavigator
Layer: L3
Domain: organs
Module: D-Monitoring
Subdomain: monitoring
Status: ACTIVE
Updated: 2026-04-30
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

## 🔄 如何更新本文件

模块文件、接口或路由变化时同步本导航并更新 `Updated:` 字段（`YYYY-MM-DD`）。
验证：`python3 organs/D-Logos/organs/context_compiler.py --validate <path>/AGENTS.md`

## 🗺️ 位置与职责

本模块的位置与职责，详见父级 `AGENTS.md` 与本目录代码注释。

## 📁 路由表

请参阅本文件上方的目录说明 / Key Files 表，与 `__init__.py` 暴露的对外接口。

## ✍️ 操作规范

- 修改前先读本目录 `AGENTS.md` 与父级 `organs/AGENTS.md`
- 新 `.py` 文件必须带 YAML frontmatter
- 跨域能力优先走 `bos://`，禁止反向 import

## 🔗 依赖关系

依赖 `nucleus/Z-Microkernel` 与同域内部接口；详见各 `.py` 文件 import。

## ✅ 验证与测试

提交前运行：
```bash
.venv/bin/python -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no
ruff check .
python3 organs/D-Logos/organs/context_compiler.py --validate <this AGENTS.md>
```

## 📚 文档位置

- 模块代码：本目录
- 父级导航：`organs/AGENTS.md`
- 根导航：`AGENTS.md`、`SOUL.md`
