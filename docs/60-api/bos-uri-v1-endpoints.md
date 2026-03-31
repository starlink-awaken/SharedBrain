---
Type: Reference
Status: FROZEN
Version: 1.0.0
Frozen-Date: 2026-03-31
Layer: L4
Domain: docs/api
Summary: BOS-URI v1 HTTP API endpoint inventory — all 16 REST endpoints with path, method, tag, and summary.
Authority: docs/AGENTS.md
Tags:
- api
- bos-uri
- v1
- frozen
---

# BOS-URI v1 HTTP API — Endpoint Inventory

> **状态**: FROZEN v1.0.0 — 2026-03-31
> **Base URL**: `http://127.0.0.1:7420`
> **API Title**: SharedBrain B-OS API v1
> **规范**: [openapi.yaml](../02-developers/03-api/openapi.yaml)

## BOS-URI 协议格式

BOS-URI 是 B-OS 内部跨器官通信协议，通过 `POST /bos/rpc` 暴露为 HTTP 接口。

```
bos://{domain}/{resource}/{action}[?{query_params}]
```

| 字段 | 必填 | 说明 |
|------|------|------|
| `domain` | 是 | 功能域，如 `execution`、`memory`、`economy` |
| `resource` | 是 | 器官或资源名称 |
| `action` | 否 | 语义动作，如 `create`、`resolve` |
| `query_params` | 否 | URL query 字符串 |

**示例**:
- `bos://economy/ledger/balance` — 查询能量余额
- `bos://execution/task/create` — 创建任务
- `bos://memory/fact/sync_trigger` — 触发记忆同步

---

## REST Endpoints

### RPC — BOS-URI 调用分发

| # | 路径 | 方法 | 标签 | 摘要 |
|---|------|------|------|------|
| 1 | `/bos/rpc` | POST | RPC | Execute a BOS-URI RPC call |
| 2 | `/call` | POST | RPC | Execute a BOS-URI RPC call (legacy alias) |

**`POST /bos/rpc`** — 主要 RPC 端点

Request body:
```json
{
  "uri": "bos://domain/resource/action",
  "params": {},
  "payload": {}
}
```

Response (success):
```json
{ "status": "success", "result": { ... } }
```

Response (approval required — HTTP 202):
```json
{ "status": "approval_required", "proposal_id": "uuid", "approval_type": "string" }
```

Response (error):
```json
{ "status": "error", "code": "string", "message": "string", "component": "string" }
```

**`POST /call`** — 遗留别名，与 `/bos/rpc` 完全等效。

---

### Sessions — Agent 会话管理

| # | 路径 | 方法 | 标签 | 摘要 |
|---|------|------|------|------|
| 3 | `/bos/session/create` | POST | Sessions | Create a new agent session |
| 4 | `/bos/session/{session_id}` | GET | Sessions | Retrieve an agent session |

**`POST /bos/session/create`**

Request body:
```json
{
  "soul_data": {
    "identity": { "role_id": "string" }
  }
}
```

Response: `{"status": "success", "session_id": "string"}`

**`GET /bos/session/{session_id}`**

Response (found): `{"status": "success", "soul": { ... }}`
Response (not found): error with `code: session_not_found`

---

### Health — 健康检查

| # | 路径 | 方法 | 标签 | 摘要 |
|---|------|------|------|------|
| 5 | `/health` | GET | Health | Detailed health check |
| 6 | `/health/simple` | GET | Health | Simple liveness probe |
| 7 | `/ready` | GET | Health | Kubernetes readiness probe |
| 8 | `/status` | GET | Health | Legacy status snapshot |

**`GET /health`** — 完整健康检查，含 daemon / mcp_server / database / workers / event_stream 组件状态。

**`GET /health/simple`** — 轻量探针，适用于 Docker HEALTHCHECK。

**`GET /ready`** — K8s readinessProbe，storage + router 可用时返回 200，否则 503。

**`GET /status`** — 遗留端点，内部映射到 `/health`。

---

### Observability — 可观测性

| # | 路径 | 方法 | 标签 | 摘要 |
|---|------|------|------|------|
| 9 | `/metrics` | GET | Observability | Prometheus metrics |
| 10 | `/bos/metrics_snapshot` | GET | Observability | Prometheus metrics as JSON |
| 11 | `/bos/events` | GET | Observability | Real-time SSE event stream (legacy) |
| 12 | `/events/stream` | GET | Observability | Real-time SSE event stream with heartbeat |
| 13 | `/bos/events/status` | GET | Observability | EventBus health and listener count |

**`GET /metrics`** — Prometheus text format，Content-Type: `text/plain; version=0.0.4`。

**`GET /bos/metrics_snapshot`** — JSON 格式指标快照，含 eu / http / workers / event_stream / health 各域。

**`GET /bos/events`** — SSE 流（遗留路径）。

**`GET /events/stream`** — 带心跳和 `?filter=task_id` 过滤的增强 SSE 流。

**`GET /bos/events/status`** — EventBus 状态：`listeners`、`status`。

---

### Governance — 控制平面审批

| # | 路径 | 方法 | 标签 | 摘要 |
|---|------|------|------|------|
| 14 | `/approval/pending` | GET | Governance | List pending approval proposals |
| 15 | `/approval/pending/{proposal_id}` | GET | Governance | Show a pending approval proposal |
| 16 | `/approval/submit` | POST | Governance | Submit an approval or denial |

**`POST /approval/submit`** — 请求体:
```json
{
  "proposal_id": "uuid",
  "decision": "approve | deny",
  "approver": "string",
  "reason": "string"
}
```

---

## 错误码参考

所有端点错误响应遵循统一格式：

```json
{
  "status": "error",
  "code": "ERROR_CODE",
  "message": "Human-readable message",
  "component": "component.name",
  "detail": {},
  "hint": "",
  "retryable": false,
  "severity": "error"
}
```

| 错误码 | 说明 | HTTP 状态 |
|--------|------|-----------|
| `router_unavailable` | URI 路由器不可用 | 200 (内嵌) |
| `rpc_dispatch_error` | RPC 调度失败 | 200 (内嵌) |
| `control_plane_invalid` | 控制平面请求格式错误 | 200 (内嵌) |
| `role_policy_denied` | 角色策略拒绝执行 | 200 (内嵌) |
| `session_manager_unavailable` | SessionManager 不可用 | 200 (内嵌) |
| `session_create_error` | 会话创建失败 | 200 (内嵌) |
| `session_not_found` | 会话不存在 | 200 (内嵌) |
| `approval_persistence_error` | 审批决策持久化失败 | 503 |
| `approval_execution_error` | 审批后执行失败 | 500 |
| `router_unavailable` | 路由器不可用 | 503 |
| `proposal_not_found` | 审批提案不存在 | 404 |
| `proposal_already_decided` | 提案已处理 | 409 |

---

## 变更检测

使用 `scripts/detect_api_drift.py` 检测实现端点与本清单的差异：

```bash
python scripts/detect_api_drift.py
```
