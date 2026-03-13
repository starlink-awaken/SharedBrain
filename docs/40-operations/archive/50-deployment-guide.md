---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for 50-deployment-guide.md'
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



# SharedBrain 部署指南

> **版本**: 2.0.0 | **更新日期**: 2026-03-02 | **面向**: 运维人员

## 概述

本指南介绍如何在不同环境中部署 SharedBrain 系统。

## 部署架构

### 单机部署

适用于开发、测试和小规模使用：

```
┌─────────────────────────────────┐
│      SharedBrain Instance       │
│                                 │
│  ┌──────────┐  ┌──────────┐   │
│  │Z-Core    │  │Z-Micro   │   │
│  │Z-Spore   │  │kernel    │   │
│  └──────────┘  └──────────┘   │
│                                 │
│  ┌──────────────────────────┐  │
│  │     D-Domains            │  │
│  │  (6 个功能域)             │  │
│  └──────────────────────────┘  │
│                                 │
│  ┌──────────────────────────┐  │
│  │  SQLite + Git + Files    │  │
│  └──────────────────────────┘  │
└─────────────────────────────────┘
```

### 分布式部署

适用于生产环境和大规模使用：

```
┌─────────────────┐
│  Load Balancer  │
└────────┬────────┘
         │
    ┌────┴────┬────────┬────────┐
    │         │        │        │
┌───▼───┐ ┌──▼───┐ ┌──▼───┐ ┌──▼───┐
│Node 1 │ │Node 2│ │Node 3│ │Node N│
│Core   │ │Core  │ │Core  │ │Core  │
└───┬───┘ └──┬───┘ └──┬───┘ └──┬───┘
    │        │        │        │
    └────────┴────────┴────────┘
             │
    ┌────────▼────────┐
    │  Shared Storage │
    │  (NFS/S3)       │
    └─────────────────┘
    ┌─────────────────┐
    │  Database       │
    │  (PostgreSQL)   │
    └─────────────────┘
```

## 环境准备

### 系统要求

**最低配置**:
- CPU: 2 核
- 内存: 4GB
- 磁盘: 20GB
- 操作系统: Linux (Ubuntu 20.04+, CentOS 8+)

**推荐配置**:
- CPU: 4 核+
- 内存: 8GB+
- 磁盘: 50GB+ SSD
- 操作系统: Ubuntu 22.04 LTS

### 依赖安装

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install -y python3.9 python3-pip git

# CentOS/RHEL
sudo yum install -y python39 python3-pip git

# 验证安装
python3 --version  # 应该 >= 3.9
git --version
```

### 可选依赖

```bash
# Docker (用于容器化部署)
curl -fsSL https://get.docker.com | sh
sudo usermod -aG docker $USER

# Ollama (用于本地 LLM)
curl -fsSL https://ollama.ai/install.sh | sh

# Nginx (用于反向代理)
sudo apt install -y nginx
```

## 单机部署

### 1. 下载代码

```bash
# 克隆仓库
git clone <repository-url> /opt/sharedbrain
cd /opt/sharedbrain

# 或使用发布包
wget <release-url>/sharedbrain-v2.0.0.tar.gz
tar -xzf sharedbrain-v2.0.0.tar.gz
cd sharedbrain-v2.0.0
```

### 2. 配置环境

```bash
# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 安装依赖
# 推荐使用 Python 3.10+ 环境

# 核心运行时
pip install -r requirements/core.txt

# 如果需要向量记忆功能
pip install -r requirements/memory.txt

# 配置环境变量
cp .env.example .env
nano .env
```

`.env` 配置示例：

```bash
# 系统配置
SHAREDBRAIN_ENV=production
SHAREDBRAIN_DEBUG=false
SHAREDBRAIN_LOG_LEVEL=INFO

# 数据库配置
DB_TYPE=sqlite
DB_PATH=/opt/sharedbrain/data/sharedbrain.db

