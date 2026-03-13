---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for 46-health-check-guide.md'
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



# 健康检查验证指南

> **文档类型**: P0 - 健康检查标准
> **最后更新**: 2026-03-05
> **适用版本**: Harness V2 (2.0.0+)

---

## 📋 目录

1. [健康检查端点](#健康检查端点)
2. [组件健康检查](#组件健康检查)
3. [健康检查脚本](#健康检查脚本)
4. [告警阈值](#告警阈值)

---

## 健康检查端点

### `/health` - 整体健康检查

**请求**:
```bash
GET http://localhost:8000/health
```

**响应 (健康)**:
```json
{
  "status": "healthy",
  "components": {
    "database": {"status": "healthy", "latency_ms": 2},
    "redis": {"status": "healthy", "latency_ms": 1},
    "llm_api": {"status": "healthy", "latency_ms": 150}
  },
  "uptime_seconds": 86400
}
```

**响应 (不健康)**:
```json
{
  "status": "unhealthy",
  "components": {
    "database": {"status": "unhealthy", "error": "connection refused"},
    "redis": {"status": "healthy", "latency_ms": 1}
  },
  "uptime_seconds": 3600
}
```

### `/ready` - 就绪检查

**用途**: Kubernetes readiness probe

**请求**:
```bash
GET http://localhost:8000/ready
```

**响应 (就绪)**:
```json
{"ready": true, "message": "服务已就绪"}
```

**响应 (未就绪)**:
```json
{"ready": false, "message": "数据库初始化中"}
```

### `/live` - 存活检查

**用途**: Kubernetes liveness probe

**请求**:
```bash
GET http://localhost:8000/live
```

**响应**:
```json
{"alive": true}
```

---

## 组件健康检查

### 数据库检查

```bash
# PostgreSQL 连接测试
docker compose exec postgres psql -U bos -d sharedbrain -c "SELECT 1"

# 连接数检查
docker compose exec postgres psql -U bos -d sharedbrain -c "SELECT count(*) FROM pg_stat_activity"

# 慢查询检查
docker compose exec postgres psql -U bos -d sharedbrain -c "SELECT * FROM pg_stat_statements ORDER BY mean_exec_time DESC LIMIT 5"
```

### Redis 检查

```bash
# Redis ping 测试
docker compose exec redis redis-cli ping

# 内存使用检查
docker compose exec redis redis-cli INFO memory | grep used_memory_human

# 连接数检查
docker compose exec redis redis-cli CLIENT LIST | wc -l
```

### LLM API 检查

```bash
# Anthropic API 测试
curl -X POST https://api.anthropic.com/v1/messages \
  -H "Authorization: Bearer $ANTHROPIC_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model": "claude-3-5-sonnet-20241022", "max_tokens": 10, "messages": [{"role": "user", "content": "Hi"}]}'

# 预期响应应包含 "content" 字段
```

---

## 健康检查脚本

### 自动化检查脚本

```bash
#!/bin/bash
# health_check.sh

set -e

HEALTH_URL="${1:-http://localhost:8000/health}"
TIMEOUT=30

echo "=== B-OS 健康检查 ==="
echo "检查 URL: $HEALTH_URL"
echo ""

# 检查 HTTP 响应
response=$(curl -s -w "\n%{http_code}" --max-time $TIMEOUT $HEALTH_URL)
http_code=$(echo "$response" | tail -n1)
body=$(echo "$response" | head -n-1)

if [ "$http_code" != "200" ]; then
    echo "❌ HTTP 状态码：$http_code (期望 200)"
    exit 1
fi

echo "✅ HTTP 状态码：$http_code"

# 检查整体状态
status=$(echo "$body" | jq -r '.status')
if [ "$status" != "healthy" ]; then
    echo "❌ 服务状态：$status (期望 healthy)"
    exit 1
fi

echo "✅ 服务状态：healthy"

# 检查组件状态
components=$(echo "$body" | jq -r '.components | keys[]')
for component in $components; do
    comp_status=$(echo "$body" | jq -r ".components[\"$component\"].status")
    if [ "$comp_status" = "healthy" ]; then
        echo "  ✅ $component: $comp_status"
    else
        echo "  ❌ $component: $comp_status"
        exit 1
    fi
done

echo ""
echo "=== 健康检查通过 ==="
```

### Kubernetes 探针配置

```yaml
# deployment.yml 中的探针配置
livenessProbe:
  httpGet:
    path: /live
    port: 8000
  initialDelaySeconds: 30
  periodSeconds: 10
  timeoutSeconds: 5
  failureThreshold: 3

readinessProbe:
  httpGet:
    path: /ready
    port: 8000
  initialDelaySeconds: 5
  periodSeconds: 5
  timeoutSeconds: 3
  failureThreshold: 3
```

---

## 告警阈值

### P0 - 严重告警

| 指标 | 阈值 | 动作 |
|------|------|------|
| 服务不可用 | `/health` 返回非 200 | 立即通知 |
| 数据库不可用 | `components.database.status != healthy` | 立即通知 |
| Redis 不可用 | `components.redis.status != healthy` | 立即通知 |
| LLM API 不可用 | 连续 5 次请求失败 | 立即通知 |

### P1 - 高优先级告警

| 指标 | 阈值 | 动作 |
|------|------|------|
| 响应延迟 | P99 > 5s | 30 分钟内响应 |
| 错误率 | > 5% | 30 分钟内响应 |
| 内存使用 | > 90% | 30 分钟内响应 |

### P2 - 中优先级告警

| 指标 | 阈值 | 动作 |
|------|------|------|
| CPU 使用 | > 80% 持续 5 分钟 | 4 小时内响应 |
| 磁盘使用 | > 75% | 4 小时内响应 |
| 连接数 | > 80% 最大连接数 | 4 小时内响应 |

---

## 健康检查频率

| 检查类型 | 频率 | 超时 |
|---------|------|------|
| Liveness Probe | 每 10 秒 | 5 秒 |
| Readiness Probe | 每 5 秒 | 3 秒 |
| 组件健康检查 | 每 30 秒 | 10 秒 |
| 完整健康检查 | 每 5 分钟 | 30 秒 |

---

## 故障诊断流程

```
健康检查失败
    │
    ▼
检查 HTTP 状态码
    │
    ├── 5xx → 检查应用日志
    ├── 4xx → 检查请求配置
    └── 0xx → 检查网络连通性
    │
    ▼
检查组件状态
    │
    ├── Database → 检查 PostgreSQL
    ├── Redis → 检查 Redis
    └── LLM API → 检查 API 密钥/网络
    │
    ▼
查看监控指标
    │
    ├── CPU/Memory → 资源瓶颈
    ├── Request/Response → 性能问题
    └── Error Rate → 错误分析
```

---

## 相关文档

- [部署步骤](./45-detailed-deployment.md)
- [故障排查](../../troubleshooting/60-troubleshooting-guide.md)
- [监控指标](../monitoring/52-metrics-definition.md)

---

**签署**: @Prime
**日期**: 2026-03-05
**版本**: 1.0.0
