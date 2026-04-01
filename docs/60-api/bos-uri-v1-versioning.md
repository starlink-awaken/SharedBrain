---
Type: Reference
Status: ACTIVE
Version: 1.0.0
Frozen-Date: 2026-03-31
Layer: L4
Domain: docs/api
Summary: BOS-URI v1 API 冻结策略与 v1→v2 升级路径说明。
Authority: docs/AGENTS.md
Tags:
- api
- versioning
- bos-uri
- frozen
---

# BOS-URI v1 API 版本策略

> **状态**: ACTIVE
> **当前版本**: v1.0.0 FROZEN
> **升级目标**: v2 (TBD)

---

## 1. v1 冻结声明

BOS-URI v1 HTTP API (port 7420) 已于 **2026-03-31** 正式冻结。

以下 16 个端点行为已冻结，任何行为变更需发布 v2：

| 端点 | 路径 | 方法 |
|------|------|------|
| RPC 主端点 | `/bos/rpc` | POST |
| RPC 别名 | `/call` | POST |
| Session 创建 | `/bos/session/create` | POST |
| Session 获取 | `/bos/session/{session_id}` | GET |
| 详细健康 | `/health` | GET |
| 简单健康 | `/health/simple` | GET |
| K8s 就绪 | `/ready` | GET |
| 遗留状态 | `/status` | GET |
| Prometheus | `/metrics` | GET |
| 指标快照 | `/bos/metrics_snapshot` | GET |
| SSE 遗留 | `/bos/events` | GET |
| SSE 增强 | `/events/stream` | GET |
| 事件状态 | `/bos/events/status` | GET |
| 审批列表 | `/approval/pending` | GET |
| 审批详情 | `/approval/pending/{proposal_id}` | GET |
| 审批提交 | `/approval/submit` | POST |

---

## 2. 破坏性变更定义

以下变更构成破坏性变更，必须发布 v2：

- 删除或重命名任何已冻结端点
- 修改已冻结端点的 HTTP 方法
- 移除必填请求字段或改变其类型
- 移除调用方可能依赖的响应字段
- 改变错误响应格式（见 [错误码清单](bos-uri-v1-endpoints.md#错误码参考)）
- 改变 BOS-URI 路径结构（`bos://domain/resource/action`）
- 改变认证方案

---

## 3. 非破坏性变更

以下变更可在 v1 中自由引入，不算破坏性变更：

- 添加新的可选请求字段
- 向响应对象添加新字段（不删除现有字段）
- 添加全新端点（进入 v2 前缀）
- 添加新的 BOS-URI 路由
- 改进错误消息文字（不改变错误码）
- 性能优化
- 内部实现重写（不改变对外契约）

---

## 4. v1 → v2 升级路径

### 4.1 触发条件

当需要破坏性变更时，启动 v2 工作流：

1. 在 `docs/60-api/bos-uri-v2-*.md` 创建 v2 文档
2. 在 `openapi.yaml` 中为 v2 端点添加 `/v2/` 路径前缀
3. 在 `/docs` 中标注 v1 端点为 `deprecated`
4. 保留 v1 端点至少 **6 个月** 迁移窗口

### 4.2 v2 前缀策略

v2 端点使用 `/v2/` 路径前缀：

```
v1: POST /bos/rpc
v2: POST /v2/bos/rpc
```

### 4.3 升级检查清单

- [ ] v2 文档已创建并评审
- [ ] openapi.yaml 已更新 v2 servers 和 paths
- [ ] v1 端点标注 `deprecated: true`
- [ ] 迁移指南已发布
- [ ] 监控告警已配置（废弃端点使用率 > 5% 时告警）

---

## 5. BOS-URI 协议版本

BOS-URI 协议格式 `bos://domain/resource/action` 本身也有独立版本策略：

- **v1 格式**: `bos://domain/resource/action` — 稳定
- **跨节点形式**: `bos://node-{node_id}/domain/resource/action` — 稳定
- **Payload**: JSON 对象 — 稳定

如需 BOS-URI 协议本身发生破坏性变更，将引入 `bos2://` 前缀，过渡期后废弃 `bos://`。

---

## 6. API 版本检测

```bash
# 通过健康端点
curl -s http://127.0.0.1:7420/health | jq '.version'
# → "5.5.0"

# 通过 OpenAPI 文档
curl -s http://127.0.0.1:7420/openapi.json | jq '.info.version'
# → "1.0.0"
```