# 存储配置
STORAGE_PATH=/opt/sharedbrain/data
MEMORY_PATH=/opt/sharedbrain/data/memory
AUDIT_PATH=/opt/sharedbrain/data/audit

# 经济系统配置
INITIAL_EU=10000
NECTAR_MULTIPLIER=1.5

# 安全配置
SECRET_KEY=<生成一个随机密钥>
ALLOWED_HOSTS=localhost,127.0.0.1

# 资源限制
MAX_WORKERS=20
MAX_MEMORY_MB=4096
MAX_CPU_PERCENT=80
```

### 3. 初始化系统

```bash
# 运行自举
python3 nucleus/Z-Spore/bootstrap.py

# 验证配置
python3 -m organs.D_Execution verify-config

# 初始化数据库
python3 -m organs.D_Memory init-db

# 创建管理员账户
python3 -m organs.D_Economy create-account \
  --id "@Admin" \
  --initial-eu 100000
```

### 4. 启动服务

```bash
# 前台运行（测试）
python3 bin/run_bos.py

# 后台运行（生产）
nohup python3 bin/run_bos.py > logs/sharedbrain.log 2>&1 &

# 使用 systemd（推荐）
sudo cp deployment/sharedbrain.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable sharedbrain
sudo systemctl start sharedbrain
```

`sharedbrain.service` 示例：

```ini
[Unit]
Description=SharedBrain Digital Life System
After=network.target

[Service]
Type=simple
User=sharedbrain
Group=sharedbrain
WorkingDirectory=/opt/sharedbrain
Environment="PATH=/opt/sharedbrain/venv/bin"
ExecStart=/opt/sharedbrain/venv/bin/python3 bin/run_bos.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

### 5. 验证部署

```bash
# 检查服务状态
sudo systemctl status sharedbrain

# 检查系统状态
python3 -m organs.D_Execution status

# 运行健康检查
python3 -m organs.D_Immunity health-check

# 查看日志
tail -f logs/sharedbrain.log
```

## Docker 部署

### 1. 构建镜像

```bash
# 使用提供的 Dockerfile
docker build -t sharedbrain:2.0.0 .

# 或使用预构建镜像
docker pull sharedbrain/sharedbrain:2.0.0
```

`Dockerfile` 示例：

```dockerfile
FROM python:3.9-slim

WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    git \
    && rm -rf /var/lib/apt/lists/*

# 复制代码
COPY . /app

# 安装 Python 依赖
RUN pip install --no-cache-dir -r requirements.txt

# 创建数据目录
RUN mkdir -p /app/data /app/logs

# 暴露端口（如果有 API）
EXPOSE 8000

# 启动命令
CMD ["python3", "bin/run_bos.py"]
```

### 2. 运行容器

```bash
# 单容器运行
docker run -d \
  --name sharedbrain \
  -v /opt/sharedbrain/data:/app/data \
  -v /opt/sharedbrain/logs:/app/logs \
  -e SHAREDBRAIN_ENV=production \
  --restart unless-stopped \
  sharedbrain:2.0.0

# 使用 docker-compose
docker-compose up -d
```

`docker-compose.yml` 示例：

```yaml
version: '3.8'

services:
  sharedbrain:
    image: sharedbrain:2.0.0
    container_name: sharedbrain
    restart: unless-stopped
    environment:
      - SHAREDBRAIN_ENV=production
      - DB_TYPE=sqlite
      - DB_PATH=/app/data/sharedbrain.db
    volumes:
      - ./data:/app/data
      - ./logs:/app/logs
    ports:
      - "8000:8000"
    healthcheck:
      test: ["CMD", "python3", "-m", "organs.D_Immunity", "health-check"]
      interval: 30s
      timeout: 10s
      retries: 3
```

## 分布式部署

### 1. 架构规划

```
# 节点分配
- 3 个核心节点（Z-Core + Z-Microkernel）
- 6 个功能域节点（每个域一个节点）
- 1 个数据库节点（PostgreSQL）
- 1 个存储节点（NFS/S3）
- 1 个负载均衡节点（Nginx）
```

