---
Type: Organ
Status: ACTIVE
Version: 2.0.0
Owner: '@Sisyphus'
Layer: L2-Gateway
Summary: RESTful API gateway with OAuth2/JWT auth, rate limiting, federation routing, WebSocket support, and Prometheus metrics.
Tags:
- gateway
- api
- federation
- oauth2
Authority: organs/D-Gateway/AGENTS.md
---

# D-Gateway — API 网关联邦域

## 概述

D-Gateway 是 B-OS 的对外通信层，提供 RESTful HTTP 网关、OAuth2/JWT 认证、限流、跨节点联邦路由、WebSocket 支持和 Prometheus 可观测性。

**Full API documentation**: [`docs/API_REFERENCE.md`](docs/API_REFERENCE.md) (748 lines — endpoints, error codes, auth flows, deployment guide, incident runbook)

## 关键模块

| 文件 | 职责 |
|------|------|
| `organs/api_gateway.py` | RESTful 网关核心：路由、OAuth2/JWT 验证、限流、CORS、错误处理 |
| `organs/oauth2_server.py` | OAuth2 令牌签发与验证；auth rate limiting (5/60s) |
| `organs/rate_limiter.py` | 令牌桶限流器 |
| `organs/federation_router.py` | 跨节点路由 + 熔断器 (CLOSED/OPEN/HALF-OPEN) |
| `organs/cross_node_router.py` | 跨节点 HTTP dispatch + 指数退避重试 (3次) |
| `organs/ws_server.py` | WebSocket 连接管理 |
| `organs/auth_models.py` | 认证数据模型 (OAuth2Client, AuthenticatedUser) |
| `organs/interfaces.py` | Protocol ABCs (IOAuth2Server, IRateLimiter, IFederationRouter) |

## API Endpoints

| Endpoint | Method | Auth | Description |
|----------|--------|------|-------------|
| `/health` | GET | No | Health check with latency p50/p95 |
| `/metrics` | GET | No | Prometheus metrics (text format) |
| `/api/v1/handshake` | POST | Cluster Key | Node-to-node P2P handshake |
| `/api/v1/tasks/dispatch` | POST | Cluster Key | Remote task dispatch |
| `/api/v1/memory/fact_graph` | POST | Cluster Key | Cross-node memory query |

Responses always include `X-BOS-API-Version: 1.0` and `X-BOS-Module: D-Gateway` headers.

## Testing

**25 test files, 517 tests** in [`tests/unit/organs/D-Gateway/`](../../../../tests/unit/organs/D-Gateway/):

| Test File | Coverage |
|-----------|----------|
| `test_gateway.py` | Core routing, middleware, error handling |
| `test_oauth2_server.py` | Token issuance, validation, revocation |
| `test_circuit_breaker_states.py` | CLOSED/OPEN/HALF-OPEN state machine (22 tests) |
| `test_chaos_fault_injection.py` | Fault injection, retry exhaustion (22 tests) |
| `test_ws_fault_scenarios.py` | WebSocket disconnect/exception/malformed (19 tests) |
| `test_gateway_security_v2.py` | Auth rate limiting, /metrics, shutdown (36 tests) |
| `test_interface_contracts.py` | Protocol ABCs, version headers (16 tests) |
| `test_gateway_integration.py` | End-to-end integration (31 tests) |

Run: `python3 -m pytest tests/unit/organs/D-Gateway/ -q --timeout=30 --override-ini="addopts="`

## 部署

```bash
# Docker Compose
cd organs/D-Gateway/deploy && docker-compose up

# Kubernetes
kubectl apply -f organs/D-Gateway/deploy/k8s.yml

# 直接启动
BOS_CLUSTER_KEY=<key> SECRET_KEY=<secret> python3 -m organs.D_Gateway.organs.api_gateway
```

健康检查: `curl http://localhost:9000/health`
指标采集: `curl http://localhost:9001/metrics`

## 环境变量

| Variable | Required | Description |
|----------|----------|-------------|
| `BOS_CLUSTER_KEY` | **Yes** | 集群节点间通信密钥 (≥32 chars) |
| `SECRET_KEY` | **Yes** | JWT 签名密钥 |
| `BOS_GATEWAY_HOST` | No (0.0.0.0) | 监听地址 |
| `BOS_GATEWAY_PORT` | No (9000) | API 端口 |
| `BOS_METRICS_PORT` | No (9001) | Prometheus 指标端口 |
| `BOS_LOG_LEVEL` | No (INFO) | 日志级别 |

## 依赖

- `aiohttp>=3.9` — 异步 HTTP 服务器
- `httpx>=0.27` — 异步 HTTP 客户端 (跨节点请求)
- `PyJWT>=2.8` — JWT 令牌处理
- `websockets>=12` — WebSocket 支持

## 已知限制

- Auth failure tracking (`_auth_failures`) 重启后重置（无持久化）
- In-process metrics 不跨进程共享（多实例部署需 Prometheus 聚合）
- Circuit breaker 状态重启后重置

