# SharedBrain B-OS 多实例部署指南

**版本**: v1.0.0
**适用环境**: Docker / Kubernetes / 裸机

---

## 📋 概述

本指南介绍如何部署和管理多个 SharedBrain B-OS 实例，包括：

- Docker 单机多实例部署
- 配置管理和环境变量
- 监控和运维最佳实践
- 故障排查和恢复

---

## 🐳 Docker 部署

### 前置要求

- Docker 20.10+
- Docker Compose 2.0+
- 至少 4GB 可用内存
- 至少 2 CPU 核心

### 快速开始

```bash
# 1. 克隆仓库
git clone https://github.com/yourorg/sharedbrain.git
cd sharedbrain

# 2. 构建镜像
docker build -f Dockerfile.multiprocess -t sharedbrain:5.5.0 .

# 3. 启动服务
docker-compose -f docker-compose.multi.yml up -d

# 4. 检查状态
docker-compose ps
```

### 多实例 Docker Compose 配置

创建 `docker-compose.multi.yml`:

```yaml
version: '3.8'

services:
  # 父实例
  sharedbrain-parent:
    image: sharedbrain:5.5.0
    container_name: sharedbrain-parent
    environment:
      - BOS_INSTANCE_ID=parent-001
      - BOS_API_PORT=7420
      - BOS_MCP_PORT=7421
      - BOS_MEMORY_LIMIT=1G
      - BOS_ENV=production
    ports:
      - "7420:7420"
      - "7421:7421"
    volumes:
      - sharedbrain-data:/app/data
      - sharedbrain-logs:/app/logs
    networks:
      - sharedbrain-net
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:7420/health"]
      interval: 30s
      timeout: 5s
      retries: 3

  # 子实例 1
  sharedbrain-child-1:
    image: sharedbrain:5.5.0
    container_name: sharedbrain-child-1
    environment:
      - BOS_INSTANCE_ID=child-001
      - BOS_API_PORT=8081
      - BOS_PARENT_PID=1  # Docker 中父进程 PID 通常是 1
      - BOS_MEMORY_LIMIT=512M
      - BOS_ORGANS=swarm,knowledge_graph
    ports:
      - "8081:8081"
    depends_on:
      - sharedbrain-parent
    networks:
      - sharedbrain-net
    deploy:
      resources:
        limits:
          memory: 512M
          cpus: '1'

  # 子实例 2
  sharedbrain-child-2:
    image: sharedbrain:5.5.0
    container_name: sharedbrain-child-2
    environment:
      - BOS_INSTANCE_ID=child-002
      - BOS_API_PORT=8082
      - BOS_MEMORY_LIMIT=512M
      - BOS_ORGANS=knowledge_graph,metabolic_monitor
    ports:
      - "8082:8082"
    depends_on:
      - sharedbrain-parent
    networks:
      - sharedbrain-net

volumes:
  sharedbrain-data:
  sharedbrain-logs:

networks:
  sharedbrain-net:
    driver: bridge
```

---

## ⚙️ 配置管理

### 环境变量参考

| 变量 | 必需 | 默认值 | 说明 |
|------|------|--------|------|
| `BOS_INSTANCE_ID` | 否 | `instance-{pid}` | 实例唯一标识符 |
| `BOS_API_PORT` | 否 | `7420` | HTTP API 端口 |
| `BOS_MCP_PORT` | 否 | `7421` | MCP 服务端口 |
| `BOS_HEALTH_PORT` | 否 | `8080` | 健康检查端口 |
| `BOS_MEMORY_LIMIT` | 否 | `1G` | 内存限制 |
| `BOS_CPU_LIMIT` | 否 | `2` | CPU 核心数限制 |
| `BOS_ENV` | 否 | `production` | 环境标识 |
| `BOS_LOG_LEVEL` | 否 | `INFO` | 日志级别 |
| `BOS_PARENT_PID` | 否 | - | 父实例 PID（子实例设置） |
| `BOS_ORGANS` | 否 | - | 激活的器官列表（逗号分隔） |