### 2. 数据库配置

```bash
# 安装 PostgreSQL
sudo apt install -y postgresql postgresql-contrib

# 创建数据库
sudo -u postgres psql
CREATE DATABASE sharedbrain;
CREATE USER sharedbrain WITH PASSWORD '<password>';
GRANT ALL PRIVILEGES ON DATABASE sharedbrain TO sharedbrain;
\q

# 配置远程访问
sudo nano /etc/postgresql/14/main/postgresql.conf
# listen_addresses = '*'

sudo nano /etc/postgresql/14/main/pg_hba.conf
# host sharedbrain sharedbrain 0.0.0.0/0 md5

sudo systemctl restart postgresql
```

### 3. 共享存储配置

```bash
# NFS 服务器
sudo apt install -y nfs-kernel-server
sudo mkdir -p /export/sharedbrain
sudo chown nobody:nogroup /export/sharedbrain

sudo nano /etc/exports
# /export/sharedbrain 192.168.1.0/24(rw,sync,no_subtree_check)

sudo exportfs -a
sudo systemctl restart nfs-kernel-server

# NFS 客户端（在各节点）
sudo apt install -y nfs-common
sudo mkdir -p /mnt/sharedbrain
sudo mount 192.168.1.100:/export/sharedbrain /mnt/sharedbrain

# 添加到 /etc/fstab
echo "192.168.1.100:/export/sharedbrain /mnt/sharedbrain nfs defaults 0 0" | sudo tee -a /etc/fstab
```

### 4. 负载均衡配置

```nginx
# /etc/nginx/conf.d/sharedbrain.conf
upstream sharedbrain_backend {
    least_conn;
    server 192.168.1.101:8000 weight=1 max_fails=3 fail_timeout=30s;
    server 192.168.1.102:8000 weight=1 max_fails=3 fail_timeout=30s;
    server 192.168.1.103:8000 weight=1 max_fails=3 fail_timeout=30s;
}

server {
    listen 80;
    server_name sharedbrain.example.com;

    location / {
        proxy_pass http://sharedbrain_backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        # 超时设置
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }

    # 健康检查
    location /health {
        proxy_pass http://sharedbrain_backend/health;
        access_log off;
    }
}
```

### 5. 节点部署

在每个节点上：

```bash
# 1. 安装代码
git clone <repository-url> /opt/sharedbrain
cd /opt/sharedbrain

# 2. 配置节点角色
cp .env.example .env
nano .env

# 节点特定配置
NODE_ROLE=core  # 或 domain
NODE_ID=node-01
CLUSTER_MODE=true
CLUSTER_NODES=192.168.1.101,192.168.1.102,192.168.1.103

# 数据库配置（使用 PostgreSQL）
DB_TYPE=postgresql
DB_HOST=192.168.1.100
DB_PORT=5432
DB_NAME=sharedbrain
DB_USER=sharedbrain
DB_PASSWORD=<password>

# 存储配置（使用 NFS）
STORAGE_PATH=/mnt/sharedbrain/data
MEMORY_PATH=/mnt/sharedbrain/memory
AUDIT_PATH=/mnt/sharedbrain/audit

# 3. 启动服务
sudo systemctl enable sharedbrain
sudo systemctl start sharedbrain
```

## 安全加固

### 1. 防火墙配置

```bash
# UFW (Ubuntu)
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP
sudo ufw allow 443/tcp   # HTTPS
sudo ufw enable

# 限制数据库访问
sudo ufw allow from 192.168.1.0/24 to any port 5432
```

### 2. SSL/TLS 配置

```bash
# 使用 Let's Encrypt
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d sharedbrain.example.com

# 自动续期
sudo systemctl enable certbot.timer
```

### 3. 访问控制

