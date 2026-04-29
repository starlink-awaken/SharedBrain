# SharedBrain Docker 快速启动指南

> 本指南帮助你在 **5 分钟内** 让 SharedBrain B-OS 容器跑起来。

**目标：**
- ✅ `docker pull ghcr.io/starlink-awaken/sharedbrain/sharedbrain:latest` 成功
- ✅ 容器启动时间 < 30 秒
- ✅ 健康检查通过 (`/health/simple` 返回 `{"status":"ok"}`)

---

## 前置条件

- Docker 20.10+ 已安装
- 网络可访问 `ghcr.io`

```bash
docker --version   # 推荐 24.0+
docker compose version  # 推荐 v2.20+
```

---

## 方式一：一行命令运行（推荐）

```bash
# 启动 B-OS 守护进程（端口 7420/7421/8080）
docker run -d \
  --name sharedbrain \
  -p 7420:7420 \
  -p 7421:7421 \
  -p 8080:8080 \
  -v sharedbrain-data:/app/data \
  -v sharedbrain-logs:/app/logs \
  --restart unless-stopped \
  ghcr.io/starlink-awaken/sharedbrain/sharedbrain:latest
```

**验证：**

```bash
# 等待 30 秒后检查健康状态
sleep 30 && curl -sf http://localhost:8080/health/simple

# 完整健康报告
curl -s http://localhost:8080/health | python -m json.tool
```

---

## 方式二：使用 Docker Compose（本地开发）

### 1. 创建 `docker-compose.yml`

```yaml
# docker-compose.yml
services:
  bos-daemon:
    image: ghcr.io/starlink-awaken/sharedbrain/sharedbrain:latest
    container_name: sharedbrain
    restart: unless-stopped
    ports:
      - "7420:7420"   # FastAPI RPC API
      - "7421:7421"   # MCP Server
      - "8080:8080"   # Health + Metrics
    volumes:
      - sharedbrain-data:/app/data
      - sharedbrain-logs:/app/logs
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8080/health/simple"]
      interval: 30s
      timeout: 5s
      retries: 3
      start_period: 30s

volumes:
  sharedbrain-data:
  sharedbrain-logs:
```

### 2. 启动

```bash
docker compose up -d
docker compose logs -f   # 跟踪日志
```

### 3. 验证

```bash
# 健康检查
curl http://localhost:8080/health/simple

# Prometheus metrics
curl http://localhost:8080/metrics

# 查看容器状态
docker compose ps
docker inspect --format='{{.State.Health.Status}}' sharedbrain
```

---

## 方式三：本地构建（开发/测试）

```bash
git clone https://github.com/starlink-awaken/sharedbrain.git
cd sharedbrain

# 构建镜像（首次约 3-5 分钟）
docker build -f docs/deployment/Dockerfile . -t sharedbrain:local

# 运行
docker run -d \
  --name sharedbrain \
  -p 7420:7420 -p 7421:7421 -p 8080:8080 \
  -v $(pwd)/data:/app/data \
  sharedbrain:local

# 验证
sleep 30 && curl -sf http://localhost:8080/health/simple && echo "✅ 健康"
```

---

## 环境变量

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `PYTHONUNBUFFERED` | `1` | 实时日志输出 |
| `BOS_ROOT` | `/app/data` | 数据目录 |
| `BOS_HEALTH_PORT` | `8080` | 健康检查端口 |
| `BOS_API_PORT` | `7420` | FastAPI 端口 |
| `BOS_MCP_PORT` | `7421` | MCP Server 端口 |
| `BOS_LOG_LEVEL` | `INFO` | 日志级别 |

**示例：**

```bash
docker run -d \
  --name sharedbrain \
  -p 7420:7420 -p 7421:7421 -p 8080:8080 \
  -e BOS_LOG_LEVEL=DEBUG \
  -e PYTHONUNBUFFERED=1 \
  ghcr.io/starlink-awaken/sharedbrain/sharedbrain:latest
```

---

## 访问端点

| 端点 | 方法 | 说明 |
|------|------|------|
| `http://localhost:8080/health/simple` | GET | 轻量存活探针（< 50 ms）|
| `http://localhost:8080/health` | GET | 详细健康报告 |
| `http://localhost:8080/ready` | GET | K8s 就绪探针 |
| `http://localhost:8080/metrics` | GET | Prometheus 指标 |
| `http://localhost:7420/docs` | GET | FastAPI Swagger 文档 |

---

## 常见问题

### Q: 容器启动后 `healthcheck` 一直失败？

**原因：** 首次启动需要初始化数据库，可能超过 `start-period`。

```bash
# 查看日志
docker logs sharedbrain

# 手动检查
docker exec sharedbrain curl -sf http://localhost:8080/health/simple

# 如果只是慢，重启即可
docker restart sharedbrain
```

### Q: `docker pull` 失败？

```bash
# 登录 GitHub Container Registry
echo $GITHUB_TOKEN | docker login ghcr.io -u $GITHUB_USERNAME --password-stdin

# 然后重试
docker pull ghcr.io/starlink-awaken/sharedbrain/sharedbrain:latest
```

### Q: 想看实时日志？

```bash
docker logs -f sharedbrain
# 或带颜色
docker logs -f --tail 100 sharedbrain
```

### Q: 如何升级到新版本？

```bash
docker pull ghcr.io/starlink-awaken/sharedbrain/sharedbrain:latest
docker stop sharedbrain
docker rm sharedbrain
# 然后重新运行 docker run ...
```

---

## 清理

```bash
# 停止并删除容器
docker stop sharedbrain && docker rm sharedbrain

# 删除镜像
docker rmi ghcr.io/starlink-awaken/sharedbrain/sharedbrain:latest

# 删除数据卷（⚠️ 会丢失所有数据）
docker volume rm sharedbrain-data sharedbrain-logs
```

---

## 下一步

- 📖 [部署到 Kubernetes →](deployment-kubernetes.md)
- 📖 [生产环境配置 →](../02-configuration/production.md)
- 📖 [监控和告警 →](../../monitoring/)
