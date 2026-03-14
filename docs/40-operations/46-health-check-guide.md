---
Type: Guide
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Layer: L3
Summary: Health-check verification patterns for SharedBrain B-OS services and dependencies.
Tags:
- operations
- health
- probes
- verification
---

## 0. 形式化摘要 ≝

```logic
Document(HealthCheckGuide) :
    Define(Goal)    : 指导运维人员验证系统健康、就绪与依赖状态
    Define(Scope)   : 健康端点、探针语义、诊断与验收步骤
□ (Health_Verified ↔ Operators_can_distinguish_liveness_readiness_and_dependency_failures)
Constraint: "[!!] Probe semantics must stay consistent with current runtime contracts"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当任务涉及健康检查、探针或部署后验收时，优先参考本页。
>
> **使用时机**:
> 1. 配置 liveness/readiness 健康检查时
> 2. 部署后做服务验收和健康验证时
>
> **禁止行为**:
> - 不要把示例响应结构当作未经验证的接口承诺扩写到其他文档
# 健康检查验证指南

> **文档类型**: P0 - 健康检查标准
> **最后更新**: 2026-03-05
> **适用版本**: Harness V2 (2.0.0+)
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
## 健康检查频率

| 检查类型 | 频率 | 超时 |
|---------|------|------|
| Liveness Probe | 每 10 秒 | 5 秒 |
| Readiness Probe | 每 5 秒 | 3 秒 |
| 组件健康检查 | 每 30 秒 | 10 秒 |
| 完整健康检查 | 每 5 分钟 | 30 秒 |
## 相关文档

- [部署步骤](./45-detailed-deployment.md)
- [故障排查](../../troubleshooting/60-troubleshooting-guide.md)
- [监控指标](../monitoring/52-metrics-definition.md)

---

**签署**: @Prime
**日期**: 2026-03-05
**版本**: 1.0.0