```bash
# 创建专用用户
sudo useradd -r -s /bin/false sharedbrain
sudo chown -R sharedbrain:sharedbrain /opt/sharedbrain

# 限制文件权限
chmod 750 /opt/sharedbrain
chmod 640 /opt/sharedbrain/.env
```

## 备份策略

### 1. 数据备份

```bash
# 创建备份脚本
cat > /opt/sharedbrain/scripts/backup.sh << 'EOF'
#!/bin/bash
BACKUP_DIR="/backup/sharedbrain"
DATE=$(date +%Y%m%d_%H%M%S)

# 备份数据库
pg_dump -h localhost -U sharedbrain sharedbrain | gzip > "$BACKUP_DIR/db_$DATE.sql.gz"

# 备份文件
tar -czf "$BACKUP_DIR/data_$DATE.tar.gz" /opt/sharedbrain/data

# 保留最近 7 天的备份
find "$BACKUP_DIR" -name "*.gz" -mtime +7 -delete

echo "Backup completed: $DATE"
EOF

chmod +x /opt/sharedbrain/scripts/backup.sh

# 配置定时任务
crontab -e
# 每天凌晨 2 点备份
0 2 * * * /opt/sharedbrain/scripts/backup.sh
```

### 2. 灾难恢复

```bash
# 恢复数据库
gunzip < /backup/sharedbrain/db_20260302_020000.sql.gz | \
  psql -h localhost -U sharedbrain sharedbrain

# 恢复文件
tar -xzf /backup/sharedbrain/data_20260302_020000.tar.gz -C /
```

## 监控配置

详见 [监控与告警](./52-监控与告警.md)

## 故障排查

详见 [故障排查](./53-故障排查.md)

## 升级指南

### 1. 准备升级

```bash
# 备份当前版本
/opt/sharedbrain/scripts/backup.sh

# 下载新版本
cd /opt/sharedbrain
git fetch --tags
git checkout v2.1.0
```

### 2. 执行升级

```bash
# 停止服务
sudo systemctl stop sharedbrain

# 更新依赖
source venv/bin/activate
pip install -r requirements.txt

# 运行迁移脚本
python3 scripts/migrate.py --from 2.0.0 --to 2.1.0

# 启动服务
sudo systemctl start sharedbrain
```

### 3. 验证升级

```bash
# 检查版本
python3 -c "from organs import __version__; print(__version__)"

# 运行健康检查
python3 -m organs.D_Immunity health-check
```

## 性能优化

### 1. 系统调优

```bash
# 增加文件描述符限制
sudo nano /etc/security/limits.conf
sharedbrain soft nofile 65536
sharedbrain hard nofile 65536

# 优化网络参数
sudo nano /etc/sysctl.conf
net.core.somaxconn = 1024
net.ipv4.tcp_max_syn_backlog = 2048
```

### 2. 数据库优化

```sql
-- PostgreSQL 配置优化
ALTER SYSTEM SET shared_buffers = '2GB';
ALTER SYSTEM SET effective_cache_size = '6GB';
ALTER SYSTEM SET maintenance_work_mem = '512MB';
ALTER SYSTEM SET checkpoint_completion_target = 0.9;
ALTER SYSTEM SET wal_buffers = '16MB';
ALTER SYSTEM SET default_statistics_target = 100;
ALTER SYSTEM SET random_page_cost = 1.1;
ALTER SYSTEM SET effective_io_concurrency = 200;
ALTER SYSTEM SET work_mem = '10MB';
ALTER SYSTEM SET min_wal_size = '1GB';
ALTER SYSTEM SET max_wal_size = '4GB';

SELECT pg_reload_conf();
```

## 获取帮助

- **文档**: [文档导航](./00-文档导航.md)
- **运维手册**: [运维手册](./51-运维手册.md)
- **故障排查**: [故障排查](./53-故障排查.md)
- **支持**: 联系 @Prime

---

**下一步**:
- 配置 [监控与告警](./52-监控与告警.md)
- 学习 [运维手册](./51-运维手册.md)
- 了解 [故障排查](./53-故障排查.md)
