---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for 45-detailed-deployment.md'
Tags:
- auto-metadata
Authority: docs/AGENTS.md
---

## 0. 形式化摘要 ≝

```logic
Document(Name) :
    Define(Goal)    : [待补充 - 一句话描述文档目标]
    Define(Scope)   : [待补充 - 适用范围]
□ (Success_Criteria)
Constraint: "[!!]" (关键约束)
```

## 🤖 AI Semantic Context

> **AI 指引**: [待补充 - AI 应如何理解和使用此文档]
>
> **使用时机**:
> 1. [场景 1 - 待补充]
> 2. [场景 2 - 待补充]
>
> **禁止行为**:
> - [禁止事项 1 - 待补充]



# 详细部署步骤

> **文档类型**: P0 - 生产部署指南
> **最后更新**: 2026-03-05
> **适用版本**: Harness V2 (2.0.0+)

---

## 📋 目录

1. [部署概览](#部署概览)
2. [Docker Compose 部署](#docker-compose-部署)
3. [Kubernetes 部署](#kubernetes-部署)
4. [部署后验证](#部署后验证)
5. [日常运维](#日常运维)

---

## 部署概览

### 部署架构图

```
┌─────────────────────────────────────────────────────────────┐
│                    B-OS Harness V2                           │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │   B-OS      │  │  Prometheus │  │   Grafana   │         │
│  │   Core      │  │   Metrics   │  │ Dashboard   │         │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘         │
│         │                │                │                 │
│         └────────────────┼────────────────┘                 │
│                          │                                  │
│  ┌───────────────────────┴───────────────────────┐         │
│  │            Redis + PostgreSQL                  │         │
│  └───────────────────────────────────────────────┘         │
└─────────────────────────────────────────────────────────────┘
```

### 部署模式

| 模式 | 适用场景 | 资源要求 |
|------|---------|---------|
| Docker Compose | 开发/测试/小规模生产 | 单机 |
| Kubernetes | 大规模生产 | 集群 |

---

## Docker Compose 部署

### 步骤 1: 克隆代码

```bash
# 克隆仓库
git clone <repository-url>
cd SharedBrain

# 切换到稳定分支
git checkout main
```

### 步骤 2: 配置环境

```bash
# 复制环境配置模板
cp .env.example .env

# 编辑环境变量
vim .env
# 或使用编辑器修改
```

**关键配置项**:
```bash
# 必需配置
BOS_ENV=production
ANTHROPIC_API_KEY=sk-ant-xxx
DATABASE_URL=postgresql://bos:password@postgres:5432/sharedbrain
REDIS_URL=redis://redis:6379/0
```

### 步骤 3: 启动服务

```bash
cd deployments/harness-v2

# 启动所有服务（后台运行）
docker compose up -d

# 查看启动日志
docker compose logs -f
```

### 步骤 4: 验证部署

```bash
# 检查服务状态
docker compose ps

# 应看到以下服务:
# - harness-core (healthy)
# - postgres (healthy)
# - redis (healthy)
# - prometheus (healthy)
# - grafana (healthy)
```

### 步骤 5: 数据库初始化

```bash
# 运行数据库迁移
docker compose exec harness-core python3 -m bos.db.migrate

# 验证数据表
docker compose exec postgres psql -U bos -d sharedbrain -c "\dt"
```

---

## Kubernetes 部署

### 前提条件

- Kubernetes 集群 1.25+
- kubectl 已配置
- 存储类 (StorageClass) 已配置
- Ingress Controller 已安装（可选）

### 步骤 1: 创建命名空间

```bash
cd deployments/harness-v2/k8s

# 创建命名空间
kubectl apply -f namespace.yml

# 验证
kubectl get namespace bos-system
```

### 步骤 2: 配置 ConfigMap

```bash
# 编辑配置
vim configmap.yml

# 应用配置
kubectl apply -f configmap.yml

# 验证
kubectl get configmap -n bos-system
```

### 步骤 3: 创建持久化存储

```bash
# 应用 PVC
kubectl apply -f pvc.yml

# 验证
kubectl get pvc -n bos-system
```

### 步骤 4: 部署应用

```bash
# 应用 Deployment
kubectl apply -f deployment.yml

# 验证 Pod 状态
kubectl get pods -n bos-system
kubectl describe pod <pod-name> -n bos-system
```

### 步骤 5: 暴露服务

```bash
# 应用 Service
kubectl apply -f service.yml

# 验证 Service
kubectl get svc -n bos-system

# 获取访问地址
kubectl port-forward svc/harness-core -n bos-system 8000:8000
```

### 步骤 6: 配置自动伸缩（可选）

```bash
# 应用 HPA
kubectl apply -f hpa.yml

# 验证 HPA
kubectl get hpa -n bos-system
```

---

## 部署后验证

### 健康检查

```bash
# API 健康检查
curl http://localhost:8000/health

# 预期响应:
# {"status": "healthy", "components": {...}}
```

### 功能验证

```bash
# 1. 验证 API 响应
curl http://localhost:8000/api/v1/status

# 2. 验证 WebSocket 连接
# 使用 wscat 或浏览器连接 ws://localhost:8000/ws

# 3. 验证任务提交
curl -X POST http://localhost:8000/api/v1/tasks \
  -H "Content-Type: application/json" \
  -d '{"intent": "测试任务"}'
```

### 监控验证

```bash
# 访问 Prometheus
open http://localhost:9090

# 访问 Grafana
open http://localhost:3000
# 默认账号：admin/admin
```

---

## 日常运维

### 日志查看

```bash
# 查看实时日志
docker compose logs -f harness-core

# 查看特定时间范围
docker compose logs --since="2026-03-05T10:00:00" harness-core

# 导出日志
docker compose logs harness-core > logs.txt
```

### 服务重启

```bash
# 重启单个服务
docker compose restart harness-core

# 重启所有服务
docker compose restart

# 完全重建
docker compose down
docker compose up -d
```

### 数据备份

```bash
# 备份 PostgreSQL
docker compose exec postgres pg_dump -U bos sharedbrain > backup-$(date +%Y%m%d).sql

# 备份 Redis
docker compose exec redis redis-cli SAVE
docker compose cp redis:/data/dump.rdb ./redis-backup-$(date +%Y%m%d).rdb
```

### 服务扩容

```bash
# Docker Compose 扩容
docker compose up -d --scale harness-core=3

# Kubernetes 扩容
kubectl scale deployment harness-core -n bos-system --replicas=3
```

---

## 回滚步骤

### Docker Compose 回滚

```bash
# 1. 停止当前版本
docker compose down

# 2. 切换到之前的版本
git checkout <previous-tag>

# 3. 重新启动
docker compose up -d
```

### Kubernetes 回滚

```bash
# 查看回滚历史
kubectl rollout history deployment/harness-core -n bos-system

# 回滚到上一个版本
kubectl rollout undo deployment/harness-core -n bos-system

# 回滚到特定版本
kubectl rollout undo deployment/harness-core -n bos-system --to-revision=2
```

---

## 常见问题

### Q: 服务启动失败

```bash
# 查看详细日志
docker compose logs harness-core

# 检查配置
docker compose config

# 验证网络连接
docker compose exec harness-core ping postgres
```

### Q: 数据库连接失败

```bash
# 检查数据库服务
docker compose ps postgres

# 测试连接
docker compose exec harness-core python3 -c "from db import Engine; Engine.connect()"

# 查看数据库日志
docker compose logs postgres
```

### Q: 内存不足

```bash
# 调整容器内存限制
# 编辑 docker-compose.yml:
# services:
#   harness-core:
#     deploy:
#       resources:
#         limits:
#           memory: 4G
```

---

## 下一步

部署完成后，继续:

1. [健康检查指南](./46-health-check-guide.md)
2. [监控配置指南](./47-monitoring-setup.md)
3. [故障排查指南](../../troubleshooting/60-troubleshooting-guide.md)

---

**签署**: @Prime
**日期**: 2026-03-05
**版本**: 1.0.0
