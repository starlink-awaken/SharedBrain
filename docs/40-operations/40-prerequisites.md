---
Type: Guide
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Layer: L3
Summary: Deployment prerequisites and environment requirements for SharedBrain B-OS.
Tags:
- operations
- deployment
- prerequisites
- environment
---

## 0. 形式化摘要 ≝

```logic
Document(Prerequisites) :
    Define(Goal)    : 明确部署前必须满足的环境、依赖和资源要求
    Define(Scope)   : 硬件、系统依赖、网络和基础设施检查项
□ (Deployable ↔ Environment_meets_documented_prerequisites)
Constraint: "[!!] Prerequisites must be actionable and operator-facing"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当用户准备部署或排查环境不满足条件时，先使用本页确认前置要求。
>
> **使用时机**:
> 1. 首次部署前做环境核查时
> 2. 排查安装和部署前置依赖问题时
>
> **禁止行为**:
> - 不要把本页当成详细部署步骤；具体流程请转到 deployment guide
# 环境要求和前置条件

> **文档类型**: P0 - 生产部署前置条件
> **最后更新**: 2026-03-05
> **适用版本**: Harness V2 (2.0.0+)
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
**签署**: @Prime
**日期**: 2026-03-05
**版本**: 1.0.0
