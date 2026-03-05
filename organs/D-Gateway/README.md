---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for README.md'
Tags:
- auto-metadata
---

# D-Gateway — 外部服务网关

## 用途

D-Gateway 是 B-OS 的对外通信层，通过 MCP (Model Context Protocol) 协议将系统内部总线暴露给外部 AI 工具和智能体。充当 B-OS 与外部世界之间的单一受控入口点。

## 关键文件

| 文件 | 职责 |
|------|------|
| `mcp_server/server.py` | FastMCP 服务端；暴露 `deliver_task`、`poll_response`、`list_roles` 等工具 |
| `mcp_server/__init__.py` | 包声明 |

## API 表面

通过 MCP 协议暴露的工具：
- `deliver_task(role_id, payload)` — 向指定角色提交任务
- `poll_response(role_id)` — 轮询角色响应
- `list_roles()` — 列出所有已注册的 Worker 角色
- `get_status()` — 获取系统健康状态

## 依赖

- `mcp[cli]>=1.3.0` — MCP 协议库（FastMCP）
- SQLite `~/.bos-mcp/messages.db` — 消息路由数据库
- D-Execution/CapabilityRegistry — 角色注册表

## 启动方式

```bash
# 通过 uvicorn 启动（供外部 MCP 客户端连接）
uvicorn organs.D-Gateway.mcp_server.server:mcp --port 7421
```

## 已知限制

- 当前使用 SQLite 作为消息队列；高并发场景下建议迁移至 Redis 或 NATS
- `deliver_task`/`poll_response` 为单次轮询模式，尚不支持 WebSocket 流式推送
- 认证机制依赖 `SHAREDBRAIN_SOVEREIGN_KEY` 环境变量，需在 `.env` 中配置
