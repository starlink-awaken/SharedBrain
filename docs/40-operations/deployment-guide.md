---
Type: Document
Status: ACTIVE
Layer: L4
Summary: SharedBrain B-OS 完整部署指南 — 涵盖 Docker Compose、systemd、macOS launchd 三种部署方式及备份恢复操作
Updated: '2025-03-07'
Authority: docs/AGENTS.md
Version: 1.0.0
---

# SharedBrain B-OS 部署指南

> **适用版本**：B-OS v1.x+  
> **受众**：运维工程师、系统管理员  
> **前置条件**：已完成 [40-prerequisites.md](./40-prerequisites.md) 中的环境准备

---

## 概述

SharedBrain B-OS 支持三种部署模式：

| 模式 | 适用场景 | 推荐程度 |
|------|---------|---------|
| [Docker Compose](#1-docker-compose-部署) | 快速启动、开发测试、容器化环境 | ⭐⭐⭐⭐⭐ |
| [systemd](#2-systemd-部署linux) | Linux 生产环境、服务器部署 | ⭐⭐⭐⭐ |
| [launchd](#3-macos-launchd-部署) | macOS 本地开发、Apple Silicon | ⭐⭐⭐ |

---

## 快速开始

```bash
# 1. 克隆仓库
git clone <repo-url> SharedBrain && cd SharedBrain

# 2. 配置环境变量
cp config/templates/.env.template .env
# 编辑 .env，至少填写 SHAREDBRAIN_SOVEREIGN_KEY

# 3. 选择部署方式（任选其一）
docker compose up -d          # Docker 方式
# 或
./bin/ops/run_bos.py start    # 直接启动

# 4. 验证
curl http://localhost:7420/health
```

---

## 1. Docker Compose 部署

### 1.1 前置要求

- Docker ≥ 24.0
- Docker Compose v2 (`docker compose` 命令可用)
- 推荐 4GB+ 内存

### 1.2 目录结构

```
SharedBrain/
├── bin/ops/deployments/
│   └── docker-compose.yml    # Docker 编排文件
├── .env                      # 环境变量（不提交 git）
├── data/                     # SQLite 数据库持久化目录
└── logs/                     # 日志输出目录
```

### 1.3 配置环境变量

```bash
cp config/templates/.env.template .env
```

**最小必填配置**：

```bash
# .env 最小配置
SHAREDBRAIN_SOVEREIGN_KEY=your-32-char-random-key-here-!!!
BOS_LLM_BACKEND=ollama
BOS_OLLAMA_URL=http://host.docker.internal:11434  # Docker 内访问宿主机 Ollama
```

**使用 Anthropic 云端 LLM**：

```bash
BOS_LLM_BACKEND=anthropic
BOS_ANTHROPIC_KEY=sk-ant-xxxxxxxxxxxx
BOS_LLM_MODEL=claude-3-5-sonnet-20241022
```

### 1.4 启动服务

```bash
# 首次启动（前台，查看日志）
docker compose -f bin/ops/deployments/docker-compose.yml up

# 后台运行
docker compose -f bin/ops/deployments/docker-compose.yml up -d

# 查看状态
docker compose -f bin/ops/deployments/docker-compose.yml ps

# 查看日志
docker compose -f bin/ops/deployments/docker-compose.yml logs -f bos-daemon

# 停止服务
docker compose -f bin/ops/deployments/docker-compose.yml down
```

### 1.5 数据持久化

Docker Compose 默认将 `data/` 和 `logs/` 挂载为宿主机卷：

```yaml
# docker-compose.yml 中的卷挂载（参考）
volumes:
  - ./data:/app/data
  - ./logs:/app/logs
  - ./.env:/app/.env:ro
```

> ⚠️ **重要**：升级前务必执行备份，参见[备份操作](#备份与恢复)

---

## 2. systemd 部署（Linux）

### 2.1 前置要求

- Linux (Ubuntu 20.04+ / Debian 11+ / RHEL 8+)
- Python 3.11+
- systemd ≥ 240

### 2.2 安装步骤

```bash
# 1. 创建专用用户（安全最佳实践）
sudo useradd -r -s /bin/false -d /opt/sharedbrain bos

# 2. 部署代码
sudo mkdir -p /opt/sharedbrain
sudo git clone <repo-url> /opt/sharedbrain
sudo chown -R bos:bos /opt/sharedbrain

# 3. 安装依赖
cd /opt/sharedbrain
sudo -u bos pip install -r requirements/core.txt

# 4. 配置环境变量
sudo cp config/templates/.env.template /opt/sharedbrain/.env
sudo chown bos:bos /opt/sharedbrain/.env
sudo chmod 600 /opt/sharedbrain/.env  # 仅所有者可读
# 编辑 .env 填写实际值
sudo nano /opt/sharedbrain/.env
```

### 2.3 创建 systemd 服务单元

```bash
sudo tee /etc/systemd/system/sharedbrain-bos.service > /dev/null << 'EOF'
[Unit]
Description=SharedBrain B-OS Daemon
Documentation=https://github.com/your-org/sharedbrain
After=network.target
Wants=network-online.target

[Service]
Type=simple
User=bos
Group=bos
WorkingDirectory=/opt/sharedbrain
EnvironmentFile=/opt/sharedbrain/.env
ExecStart=/usr/bin/python3 /opt/sharedbrain/bin/ops/run_bos.py start
ExecStop=/opt/sharedbrain/bos_cli stop
ExecReload=/bin/kill -HUP $MAINPID
Restart=on-failure
RestartSec=10s
StandardOutput=journal
StandardError=journal
SyslogIdentifier=sharedbrain-bos

# 安全加固
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ReadWritePaths=/opt/sharedbrain/data /opt/sharedbrain/logs

[Install]
WantedBy=multi-user.target
EOF
```

### 2.4 启动与管理

```bash
# 重载 systemd 配置
sudo systemctl daemon-reload

# 启用开机自启
sudo systemctl enable sharedbrain-bos

# 启动服务
sudo systemctl start sharedbrain-bos

# 查看状态
sudo systemctl status sharedbrain-bos

# 查看日志（实时）
sudo journalctl -u sharedbrain-bos -f

# 查看最近 100 行日志
sudo journalctl -u sharedbrain-bos -n 100

# 重启服务
sudo systemctl restart sharedbrain-bos

# 停止服务
sudo systemctl stop sharedbrain-bos
```

### 2.5 环境变量更新

```bash
# 修改 .env 后，重启服务使变量生效
sudo systemctl restart sharedbrain-bos
```

---

## 3. macOS launchd 部署

### 3.1 前置要求

- macOS 12 Monterey+（推荐 macOS 14 Sonoma+）
- Python 3.11+（推荐通过 Homebrew 安装）
- 项目路径：`/Users/<username>/SharedBrain`（或自定义）

### 3.2 创建 launchd plist

```bash
# 替换 YOUR_USERNAME 为实际用户名
USERNAME=$(whoami)
PROJECT_PATH="/Users/${USERNAME}/SharedBrain"   # 修改为实际路径

mkdir -p ~/Library/LaunchAgents

cat > ~/Library/LaunchAgents/com.sharedbrain.bos.plist << EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN"
  "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.sharedbrain.bos</string>

    <key>ProgramArguments</key>
    <array>
        <string>/usr/bin/python3</string>
        <string>${PROJECT_PATH}/bin/ops/run_bos.py</string>
        <string>start</string>
    </array>

    <key>WorkingDirectory</key>
    <string>${PROJECT_PATH}</string>

    <key>EnvironmentVariables</key>
    <dict>
        <key>BOS_ROOT</key>
        <string>${PROJECT_PATH}</string>
        <key>BOS_LOG_LEVEL</key>
        <string>INFO</string>
    </dict>

    <!-- 日志输出 -->
    <key>StandardOutPath</key>
    <string>${PROJECT_PATH}/logs/bos-daemon.log</string>
    <key>StandardErrorPath</key>
    <string>${PROJECT_PATH}/logs/bos-daemon-error.log</string>

    <!-- 崩溃后自动重启 -->
    <key>KeepAlive</key>
    <dict>
        <key>Crashed</key>
        <true/>
    </dict>

    <!-- 登录后延迟 5s 启动 -->
    <key>RunAtLoad</key>
    <true/>
    <key>StartInterval</key>
    <integer>5</integer>

    <key>ThrottleInterval</key>
    <integer>30</integer>
</dict>
</plist>
EOF
```

### 3.3 加载与管理

```bash
# 加载服务
launchctl load ~/Library/LaunchAgents/com.sharedbrain.bos.plist

# 或（macOS 12+）
launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.sharedbrain.bos.plist

# 查看状态
launchctl list | grep sharedbrain

# 启动
launchctl start com.sharedbrain.bos

# 停止
launchctl stop com.sharedbrain.bos

# 卸载服务（不删除 plist）
launchctl unload ~/Library/LaunchAgents/com.sharedbrain.bos.plist

# 查看日志
tail -f ~/SharedBrain/logs/bos-daemon.log
```

> **注意**：launchd `EnvironmentVariables` 不支持从 `.env` 文件加载。  
> 推荐方式：在 plist 中显式列出关键变量，或在 `ProgramArguments` 中使用包装脚本先 `source .env`。

---

## 环境变量配置说明

### 必填变量

| 变量 | 说明 | 示例 |
|------|------|------|
| `SHAREDBRAIN_SOVEREIGN_KEY` | 主权密钥，系统安全核心 | `openssl rand -hex 32` 生成 |

### 重要可选变量

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `BOS_ROOT` | 自动检测 | 项目根路径 |
| `BOS_DATA_DIR` | `./data` | SQLite 数据库目录 |
| `BOS_LOG_DIR` | `./logs` | 日志输出目录 |
| `BOS_API_PORT` | `7420` | Daemon API 端口 |
| `BOS_MCP_PORT` | `7433` | MCP Server 端口 |
| `BOS_LLM_BACKEND` | `ollama` | LLM 后端 |
| `BOS_LOG_LEVEL` | `INFO` | 日志级别 |

完整变量列表见 [`config/templates/.env.template`](../../config/templates/.env.template)。

### 生成安全密钥

```bash
# 生成 SHAREDBRAIN_SOVEREIGN_KEY（64 位十六进制）
openssl rand -hex 32

# 生成 BOS_FERNET_KEY（Fernet 格式）
python3 -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

---

## 备份与恢复

### 执行备份

```bash
# 标准备份（备份 data/ 目录下所有 .db 文件）
./bin/ops/backup.sh

# 自定义路径
BOS_DATA_DIR=/custom/data BACKUP_DIR=/nas/backups ./bin/ops/backup.sh

# 定时备份（crontab，每天凌晨 2 点）
0 2 * * * cd /opt/sharedbrain && ./bin/ops/backup.sh >> logs/backup.log 2>&1
```

备份文件存储于 `backups/` 目录，命名格式：`{db_name}_{YYYYMMDD}_{HHMMSS}.db`

默认保留最近 **7 份**备份（可通过 `BACKUP_RETENTION=N` 调整）。

### 执行恢复

```bash
# 列出可用备份
ls -lt backups/*.db | head -20

# 恢复指定备份（交互式确认）
./bin/ops/restore.sh backups/registry_20240315_143022.db

# 非交互式恢复（CI/CD 场景）
echo "y" | ./bin/ops/restore.sh backups/registry_20240315_143022.db
```

恢复流程：
1. 验证 SHA256 校验和
2. 检查备份文件 SQLite 完整性
3. 优雅停止 BOS Daemon
4. 替换数据库文件（原文件保存为 `.pre-restore.*`）
5. 验证恢复后数据库完整性
6. 输出恢复状态报告

恢复完成后，**手动重启 BOS Daemon**：

```bash
./bin/ops/run_bos.py start
# 或
sudo systemctl start sharedbrain-bos   # systemd
launchctl start com.sharedbrain.bos    # launchd
```

---

## 首次启动步骤

### 完整初始化流程

```bash
# 1. 进入项目目录
cd /path/to/SharedBrain

# 2. 安装 Python 依赖
pip install -r requirements/core.txt

# 3. 创建必要目录
mkdir -p data logs backups

# 4. 配置环境变量
cp config/templates/.env.template .env
# 编辑 .env，必须设置 SHAREDBRAIN_SOVEREIGN_KEY

# 5. 验证环境配置
python3 -c "import dotenv; dotenv.load_dotenv(); import os; print('KEY:', 'OK' if os.getenv('SHAREDBRAIN_SOVEREIGN_KEY') else 'MISSING')"

# 6. 启动系统
./bin/ops/run_bos.py start

# 7. 等待 5-10 秒后检查健康状态
sleep 5
curl -s http://localhost:7420/health | python3 -m json.tool

# 8. 查看系统日志
tail -f logs/bos-daemon.log
```

---

## 常见问题排查（FAQ）

### Q1：启动后 `/health` 返回 503 或连接拒绝

**症状**：`curl: (7) Failed to connect to localhost port 7420: Connection refused`

**排查步骤**：

```bash
# 检查进程是否在运行
pgrep -f "run_bos|bos_daemon" | xargs ps -p

# 检查端口占用
lsof -i :7420

# 查看启动日志
tail -50 logs/bos-daemon.log
tail -50 logs/bos-daemon-error.log

# 检查 BOS_API_PORT 是否被其他程序占用
lsof -i :7420 | grep LISTEN
```

**常见原因**：
- `SHAREDBRAIN_SOVEREIGN_KEY` 未设置或长度不足 32 字符
- 端口 7420 被占用（修改 `BOS_API_PORT`）
- LLM 后端连接失败（检查 `BOS_OLLAMA_URL`）

---

### Q2：SQLite 数据库错误 `database is locked`

**症状**：日志出现 `OperationalError: database is locked`

**原因**：多个进程同时写入同一 SQLite 文件。

**解决方案**：

```bash
# 检查是否有残留进程持有数据库锁
lsof data/*.db data/**/*.db 2>/dev/null

# 如有僵尸进程，查看 PID 并终止
kill -9 <PID>

# 重启 BOS
./bin/ops/run_bos.py restart

# 若数据库损坏，执行完整性检查
sqlite3 data/registry.db "PRAGMA integrity_check;"
```

---

### Q3：备份脚本报错 `sqlite3: not found`

**症状**：`./bin/ops/backup.sh` 执行失败，提示 `sqlite3: not found`

**解决方案**：

```bash
# macOS（Homebrew）
brew install sqlite

# Ubuntu / Debian
sudo apt-get install -y sqlite3

# RHEL / CentOS
sudo yum install -y sqlite

# 验证安装
sqlite3 --version
```

---

### Q4：Docker 容器内无法连接宿主机 Ollama

**症状**：`Connection refused` 访问 `http://localhost:11434`

**原因**：Docker 容器内的 `localhost` 是容器自身，不是宿主机。

**解决方案**：

```bash
# 修改 .env，使用特殊 DNS 名称
BOS_OLLAMA_URL=http://host.docker.internal:11434  # macOS / Windows Docker Desktop

# Linux 系统使用宿主机 IP
BOS_OLLAMA_URL=http://172.17.0.1:11434   # Docker 默认网桥 IP

# 或获取实际网桥 IP
docker network inspect bridge | grep Gateway
```

---

### Q5：launchd 服务启动后立即退出

**症状**：`launchctl list | grep sharedbrain` 显示最后退出码非 0

**排查步骤**：

```bash
# 查看系统日志
log show --predicate 'subsystem == "com.apple.launchd"' --last 10m | grep sharedbrain

# 检查 plist 语法
plutil -lint ~/Library/LaunchAgents/com.sharedbrain.bos.plist

# 手动测试启动命令（前台运行）
cd ~/SharedBrain && source .env && python3 bin/ops/run_bos.py start

# 检查日志文件
cat ~/SharedBrain/logs/bos-daemon-error.log
```

**常见原因**：
- plist 中 `WorkingDirectory` 路径不存在
- Python 路径不正确（`which python3` 获取正确路径）
- `.env` 变量未在 `EnvironmentVariables` 中配置

---

## 升级指南

```bash
# 1. 备份当前数据
./bin/ops/backup.sh

# 2. 停止服务
./bos_cli stop
# 或
sudo systemctl stop sharedbrain-bos

# 3. 拉取新版本
git pull origin main

# 4. 更新依赖
pip install -r requirements/core.txt

# 5. 对比 .env.template 检查新增变量
diff config/templates/.env.template .env

# 6. 重启服务
./bin/ops/run_bos.py start

# 7. 验证
curl http://localhost:7420/health
```

---

## 相关文档

- [40-prerequisites.md](./40-prerequisites.md) — 环境准备
- [41-bootstrap-usage.md](./41-bootstrap-usage.md) — Bootstrap 使用
- [46-health-check-guide.md](./46-health-check-guide.md) — 健康检查
- [60-troubleshooting-guide.md](./60-troubleshooting-guide.md) — 故障排查
- [config/templates/.env.template](../../config/templates/.env.template) — 完整环境变量模板
