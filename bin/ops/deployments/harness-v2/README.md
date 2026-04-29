---
Type: Document
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
# Harness V2 生产部署指南

**版本**: 2.0.0
**更新日期**: 2026-03-04

---

## 架构概览

```
┌─────────────────────────────────────────────────────────────────┐
│                      Harness V2 部署架构                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐         │
│  │   Harness   │◄──►│   Ollama    │    │ Prometheus  │         │
│  │   V2 Core   │    │   (LLM)     │    │  (Metrics)  │         │
│  └──────┬──────┘    └─────────────┘    └──────┬──────┘         │
│         │                                       │                │
│         ▼                                       ▼                │
│  ┌─────────────┐                       ┌─────────────┐          │
│  │  Snapshots  │                       │   Grafana   │          │
│  │   (CoW)     │                       │ (Dashboard) │          │
│  └─────────────┘                       └─────────────┘          │
│                                                                  │
│  ┌─────────────┐    ┌─────────────┐                             │
│  │   Jaeger    │    │    BOS      │                             │
│  │  (Tracing)  │    │  (Core OS)  │                             │
│  └─────────────┘    └─────────────┘                             │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 快速开始

### Docker Compose 部署 (推荐开发环境)

```bash
# 1. 进入部署目录
cd deployments/harness-v2

# 2. 构建并部署
./deploy.sh -m docker-compose -e production -b

# 3. 查看状态
docker-compose ps

# 4. 查看日志
docker-compose logs -f harness
```

### Kubernetes 部署 (推荐生产环境)

```bash
# 1. 构建镜像
./deploy.sh -m k8s -b

# 2. 部署到 K8s
./deploy.sh -m k8s -e production

# 3. 查看状态
kubectl get pods -n harness-v2

# 4. 端口转发
kubectl port-forward svc/harness-v2 7420:7420 -n harness-v2
```

---

## 环境变量

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `HARNESS_VERSION` | 2.0.0 | 版本号 |
| `OLLAMA_BASE_URL` | http://ollama:11434 | Ollama 服务地址 |
| `LLM_PROVIDER` | ollama | LLM 提供商 |
| `TOKEN_THRESHOLD` | 2000 | 输出整形阈值 |
| `SNAPSHOT_BACKEND` | auto | 快照存储后端 |
| `ARENA_PARALLELISM` | 4 | Arena 并行度 |
| `METRICS_PORT` | 9090 | 指标端口 |
| `LOG_LEVEL` | INFO | 日志级别 |

---

## 服务端口

| 服务 | 端口 | 说明 |
|------|------|------|
| Harness API | 7420 | B-OS API |
| Prometheus | 9090/9091 | 指标采集 |
| Grafana | 3000 | 可视化面板 |
| Ollama | 11434 | LLM 服务 |
| Jaeger | 16686 | 分布式追踪 |

---

## 存储

### Docker Compose

| 卷名 | 用途 | 大小 |
|------|------|------|
| harness-snapshots | 快照存储 | 动态 |
| harness-models | 模型缓存 | 动态 |
| ollama-data | Ollama 数据 | 动态 |

### Kubernetes

| PVC | 用途 | 大小 | 访问模式 |
|-----|------|------|----------|
| harness-snapshots | 快照存储 | 100Gi | RWO |
| harness-models | 模型缓存 | 50Gi | RWO |
| harness-shared | 共享存储 | 200Gi | RWX |

---

## 监控

### Prometheus 指标

- `harness_reshaper_requests_total` - 输出整形请求数
- `harness_reshaper_latency_seconds` - 整形延迟
- `harness_snapshot_duration_seconds` - 快照耗时
- `harness_rollback_total` - 回滚次数
- `harness_arena_tests_total` - Arena 测试数

### Grafana 面板

访问 `http://localhost:3000` (默认账号: admin/admin)

---

## 故障排查

### 检查服务状态

```bash
# Docker Compose
docker-compose ps
docker-compose logs harness

# K8s
kubectl get pods -n harness-v2
kubectl logs -f docs/deployment/harness-v2 -n harness-v2
```

### 健康检查

```bash
curl http://localhost:7420/health
```

### 清理部署

```bash
# Docker Compose
./deploy.sh -m docker-compose -d

# K8s
./deploy.sh -m k8s -d
```

---

## 安全建议

1. **生产环境**:
   - 使用 `strict` 签名验证模式
   - 配置 HTTPS/TLS
   - 启用网络隔离
   - 定期更新基础镜像

2. **访问控制**:
   - 限制 Prometheus 访问
   - 配置 Grafana 强密码
   - 使用 K8s RBAC

3. **数据保护**:
   - 定期备份快照
   - 加密敏感配置
   - 审计日志记录

---

## 扩展阅读

- [Harness V2 技术规格](../../harness-v2-revised-specification.md)
- [AGENTS.md](../../AGENTS.md) - 开发指南
- [docs/archive/root_cleanup_20260428/SOUL.md](../../docs/archive/root_cleanup_20260428/SOUL.md) - 系统宪法
