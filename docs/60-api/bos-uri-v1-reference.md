---
Type: LeafNavigator
Status: FROZEN
Version: 1.0.0
Frozen-Date: 2026-03-31
Updated: '2026-05-17'
Layer: L3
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

## 🗺️ 位置与职责

本页位于 `docs/60-api/`，为 operator / integrator 提供 BOS-URI v1 的冻结参考说明。
它描述 BOS-URI 调用方式、审批控制面、错误处理和 SDK/CLI 基础用法，但不替代运行时实现和新的 Wave 1 contract matrix 真相源。

## 📁 路由表

| Route | Purpose | When to use |
|---|---|---|
| `bos-uri-v1-reference.md` | BOS-URI v1 冻结参考 | 需要查看 BOS-URI 基础调用、审批、错误格式时 |
| `68-bos-execution-contract-matrix.md` | Wave 1 执行契约矩阵 | 需要核对 `_control_plane` / fallback 当前真相时 |
| `bos-uri-v1-endpoints.md` | 端点索引 | 需要浏览具体 BOS-URI endpoint surface 时 |
| `bos-uri-v1-versioning.md` | 版本策略 | 需要理解 v1 冻结边界与后续兼容策略时 |
| `../01-users/03-guides/cli-guide.md` | CLI guide | 需要从 `bos call` / operator path 理解调用方式时 |

## ✍️ 操作规范

- 本页保持 `FROZEN` 语义：新增运行时真相应优先落到专门 truth/reference 页面，再决定是否补充这里的历史参考。
- `_control_plane` 与 fallback 说明必须与 `68-bos-execution-contract-matrix.md` 保持一致。
- 示例保持可复制验证，不把过时 CLI/daemon 路径写成推荐默认值。

## 🔗 依赖关系

- 上级入口：`README.md`
- 运行时真相：`68-bos-execution-contract-matrix.md`
- 相关 guide：`../01-users/03-guides/cli-guide.md`
- 实现来源：`nucleus/Z-Microkernel/infrastructure/bos_daemon/api.py`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/60-api/bos-uri-v1-reference.md
python3 -m pytest tests/unit/nucleus/Z-Microkernel/infrastructure/bos_daemon/test_execution_contract.py \
  tests/unit/nucleus/bos_daemon/test_api_routes.py \
  -q --override-ini="addopts=" --tb=no
python3 ./bin/bos call --help >/dev/null
```

## 📚 文档位置

- API 导航：`docs/60-api/README.md`
- 执行契约矩阵：`68-bos-execution-contract-matrix.md`
- CLI guide：`../01-users/03-guides/cli-guide.md`
- Daemon API：`nucleus/Z-Microkernel/infrastructure/bos_daemon/api.py`

## 🔄 如何更新本文件

- 只有在 v1 冻结参考必须同步运行时真相时才更新本页。
- 修改后重新运行本页列出的 `context_compiler`、focused pytest 和 CLI smoke。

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

Wave 1 执行契约冻结了 `_control_plane` 行为：

- `bos://execution/*` 使用 `session_auto_attach_and_gate`：CLI 会 auto-attach 当前 possession session，daemon gate 会消费并评估 `_control_plane`。
- 其他 BOS URI 使用 `passthrough_only`：daemon gate 不会消费 `_control_plane`，CLI 只会透传显式 `--control-plane` / `_control_plane`。
- 仅 `bos://execution/swarm/governance_action` 允许 unresolved execution fallback。

| Contract slice | Frozen mode | Meaning |
|---|---|---|
| `bos://execution/*` | `session_auto_attach_and_gate` | 自动附着 active session，并进入治理 gate |
| other `bos://*` | `passthrough_only` | 仅透传显式 `_control_plane`，不触发 daemon gate |

Operator 上手时，推荐先走 task/approval CLI 旅程，再按需下钻到原始 RPC：

```bash
bin/bos task submit --intent "Summarise the current repository status" --yes
bin/bos task status <task_id>
bin/bos results show <task_id>

# Only when approval is required:
bin/bos approval pending --limit 10
bin/bos approval show <proposal_id>
bin/bos approval submit <proposal_id> --approver you --reason "looks good"
```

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

# CLI 显式传入控制面 envelope（仅在需要覆盖 auto-attach 时）
./bin/bos call bos://execution/status \
  --control-plane '{"role_state":{"role_id":"operator"},"policies":[]}'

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
