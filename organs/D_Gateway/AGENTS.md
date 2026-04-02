---
Type: ModuleNavigator
Layer: L2
Domain: organs
Module: D-Gateway
Status: ACTIVE
Updated: 2026-03-14
Authority: 3
Compiled-From: []
Keywords: [gateway, API, REST, FastAPI, auth, P2P, Kademlia, DHT, BOS_API_PORT, 7420]
---

# 🚪 D-Gateway — API 网关联邦域

## ⚡ 快查

- 新增 REST 端点 → `organs/routers/` 或 `organs/api/`
- 修改认证逻辑 → `organs/auth/`
- 修改 P2P 发现 (Kademlia DHT) → `organs/discovery/dht_node.py` 或 `organs/p2p_discovery.py`
- 端口配置：API=7420, DHT/RPC=7421, Health=8080
- BOS-URI 网关路由 → `organs/uri_gateway.py`

## 🗺️ 位置与职责

> `organs/D-Gateway/` 是 B-OS 的对外通信层，提供 FastAPI-based HTTP 网关、基于 Kademlia 算法的去中心化 P2P 发现 (DHT)、OAuth2/JWT 认证、令牌桶限流、跨节点联邦路由以及 Facts 事实同步。

**端口**: `BOS_API_PORT=7420`（HTTP API）, `DHT_PORT=7421`（Kademlia RPC）, `BOS_HEALTH_PORT=8080`（健康检查）

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `organs/api_gateway.py` | RESTful 网关核心：路由、认证、限流 | 修改 HTTP 端点 |
| `organs/p2p_discovery.py` | P2P 门面：联动 UDP 广播与 DHT 核心 | 修改网络拓扑、节点握手 |
| `organs/discovery/dht_node.py` | Kademlia DHT 核心：Ping, Store, Find_Node, SYNC_FACTS | 修改 P2P 协议核心、数据中继 |
| `organs/discovery/dht_routing.py` | XOR 距离度量与路由表 (K-Buckets) | 修改路由选择算法 |
| `organs/federation_router.py` | 跨节点路由 + 熔断器 | 修改联邦分发逻辑 |
| `organs/nks_mcp_bridge.py` | NKS ↔ MCP 协议桥 | 修改 NKS-MCP 集成 |
| `organs/integrations.py` | 外部系统集成适配 | 修改第三方集成 |
| `organs/redis_message_queue.py` | Redis 消息队列 | 修改异步消息处理 |
| `organs/adapters/` | 外部适配器层 | 修改适配器实现 |
| `organs/core/` | 核心业务逻辑 | 修改核心逻辑 |
| `organs/services/` | 服务层 | 修改服务实现 |
| `organs/models/` | 数据模型 | 修改模型定义 |
| `organs/utils/` | 工具函数 | 修改工具函数 |
| `mcp_server/` | MCP 服务器实现 | 修改 MCP 协议服务 |
| `deploy/Dockerfile` | 容器镜像构建 | 修改容器化配置 |
| `deploy/k8s.yml` | Kubernetes 部署清单 | 修改 K8s 部署 |
| `deploy/docker-compose.yml` | 本地开发编排 | 修改本地部署 |
| `data/` | 域数据文件 | 读取/修改域级数据 |
| `rules/` | 域规则文件 | 修改域级规则 |
| `organs/extension_market_client.py` | 扩展市场客户端（Phase 1–2 已实现） | Browse/Install/Uninstall；Phase 3 待实现 |
| `organs/extension_market_publisher.py` | 扩展发布（Phase 3） | 🔴 TODO — 未创建 |
| `organs/extension_market_reviews.py` | 扩展评分与评论（Phase 3） | 🔴 TODO — 未创建 |
| `organs/extension_hot_reloader.py` | 扩展热更新（Phase 3） | 🔴 TODO — 未创建 |

### API 端点速查

| Endpoint | Method | Auth | 描述 |
|----------|--------|------|------|
| `/health` | GET | 无 | 健康检查（含 p50/p95 延迟） |
| `/metrics` | GET | 无 | Prometheus 指标（text format） |
| `/api/v1/handshake` | POST | Cluster Key | 节点间 P2P 握手 |
| `/api/v1/tasks/dispatch` | POST | Cluster Key | 远程任务派发 |
| `/api/v1/memory/fact_graph` | POST | Cluster Key | 跨节点记忆查询 |

