---
Type: ModuleNavigator
Layer: L2
Domain: organs
Module: D-Gateway
Status: ACTIVE
Updated: 2026-03-07
Authority: 3
Compiled-From: []
Keywords: [gateway, API, REST, FastAPI, auth, P2P, network, BOS_API_PORT, 7420]
---

# 🚪 D-Gateway — API 网关联邦域

## ⚡ 快查

- 新增 REST 端点 → `organs/routers/` 或 `organs/api/`
- 修改认证逻辑 → `organs/auth/`
- 修改 P2P 发现 → `organs/discovery/` 或 `organs/synapse_link.py`
- 端口配置：API=7420，Health=8080
- BOS-URI 网关路由 → `organs/uri_gateway.py`

## 🗺️ 位置与职责

> `organs/D-Gateway/` 是 B-OS 的对外通信层，提供 FastAPI-based HTTP 网关、OAuth2/JWT 认证、令牌桶限流、跨节点联邦路由、WebSocket 连接管理和 Prometheus 可观测性。

**端口**: `BOS_API_PORT=7420`（HTTP API）, `BOS_HEALTH_PORT=8080`（健康检查）

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `organs/api_gateway.py` | RESTful 网关核心：路由、OAuth2/JWT 验证、限流、CORS、错误处理 | 修改 HTTP 端点、认证逻辑 |
| `organs/oauth2_server.py` | OAuth2 令牌签发与验证；auth rate limiting (5/60s) | 修改 token 生命周期、OAuth2 流程 |
| `organs/rate_limiter.py` | 令牌桶限流器 | 修改限流策略 |
| `organs/federation_router.py` | 跨节点路由 + 熔断器 (CLOSED/OPEN/HALF-OPEN) | 修改联邦路由、熔断逻辑 |
| `organs/cross_node_router.py` | 跨节点 HTTP dispatch + 指数退避重试（3次） | 修改节点间通信 |
| `organs/cross_node_synapse.py` | 跨节点突触连接 | 修改节点间同步协议 |
| `organs/ws_server.py` | WebSocket 连接管理 | 修改实时双向通信 |
| `organs/auth_models.py` | 认证数据模型（OAuth2Client, AuthenticatedUser） | 修改认证数据结构 |
| `organs/interfaces.py` | Protocol ABCs（IOAuth2Server, IRateLimiter, IFederationRouter） | 修改接口约定 |
| `organs/soul_handshake.py` | 节点身份握手协议 | 修改节点注册/发现 |
| `organs/p2p_discovery.py` | P2P 节点发现 | 修改 P2P 网络拓扑 |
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
