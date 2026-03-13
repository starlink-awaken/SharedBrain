---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for 40-prerequisites.md'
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



# 环境要求和前置条件

> **文档类型**: P0 - 生产部署前置条件
> **最后更新**: 2026-03-05
> **适用版本**: Harness V2 (2.0.0+)

---

## 📋 目录

1. [硬件要求](#硬件要求)
2. [软件要求](#软件要求)
3. [网络要求](#网络要求)
4. [依赖服务](#依赖服务)
5. [环境检查清单](#环境检查清单)

---

## 硬件要求

### 最低配置

| 组件 | 要求 | 说明 |
|------|------|------|
| CPU | 4 核 64 位处理器 | 支持 Docker 虚拟化 |
| 内存 | 8 GB RAM | 最低运行需求 |
| 存储 | 50 GB 可用空间 | SSD 推荐 |
| 网络 | 10 Mbps 带宽 | 基本网络通信 |

### 推荐配置

| 组件 | 要求 | 说明 |
|------|------|------|
| CPU | 8 核 64 位处理器 | 支持多 Agent 并行 |
| 内存 | 16 GB RAM | 推荐生产环境 |
| 存储 | 100 GB 可用空间 | NVMe SSD |
| 网络 | 100 Mbps 带宽 | 推荐生产环境 |

### 生产环境配置

| 组件 | 要求 | 说明 |
|------|------|------|
| CPU | 16 核 + 64 位处理器 | 高负载场景 |
| 内存 | 32 GB RAM | 大规模 Agent 集群 |
| 存储 | 500 GB+ 可用空间 | RAID 配置 |
| 网络 | 1 Gbps 带宽 | 企业级部署 |

---

## 软件要求

### 操作系统

**支持的操作系统**:

| 操作系统 | 版本 | 状态 |
|---------|------|------|
| macOS | 13.0+ (Ventura) | ✅ 支持 |
| Ubuntu | 22.04 LTS / 24.04 LTS | ✅ 支持 |
| Debian | 11+ | ✅ 支持 |
| CentOS | 8+ | ⚠️ 有限支持 |
| Windows | 10/11 (WSL2) | ⚠️ 开发环境 only |

### 必需软件

| 软件 | 最低版本 | 推荐版本 | 安装命令 |
|------|---------|---------|---------|
| Python | 3.11 | 3.13+ | `python3 --version` |
| Docker | 24.0 | 25.0+ | 见下方 |
| Docker Compose | 2.20 | 2.24+ | `docker compose version` |
| Git | 2.30 | 2.40+ | `git --version` |

### Docker 安装

**Ubuntu/Debian**:
```bash
# 卸载旧版本
sudo apt-get remove docker docker-engine docker.io containerd runc

# 安装依赖
sudo apt-get update
sudo apt-get install -y apt-transport-https ca-certificates curl gnupg lsb-release

# 添加 Docker GPG 密钥
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /usr/share/keyrings/docker-archive-keyring.gpg

# 添加仓库
echo "deb [arch=amd64 signed-by=/usr/share/keyrings/docker-archive-keyring.gpg] https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# 安装 Docker
sudo apt-get update
sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin

# 验证安装
docker --version
docker compose version
```

**macOS**:
```bash
# 使用 Homebrew 安装
brew install --cask docker

# 或从官网下载 Docker Desktop
# https://www.docker.com/products/docker-desktop
```

### Python 依赖

```bash
# 创建虚拟环境（推荐）
python3.13 -m venv .venv
source .venv/bin/activate  # Linux/macOS
# 或 .venv\\Scripts\\activate  # Windows

# 安装依赖
pip install -r requirements/core.txt
pip install -r requirements/dev.txt
```

---

## 网络要求

### 端口要求

| 端口 | 协议 | 用途 | 必需 |
|------|------|------|------|
| 8000 | TCP | B-OS API 服务 | ✅ |
| 8080 | TCP | 监控仪表板 | ⚠️ 可选 |
| 9090 | TCP | Prometheus 指标 | ⚠️ 可选 |
| 3000 | TCP | Grafana 可视化 | ⚠️ 可选 |
| 6379 | TCP | Redis 缓存 | ✅ |
| 5432 | TCP | PostgreSQL 数据库 | ✅ |

### 防火墙配置

**入站规则**:
```bash
# 允许 API 访问
sudo ufw allow 8000/tcp

# 允许监控访问（可选）
sudo ufw allow 9090/tcp
sudo ufw allow 3000/tcp

# 允许 SSH（远程管理）
sudo ufw allow 22/tcp
```

**出站规则**:
```bash
# 允许所有出站（默认）
sudo ufw allow out anywhere
```

### DNS 要求

需要解析以下外部服务:

| 域名 | 用途 |
|------|------|
| api.anthropic.com | Claude API |
| api.openai.com | OpenAI API (可选) |
| registry.npmjs.org | NPM 包 (可选) |
| pypi.org | Python 包 |
| github.com | GitHub 集成 (可选) |

---

## 依赖服务

### Redis (必需)

**版本要求**: Redis 7.0+

**本地运行**:
```bash
docker run -d --name redis \
  -p 6379:6379 \
  -v redis_data:/data \
  redis:7-alpine
```

**远程连接**:
```bash
# 测试连接
redis-cli -h <redis-host> -p <redis-port> ping
# 应返回 PONG
```

### PostgreSQL (必需)

**版本要求**: PostgreSQL 15+

**本地运行**:
```bash
docker run -d --name postgres \
  -p 5432:5432 \
  -v postgres_data:/var/lib/postgresql/data \
  -e POSTGRES_USER=bos \
  -e POSTGRES_PASSWORD=<secure-password> \
  -e POSTGRES_DB=sharedbrain \
  postgres:15-alpine
```

**验证连接**:
```bash
psql postgresql://bos:<password>@localhost:5432/sharedbrain -c "SELECT 1"
```

### Ollama (可选 - 本地 LLM)

**版本要求**: Ollama 0.1+

**安装**:
```bash
# macOS
brew install ollama

# Linux
curl -fsSL https://ollama.com/install.sh | sh
```

**拉取模型**:
```bash
ollama pull llama2
ollama pull nomic-embed-text
```

---

## 环境变量配置

### 基础配置

创建 `.env` 文件:

```bash
# B-OS 基础配置
BOS_ROOT=/Volumes/Model/Workspace/SharedBrain
BOS_ENV=production
BOS_LOG_LEVEL=INFO

# 数据库配置
DATABASE_URL=postgresql://bos:<password>@localhost:5432/sharedbrain
REDIS_URL=redis://localhost:6379/0

# LLM 配置 (至少配置一个)
ANTHROPIC_API_KEY=sk-ant-xxx
# 或
OPENAI_API_KEY=sk-xxx
# 或 (本地)
OLLAMA_BASE_URL=http://localhost:11434

# Redis 配置
REDIS_HOST=localhost
REDIS_PORT=6379

# 监控配置
ENABLE_MONITORING=true
PROMETHEUS_PORT=9090
```

### 环境变量验证

```bash
# 验证环境变量
source .env
echo "BOS_ROOT: $BOS_ROOT"
echo "DATABASE_URL: $DATABASE_URL"
echo "REDIS_URL: $REDIS_URL"
```

---

## 环境检查清单

### 预安装检查脚本

运行以下脚本检查环境:

```bash
#!/bin/bash
# check_prerequisites.sh

echo "=== SharedBrain B-OS 环境检查 ==="
echo ""

# 检查 Python
echo "检查 Python..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    echo "✅ $PYTHON_VERSION"
else
    echo "❌ Python 3 未安装"
    exit 1
fi

# 检查 Docker
echo "检查 Docker..."
if command -v docker &> /dev/null; then
    DOCKER_VERSION=$(docker --version)
    echo "✅ $DOCKER_VERSION"
else
    echo "❌ Docker 未安装"
    exit 1
fi

# 检查 Docker Compose
echo "检查 Docker Compose..."
if docker compose version &> /dev/null; then
    COMPOSE_VERSION=$(docker compose version)
    echo "✅ $COMPOSE_VERSION"
else
    echo "❌ Docker Compose 未安装"
    exit 1
fi

# 检查 Git
echo "检查 Git..."
if command -v git &> /dev/null; then
    GIT_VERSION=$(git --version)
    echo "✅ $GIT_VERSION"
else
    echo "❌ Git 未安装"
fi

# 检查 Redis 连接
echo "检查 Redis 连接..."
if redis-cli ping &> /dev/null; then
    echo "✅ Redis 可连接"
else
    echo "⚠️ Redis 不可连接 (可选)"
fi

# 检查磁盘空间
echo "检查磁盘空间..."
DISK_SPACE=$(df -h . | tail -1 | awk '{print $4}')
echo "✅ 可用空间：$DISK_SPACE"

echo ""
echo "=== 检查完成 ==="
```

### 检查清单

在继续部署前，确保以下所有项都为 ✅:

- [ ] Python 3.13+ 已安装
- [ ] Docker 24.0+ 已安装并运行
- [ ] Docker Compose 2.20+ 已安装
- [ ] Git 2.30+ 已安装
- [ ] 至少 50GB 可用磁盘空间
- [ ] Redis 服务可连接 (或已配置 Docker 网络)
- [ ] 至少一个 LLM API 密钥已配置
- [ ] 防火墙端口已开放
- [ ] 环境变量 `.env` 文件已创建

---

## 故障排查

### 常见问题

**Q: Docker 启动失败**
```bash
# macOS: 重启 Docker Desktop
# Linux: 检查 Docker 服务
sudo systemctl status docker
sudo systemctl start docker
```

**Q: Python 版本过低**
```bash
# 使用 pyenv 安装新版本
brew install pyenv
pyenv install 3.13.0
pyenv global 3.13.0
```

**Q: 端口被占用**
```bash
# 查找占用端口的进程
lsof -i :8000
# 或
netstat -tulpn | grep 8000
```

**Q: 环境变量未加载**
```bash
# 确保 source .env
source .env
# 或在部署脚本中指定
export $(cat .env | xargs)
```

---

## 下一步

环境检查通过后，继续:

1. [详细部署步骤](./45-detailed-deployment.md)
2. [健康检查指南](./46-health-check-guide.md)
3. [故障排查指南](../../troubleshooting/60-troubleshooting-guide.md)

---

**签署**: @Prime
**日期**: 2026-03-05
**版本**: 1.0.0
