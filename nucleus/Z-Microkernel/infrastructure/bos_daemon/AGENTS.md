---
Type: DomainNavigator
Layer: L3
Domain: bos_daemon
Status: ACTIVE
Updated: 2026-03-09
Authority: 4
Compiled-From: []
Keywords: [daemon, FastAPI, RPC, health, ports, API, server, HTTP, websocket]
---

# 🔧 bos_daemon — Importable Daemon Package

## ⚡ 快查

- 修改 API 路由/端点 → `server.py` 或 `routers/`
- 修改 daemon 启动/生命周期 → `main.py`
- 修改健康检查端点 → `health.py`
- 修改 RPC 调用处理 → `handlers/`
- 端口：API=7420，Health=8080

## 🗺️ 位置与职责

> `bos_daemon/` 是 B-OS 核心守护进程的 **可导入 Python 包**，负责健康检查服务器、FastAPI RPC 层和 Swarm 工作者管理。它驻留在 `nucleus/Z-Microkernel/infrastructure/bos_daemon/`，作为内核基础设施的一部分提供系统级 API 服务。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `__init__.py` | 导出 `BosDaemon` 和 `metrics` 单例 | 需要导入守护进程顶层 API 时 |
| `main.py` | 健康/就绪/指标 HTTP 端点（stdlib only，无 FastAPI），`BosDaemon` 主循环，`metrics` 单例 | 添加健康端点、修改心跳逻辑、访问 metrics 计数器时 |
| `api.py` | FastAPI RPC 层，监听 `BOS_API_PORT=7420`，lifespan-based 启动，lazy-import nucleus | 添加新 RPC 端点、修改 CLI 可调用操作时 |
| `swarm.py` | Swarm 工作者引导，`SwarmLifecycleManager`，被动工作者池 | 修改 swarm 生命周期、worker 孵化策略时 |

## ✍️ 操作规范

### 命名规范

- 模块名使用 `snake_case`，与 Python 包导入路径一致
- 公开导出的类使用 `PascalCase`（如 `BosDaemon`、`_Metrics`）
- 私有辅助使用 `_underscore_prefix`（如 `_start_health_server`、`_HealthHandler`）
- 新模块必须在 `__init__.py` 中显式 `__all__` 导出

### 约束

- **零新运行时依赖原则**：`main.py` 只用 stdlib；FastAPI/uvicorn 限于 `api.py`
- **永不在此放业务逻辑**：所有 domain 逻辑属于 `organs/D-*`
- **架构对齐**：`bos_daemon/` 属于内核基础设施层（Infrastructure），跨域导入需确保 `sys.path` 包含 `nucleus/Z-Microkernel/infrastructure/`
- nucleus 子包导入必须用 lazy `try/except`，保证在无完整 nucleus 树的环境中可导入
- 健康端点（`:8080`）与 RPC 端点（`:7420`）是两个独立服务，不得合并

### 端口约定

| 变量 | 默认值 | 用途 |
|------|--------|------|
| `BOS_HEALTH_PORT` | `8080` | `/health`, `/ready`, `/metrics` |
| `BOS_API_PORT` | `7420` | FastAPI RPC（`api.py`） |

### 如何扩展 metrics

```python
from bos_daemon.main import metrics

metrics.increment("my_event_total", labels={"organ": "D-Gateway"})
metrics.gauge("queue_depth", 42.0)
```

### 如何添加新健康检查

在 `main.py` 的 `_health_checks` 字典中注册并实现对应的 `_check_*` 函数，然后在 `_HealthHandler.do_GET` 的 `/ready` 分支中引用。

## 🔗 依赖关系

- **依赖于**: `nucleus/` (lazy)，`version.json`，`BOS_HEALTH_PORT`/`BOS_API_PORT` 环境变量
- **被依赖于**: `bin/bos_daemon/main.py`（shim），`bin/bos_daemon/swarm_standby.py`（shim），D-Gateway organ（导入 `metrics`）
- **对外接口**:
  - `from bos_daemon import BosDaemon, metrics`
  - `GET :8080/health` → `{"status":"ok","uptime_seconds":…,"version":…}`
  - `GET :8080/ready` → `{"status":"ready","checks":{…}}`
  - `GET :8080/metrics` → Prometheus text format
  - `POST :7420/*` → FastAPI RPC（见 `api.py`）

## ✅ 验证与测试

```bash
# 单元测试
python3 -m pytest tests/unit/ -k bos_daemon -q --override-ini="addopts=" --timeout=60

# 手动健康检查（需守护进程运行中）
curl http://localhost:8080/health
curl http://localhost:8080/ready
curl http://localhost:8080/metrics

# 导入冒烟测试
python3 -c "import sys; sys.path.insert(0, 'nucleus/Z-Microkernel/infrastructure'); from bos_daemon import BosDaemon, metrics; print('OK')"
```

## 📚 文档位置

- `docs/50-reference/52-devtools-catalog.md` — devtools 目录
- `bin/README.md` — bin/ 层整体参考
- `conductor/tech-stack.md` — 技术选型决策

## 🔄 如何更新本文件

新增端点/模块时同步**路由表**；更新 `Updated:` 字段（`YYYY-MM-DD`）。
验证：`python3 organs/D-Logos/organs/context_compiler.py --validate nucleus/Z-Microkernel/infrastructure/bos_daemon/AGENTS.md`