### 配置文件示例

`conf/multi-instance.yaml`:

```yaml
parent:
  port: 7420
  memory_limit: "1G"

child_template:
  base_port: 8081
  max_instances: 10
  default_memory: "512M"
  default_organs:
    - swarm
    - knowledge_graph

orchestration:
  auto_scaling:
    enabled: true
    min_instances: 1
    max_instances: 10
```

---

## 📊 监控和运维

### 健康检查

**端点**: `GET /health`

**响应示例**:

```json
{
  "status": "healthy",
  "instance_id": "parent-001",
  "pid": 12345,
  "uptime_seconds": 3600,
  "organs": ["swarm", "knowledge_graph"],
  "memory_usage_mb": 512,
  "cpu_usage_percent": 25.5
}
```

### 监控指标

访问 Prometheus 端点：`GET /metrics`

```bash
# 查询实例指标
curl http://localhost:7420/metrics

# 关键指标
bos_instance_uptime_seconds 3600
bos_organs_active_count 3
bos_memory_usage_bytes 536870912
bos_cpu_usage_percent 25.5
```

### 日志管理

日志文件位置：
- 主日志：`logs/bos.log`
- 实例日志：`logs/instance_{instance_id}.log`
- 子实例日志：`logs/child_{pid}.log`

**查看日志**:

```bash
# 实时查看父实例日志
docker logs -f sharedbrain-parent

# 查看特定子实例日志
docker logs sharedbrain-child-1

# 查看过去 100 行
docker logs --tail 100 sharedbrain-parent
```

---

## 🔧 故障排查

### 问题：实例无法启动

**症状**: 容器启动后立即退出

**排查步骤**:

1. 检查日志
   ```bash
   docker logs sharedbrain-parent
   ```

2. 检查端口冲突
   ```bash
   netstat -tulpn | grep 7420
   ```

3. 检查资源限制
   ```bash
   docker stats
   ```

**解决方案**:
- 更换可用端口
- 增加内存限制
- 检查配置文件语法

---

### 问题：子实例连接失败

**症状**: 子实例启动但无法与父实例通信

**排查步骤**:

1. 检查网络连接
   ```bash
   docker exec sharedbrain-child-1 ping sharedbrain-parent
   ```

2. 检查防火墙规则
   ```bash
   iptables -L -n
   ```

3. 检查脐带协议配置
   ```bash
   docker exec sharedbrain-parent cat conf/multi-instance.yaml
   ```

---

### 问题：性能下降

**症状**: 响应延迟增加，CPU 使用率高

**排查步骤**:

1. 监控资源使用
   ```bash
   docker stats
   ```

2. 检查日志错误
   ```bash
   docker logs sharedbrain-parent | grep ERROR
   ```

3. 检查器官状态
   ```bash
   curl http://localhost:7420/organs/status
   ```

**解决方案**:
- 增加实例数量（水平扩展）
- 调整内存限制
- 禁用非必要器官

---

## 🚀 性能优化

### 资源分配建议

| 场景 | CPU | 内存 | 实例数 |
|------|-----|------|--------|
| 开发环境 | 1 | 512M | 1 |
| 小规模生产 | 2 | 1G | 2-3 |
| 中规模生产 | 4 | 2G | 5-10 |
| 大规模生产 | 8 | 4G | 10+ |

### 网络优化

```yaml
# docker-compose.yml
networks:
  sharedbrain-net:
    driver: bridge
    ipam:
      config:
        - subnet: 172.28.0.0/16
    driver_opts:
      com.docker.network.driver.mtu: 9000  # Jumbo frames
```

---

## 📚 相关文档

- [繁殖能力用户指南](../features/reproduction.md)
- [Docker 最佳实践](../../deployment/docker-best-practices.md)
- [监控和告警配置](../../operations/monitoring.md)

---

**维护者**: @Team-Alpha
**最后更新**: 2026-03-20