所有响应包含 `X-BOS-API-Version: 1.0` 和 `X-BOS-Module: D-Gateway` 响应头。

## ✍️ 操作规范

### 命名规范

- 路由处理函数: `async def handle_<action>(...)` 或 FastAPI 路径操作函数
- 接口定义放入 `organs/interfaces.py`，实现放入对应模块
- 测试文件命名: `test_<module_name>.py`，位于 `tests/unit/organs/D-Gateway/`

### 约束

1. **端口绑定**: API 默认 `7420`，健康检查 `8080`，通过 `BOS_API_PORT` / `BOS_HEALTH_PORT` 环境变量覆盖
2. **认证**: 所有业务端点需要 JWT；`/health` 和 `/metrics` 无需认证
3. **熔断器**: 跨节点调用必须经过 `federation_router.py` 的熔断器（三态：CLOSED/OPEN/HALF-OPEN）
4. **限流**: auth 端点限制 5 次/60 秒；修改限流参数需更新 `rate_limiter.py`
5. **指标导入**: 从 `bos_daemon.main` 导入 Prometheus 指标对象，不要重复定义

## 🔗 依赖关系

- **依赖于**: `bos_daemon.main`（Prometheus 指标）, `D-Memory`（NKS 桥接）, `nucleus/`（协议）
- **被依赖于**: 外部 HTTP 客户端、B-OS CLI (`bin/`)、`conductor/`（编排层）
- **对外接口**: `organs/api_gateway.py` (FastAPI app), `organs/interfaces.py` (ABCs)

## ✅ 验证与测试

```bash
# 运行 D-Gateway 全部测试（24 个文件，517 个测试用例）
python3 -m pytest tests/unit/organs/D-Gateway/ -q --override-ini="addopts=" --timeout=60

# 运行单个测试模块
python3 -m pytest tests/unit/organs/D-Gateway/test_api_gateway.py -q --override-ini="addopts=" --timeout=60
python3 -m pytest tests/unit/organs/D-Gateway/test_federation_router.py -q --override-ini="addopts=" --timeout=60

# 运行安全相关测试
python3 -m pytest tests/unit/organs/D-Gateway/test_gateway_security.py \
  tests/unit/organs/D-Gateway/test_gateway_security_v2.py \
  -q --override-ini="addopts=" --timeout=60
```

## 📚 文档位置

- API 完整参考: `docs/API_REFERENCE.md`（748 行：端点、错误码、认证流程、部署指南、事故手册）
- 域说明: `README.md`
- 部署配置: `deploy/k8s.yml`, `deploy/Dockerfile`, `deploy/docker-compose.yml`

## 🔄 如何更新本文件

新增端点/协议时同步**路由表**；更新 `Updated:` 字段（`YYYY-MM-DD`）。
验证：`python3 organs/D-Logos/organs/context_compiler.py --validate organs/D-Gateway/AGENTS.md`

## 📦 Extension Market — Phase 3 Stub 状态

> 完整详情见 `TECHNICAL_DEBT.md`（M-A4）。本节为快速索引。

**核心文件**：`organs/extension_market_client.py`（Phase 1–2 已实现：Browse/Install/Uninstall）

**Phase 3 待实现**：
| 功能 | 文件 | 状态 |
|------|------|------|
| Publish Flow（发布流程） | `extension_market_publisher.py` | 🔴 TODO |
| Reviews（评分与评论） | `extension_market_reviews.py` | 🔴 TODO |
| Hot Reload（运行时扩展热更新） | `extension_hot_reloader.py` | 🔴 TODO |
| EU Cost & Billing（能源单位计费） | 内联 stub | 🟡 部分设计 |

**约束**：
1. Phase 3 stub 保留为设计文档，不删除，待后续实现
2. 跨节点扩展发现（`cross_node_extension_discovery.py`）已存在，属于 Phase 4 扩展
