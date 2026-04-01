---
Type: Reference
Status: FROZEN
Version: 1.0.0
Frozen-Date: 2026-03-31
Layer: L4
Domain: docs/api
Summary: BOS-URI v1 人类可读 API 参考 — 使用指南、示例和错误处理。
Authority: docs/AGENTS.md
Tags:
- api
- bos-uri
- v1
- frozen
- reference
---

# BOS-URI v1 API 参考指南

> **状态**: FROZEN v1.0.0 — 2026-03-31
> **快速导航**: [端点清单](bos-uri-v1-endpoints.md) · [版本策略](bos-uri-v1-versioning.md) · [OpenAPI](https://petstore.swagger.io/?url=http://localhost:7420/openapi.json) · [内部指标](../02-developers/03-api/00-api-versioning-policy.md)

---

## 1. 快速开始

### 1.1 前提条件

```bash
# B-OS Daemon 已启动 (默认端口 7420)
curl -s http://127.0.0.1:7420/health/simple
# → {"status": "ok"}
```

### 1.2 首次 BOS-URI 调用

```bash
# 查询系统健康状态
curl -s -X POST http://127.0.0.1:7420/bos/rpc \
  -H "Content-Type: application/json" \
  -d '{"uri": "bos://gateway/p2p/status", "params": {}}'
```

### 1.3 创建 Agent 会话

```bash
curl -s -X POST http://127.0.0.1:7420/bos/session/create \
  -H "Content-Type: application/json" \
  -d '{"soul_data": {"identity": {"role_id": "builder"}}}'
# → {"status": "success", "session_id": "..."}
```

---

## 2. 核心操作

### 2.1 BOS-URI RPC 调用

BOS-URI 是 B-OS 内部器官间通信协议，通过 RPC 端点暴露。

**请求**:
```
POST /bos/rpc
Content-Type: application/json

{
  "uri": "bos://{domain}/{resource}[/{action}]",
  "params": {},
  "payload": {}
}
```

**标准域路由**:

| 域 | 描述 | 示例 URI |
|----|------|----------|
| `execution` | 任务执行 | `bos://execution/task/create` |
| `memory` | 记忆存储 | `bos://memory/fact/store` |
| `economy` | 能量账本 | `bos://economy/ledger/balance` |
| `genesis` | 创世纪 | `bos://genesis/ego/spark` |
| `gateway` | P2P 网关 | `bos://gateway/p2p/status` |
| `governance` | 治理审批 | `bos://governance/role/check` |
| `harvest` | 知识收割 | `bos://harvest/fact/extract` |
| `logos` | 逻辑推理 | `bos://logos/context/compile` |
| `immunity` | 安全免疫 | `bos://immunity/guard/check` |
| `monitoring` | 监控指标 | `bos://monitoring/metrics/snapshot` |

### 2.2 健康检查集成

```bash
# Prometheus 抓取
curl -s http://127.0.0.1:7420/metrics | grep bos_

# JSON 指标快照
curl -s http://127.0.0.1:7420/bos/metrics_snapshot

# 实时事件流
curl -s http://127.0.0.1:7420/events/stream
```

### 2.3 审批流程（Governance）

当 `bos://execution/*` URI 被角色策略拦截时，返回 HTTP 202：

```bash
# 触发审批流
curl -s -X POST http://127.0.0.1:7420/bos/rpc \
  -H "Content-Type: application/json" \
  -d '{
    "uri": "bos://execution/task/create",
    "params": {
      "_control_plane": {
        "role_state": {"role_id": "builder", "session_id": "sess-001"},
        "policies": [],
        "action": "call"
      }
    }
  }'
# → HTTP 202: {"status": "approval_required", "proposal_id": "..."}

# 查询待审批提案
curl -s http://127.0.0.1:7420/approval/pending

# 提交审批
curl -s -X POST http://127.0.0.1:7420/approval/submit \
  -H "Content-Type: application/json" \
  -d '{
    "proposal_id": "abc-123",
    "decision": "approve",
    "approver": "admin",
    "reason": "task verified"
  }'
```

---

## 3. 错误处理

### 3.1 统一错误格式

所有端点错误返回统一结构：

```json
{
  "status": "error",
  "code": "ROUTER_UNAVAILABLE",
  "message": "Router subsystem unavailable",
  "component": "bos_daemon.rpc",
  "detail": {},
  "hint": "Verify ProjectPaths and core nucleus availability.",
  "retryable": false,
  "severity": "error"
}
```

### 3.2 错误处理模式

```python
import requests

def call_bos_rpc(uri: str, params: dict = None) -> dict:
    resp = requests.post(
        "http://127.0.0.1:7420/bos/rpc",
        json={"uri": uri, "params": params or {}},
        timeout=30
    )
    data = resp.json()

    if data.get("status") == "approval_required":
        # 走审批流
        proposal_id = data["proposal_id"]
        # ... 审批逻辑
        return {"status": "pending_approval", "proposal_id": proposal_id}

    if data.get("status") == "error":
        raise RuntimeError(f"BOS error [{data['code']}]: {data['message']}")

    return data
```

### 3.3 幂等性

- `POST /bos/rpc` — 非幂等（BOS-URI 执行可能有副作用）
- `POST /call` — 非幂等（`/bos/rpc` 别名）
- `POST /bos/session/create` — 幂等（相同 soul_data 可重复调用）
- `GET` 类端点 — 幂等

---

## 4. SDK 使用

### 4.1 Python SDK

```python
from nucleus.Z_Microkernel.infrastructure.bos_daemon.api import app
import uvicorn

# 本地运行
uvicorn.run(app, host="0.0.0.0", port=7420)
```

### 4.2 CLI

```bash
# 健康检查
./bin/bos_cli status

# BOS-URI 调用
./bin/bos_cli call bos://economy/ledger/balance

# 任务创建
./bin/bos_cli call bos://execution/task/create \
  '{"type": "code_review", "priority": "high"}'
```

---

## 5. 限制与配额

| 限制项 | 值 | 说明 |
|--------|---|------|
| RPC 请求超时 | 30s | BOS-URI 路由执行超时 |
| 并发 RPC 连接 | 100 | 每节点并发 BOS-URI 调用上限 |
| SSE 连接数 | 50 | 每节点最大 SSE 监听器 |
| Session ID 长度 | ≤128 chars | SOUL session 标识符 |
| 审批提案保留时间 | 24h | 过期自动清理 |

---

## 6. 版本信息

```bash
curl -s http://127.0.0.1:7420/health | jq '.version'
# → "5.5.0"
```
