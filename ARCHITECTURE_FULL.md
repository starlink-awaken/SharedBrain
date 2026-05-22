# 跨设备分布式工作站全量架构规划

> 2026-05-20 | 基于现有硬件资产的终极落地蓝图

---

## 一、硬件资产清单

### 1.1 计算节点

| 设备 | 角色 | CPU/内存 | 内置存储 | 网络 | 运行模式 |
|------|------|----------|----------|------|----------|
| **Mac mini M4** | **核心服务器** + AI 网关 + 本地推理 | M4 / 24GB+ | 256/512GB SSD | Tailscale (100.x.x.1) | **24h 在线** |
| **MBP M5 Max** | **主力开发机** + 移动工作站 | M5 Max / 128GB | 1TB+ SSD | Tailscale (100.x.x.2) | 随用随开 |
| **Y7000P** | 家庭云底座 + 备份目标 + **游戏机** | i7 / 48GB | 4TB PCIe SSD | Tailscale (100.x.x.3) | 24h 养护模式 |
| **MBP 2015** | 备用 / Linux 实验机 | Intel i5 | 256GB SSD | Tailscale（可选） | 闲置 |
| **单位 Win 台式机** | **内网穿透网关** | 8GB 内存 | 普通 HDD | Tailscale 子网路由 | 工作时间在线 |

### 1.2 存储设备

| 设备 | 容量 | 类型 | 接口 | IOPS 等级 | 架构定位 |
|------|------|------|------|-----------|----------|
| Mac mini **外接 4TB SSD** | 4TB | **外接 SSD** | USB-C/雷电 | ⭐⭐⭐ T0 | One-API + Ollama + 全量代码 |
| Y7000P 内置盘 | 4TB | NVMe PCIe | 内置 | ⭐⭐⭐ T0 | 游戏 + 免费源码仓库镜像 |
| 三星 SSD | 1TB | 便携 SSD | USB-C | ⭐⭐⭐ T0 | MBP 随身开发盘 |
| 希捷 SSD | 2TB | 便携 SSD | USB-C | ⭐⭐⭐ T0 | 闲置/备用 |
| 东芝 4TB SAS（已转接） | 4TB | 企业级 HDD | SAS→USB | ⭐ T2 | 温数据盘（闲鱼待出） |
| WD_BLACK P10 | 2TB | 2.5" HDD SMR | USB 3.0 | ⭐ T3 | Mac Time Machine 冷备份目标 |

---

## 二、存储分层架构

### 2.1 数据分级策略

```
T0 (NVMe/外接SSD)         随机读写 ≤10μs      主力工作区
  ├── Mac mini 外接 4TB   → One-API 数据库
  │                       → Ollama 模型权重（全量）
  │                       → 全量源码仓库
  │                       → Docker 虚盘
  │                       → KOS 知识库
  │
  ├── MBP 内置 SSD        → 系统 + 当前活跃项目（git 推回 Mac mini）
  │
  └── 三星 SSD (随行)      → MBP 插上即用：离线模型 + 构建缓存

T1 (企业级 HDD)            顺序读写 ~200MB/s    温数据区
  └── 东芝 4TB SAS         → 大文件归档 + Docker 镜像缓存（待出二手）

T2/T3 (SMR HDD)           随机写入退化严重     冷备份区
  └── WD_BLACK P10 → Y7000P 挂着 → Mac Time Machine 目标
```

---

## 三、网络架构

### 3.1 Tailscale Mesh VPN

```
                 ┌─────────────────────────┐
                 │   Tailscale 控制面       │
                 │  (login.tailscale.com)   │
                 └──────────┬──────────────┘
                            │
       ┌────────────────────┼───────────────────┐
       │                    │                   │
  ┌────▼────┐         ┌────▼─────┐        ┌────▼─────┐
  │Mac mini │◄───────►│  MBP M5  │◄──────►│  Y7000P  │
  │ One-API │  P2P    │ 主力开发  │  P2P   │ 游戏+备份 │
  │ Ollama  │  UDP    │  IDE     │  UDP   │ SMB 共享  │
  │100.x.x.1│         │100.x.x.2 │        │100.x.x.3  │
  └────┬────┘         └──────────┘        └───────────┘
       │
       │  Subnet Route
       │  192.168.1.0/24
       │
  ┌────▼────┐
  │单位台式机│
  │100.x.x.4│
  └────┬────┘
       │
  ┌────▼─────────────────────┐
  │ 单位内网 192.168.1.x      │
  │ ─ 内网服务器               │
  │ ─ 信创 UOS 主机            │
  └──────────────────────────┘
```

### 3.2 连接规则

| 源 | 目标 | 协议 | 用途 |
|----|------|------|------|
| MBP → Mac mini | 100.x.x.1:22 | SSH | Remote SSH 开发 |
| MBP → Mac mini | 100.x.x.1:3000 | HTTP | **One-API 网关** |
| MBP → Mac mini | 100.x.x.1:11434 | HTTP | **Ollama API** |
| MBP → Mac mini | 100.x.x.1:8889 | HTTP | **SearXNG 搜索**（可选） |
| MBP → Y7000P | 100.x.x.3:445 | SMB | Time Machine 备份 |
| Mac mini → Y7000P | 100.x.x.3:445 | SMB | Time Machine 备份 |
| Mac mini → 单位内网 | 192.168.1.x | TCP | 通过台式机子网路由 |
| MBP → 单位内网 | 192.168.1.x | TCP | 通过台式机子网路由 |

### 3.3 访问入口汇总

```
MBP 上所有服务只认两个地址：
  Mac mini:100.x.x.1  → AI（One-API + Ollama + SearXNG）
  Y7000P:100.x.x.3    → 备份（SMB）
```

---

## 四、AI 服务层（全部跑在 Mac mini 上）

### 4.1 API 网关（One-API on Mac mini :3000）

```
                  Mac mini
  ┌────────────────────────────────────────────┐
  │ 代理（Clash/Surge）常开  ──→ 出墙            │
  │                                              │
  │  One-API (:3000)                             │
  │  ┌──────────┬──────────┬──────────┬────────┐ │
  │  │DeepSeek  │   GLM    │   Kimi   │ MiniMax│ │
  │  │¥600 额度  │ API Key  │ API Key  │ API Key│ │
  │  │DPS-4-Flash│ 4.7      │          │ M2.5   │ │
  │  │DPS-4-Pro │          │          │        │ │
  │  └──────────┴──────────┴──────────┴────────┘ │
  │  全部走 Mac mini 代理 → 无墙阻                │
  │                                              │
  │  Ollama (:11434)                              │
  │  └── 本地推理 → Qwen/DeepSeek-Coder/bge-m3    │
  │                                              │
  │  SearXNG (:8889)（可选）                      │
  │  └── 免费聚合搜索引擎                          │
  └──────────────────────────────────────────────┘

  MBP → 直接调 100.x.x.1:3000（不用过 Y7000P）
  MBP → 直接调 100.x.x.1:11434（不用过 Y7000P）
```

**模型路由策略：**
| 场景 | 目标模型 | 网关 |
|------|----------|------|
| 代码补全 | DeepSeek V4 Flash | One-API → 代理 → 厂商 |
| 复杂逻辑推理 | DeepSeek V4 Pro | One-API → 代理 → 厂商 |
| 架构设计 | GLM-4.7 | One-API → 代理 → 厂商 |
| 超长上下文分析 | Kimi K2 | One-API → 代理 → 厂商 |
| 高并发批量任务 | MiniMax M2.5 | One-API → 代理 → 厂商 |
| 离线/涉密/隐私 | Qwen2.5 (Ollama) | **本地，不走代理** |
| 嵌入向量 | bge-m3 (Ollama) | **本地，不走代理** |
| → 任一失败 | Fallback | 自动轮询下一个渠道 |

### 4.2 部署架构（Mac mini Docker）

```yaml
services:
  mysql:        # One-API 数据库
  redis:        # One-API 缓存
  one-api:      # AI 网关，走 Mac mini 代理
  searxng:      # 免费搜索引擎（可选）
```

**数据目录全部映射到外接 4TB SSD：**
```
/Volumes/Data/DockerData/
├── MySQL/
├── Redis/
├── OneAPI/
└── SearXNG/
```

---

## 五、终端配置同步（Chezmoi）

### 5.1 仓库结构

```
~/.local/share/chezmoi/
├── dot_zshrc.tmpl           ← Zsh 配置（含主机名条件分支）
├── dot_gitconfig.tmpl        ← Git 配置
├── dot_tmux.conf             ← Tmux 配置
├── dot_ssh/
│   └── config.tmpl           ← SSH 配置（含 1Password 密钥注入）
├── dot_config/
│   ├── nvim/                 ← Neovim 全量配置
│   ├── aerospace/            ← 窗口管理器配置
│   ├── karabiner/            ← 键盘映射
│   └── hermes/
│       └── config.yaml.tmpl  ← Hermes Agent 配置
├── private_dot_1password     ← 加密的敏感文件（age 加密）
├── run_once_before_brew.sh.tmpl        ← Homebrew 初始化（首次）
├── run_onchange_brewfile.sh.tmpl       ← Brewfile 变更时自动 brew bundle
├── run_onchange_macos_defaults.sh.tmpl ← macOS 系统偏好设置
└── run_after_apply.sh.tmpl             ← 每次 apply 后清理缓存
```

### 5.2 配置模板主机名分支

```zsh
# .zshrc.tmpl
{{ if eq .chezmoi.hostname "Mac-mini-2" }}
  # Mac mini：本机起服务
  export OLLAMA_HOST=127.0.0.1:11434
  export ONE_API=http://127.0.0.1:3000/v1
{{ else if eq .chezmoi.hostname "MBP-M5" }}
  # MBP：远程调 Mac mini
  export OLLAMA_HOST=100.x.x.1:11434
  export ONE_API=http://100.x.x.1:3000/v1
{{ else if eq .chezmoi.hostname "MBP-2015" }}
  # 老 MBP：同 MBP，但可能换低版本软件
  export OLLAMA_HOST=100.x.x.1:11434
  export ONE_API=http://100.x.x.1:3000/v1
{{ end }}
```

### 5.3 敏感信息管理

```bash
# SSH 密钥通过 1Password CLI 动态注入（不存入 Git）
# .ssh/config.tmpl
Host mac-mini
  HostName 100.x.x.1
  User xiamingxing
  IdentityFile {{ (onepassword "SSH Key Mac mini") }}
```

---

## 六、异地容灾备份

### 6.1 备份流向

```
数据源                   目标
──────────────────────────────────────────────────
Mac mini（外接 4TB SSD）  ──→ Y7000P SMB → WD_BLACK P10
MBP（内置 SSD）           ──→ Y7000P SMB → WD_BLACK P10
GitHub                    ──→ 云端（源码异地容灾）
Google One Pro            ──→ 云端（照片/知识库/配置快照）

Y7000P SMB 路径：smb://100.x.x.3/Mac_TimeMachine
```

### 6.2 Google One Pro 云上核心数据

```
Google Drive（云上）
├── Obsidian_Vault/            ← 知识库（每日自动同步）
├── AI_OS_Kernel_Configs/     ← 核心配置文件快照
├── Photos/                   ← 全像素照片备份
│   ├── Weizhen/
│   ├── Dengfeng/
│   ├── Lianhe/
│   └── Zhangyao/
└── Personal_Archives/        ← 重要个人文档
```

### 6.3 三二一备份策略

| 层级 | 数据 | 3份 | 2种介质 | 1份异地 |
|------|------|-----|---------|---------|
| T0 | 源码仓库 | Mac mini + GitHub + MBP | SSD + 云端 | GitHub |
| T0 | 模型权重 | Mac mini + Y7000P 内置 | SSD + SSD | — |
| T1 | 照片/知识库 | Google One + Mac mini + Y7000P | SSD + 云端 | Google One |
| T2 | 全量 Time Machine | Mac mini + WD_BLACK + Y7000P | SSD + HDD | — |

---

## 七、Y7000P 玩法简化

| 服务 | 归属 | 说明 |
|------|------|------|
| **One-API** | Mac mini | AI 网关，走 Mac mini 代理 |
| **Ollama** | Mac mini | 本地推理 |
| **SearXNG** | Mac mini（可选） | 免费搜索 |
| **SMB 备份** | Y7000P | 挂 WD_BLACK，开共享 |
| **游戏** | Y7000P | 想怎么玩怎么玩，不影响任何服务 |

**Y7000P 的使用就变成了：**
```
Y7000P = 游戏机 + 文件服务器（挂 WD_BLACK 开 SMB 共享而已）

Docker？ → Y7000P 不需要装。（Mac mini 上跑）
WSL2？   → 不需要开。
养护模式 → 开。
Tailscale → 装。
SMB 共享 → 开。
```

---

## 八、实施路线图（详细步骤）

---

### Phase 1：Mac mini 硬件就位（半天）

#### Step 1.1 — 确认外接 4TB SSD

```bash
diskutil list
# 找到外接盘（标记 external, physical）

# 重命名卷标
diskutil rename /Volumes/当前名称 Data

# ✅ 最终可见
ls /Volumes/
# Data  ← 外接 4TB SSD
```

#### Step 1.2 — 安装 Tailscale

```bash
brew install --cask tailscale
open -a Tailscale
# 用 Google/GitHub 账号登录

# ✅ 验证
tailscale status
# 显示 100.x.x.1
```

#### Step 1.3 — 确认代理环境

```bash
# 确认你的代理（Clash/Surge/SwitchyOmega 等）已开启并正常运行
curl -x http://127.0.0.1:7890 https://www.google.com
# 能访问 → 代理 OK ✅
# 不清楚代理端口 → 先确定代理工具的 HTTP 监听端口
```

---

### Phase 2：Docker + One-API 部署（半天）

#### Step 2.1 — 安装 Docker

```bash
# Mac mini 上装 OrbStack（比 Docker Desktop 轻量，推荐）
brew install orbstack

# 或 Docker Desktop
brew install --cask docker

# ✅ 验证
docker --version
docker run hello-world
```

#### Step 2.2 — 创建目录结构

```bash
# 在外接 4TB SSD 上创建 Docker 数据目录
mkdir -p /Volumes/Data/DockerData/MySQL/data
mkdir -p /Volumes/Data/DockerData/MySQL/log
mkdir -p /Volumes/Data/DockerData/Redis/data
mkdir -p /Volumes/Data/DockerData/OneAPI/logs
mkdir -p /Volumes/Data/DockerData/SearXNG/settings
```

#### Step 2.3 — 创建 docker-compose.yml

```yaml
# /Volumes/Data/DockerData/docker-compose.yml
version: "3.8"

services:
  mysql:
    image: mysql:8.0
    container_name: oneapi-mysql
    restart: always
    ports:
      - "3307:3306"
    environment:
      MYSQL_ROOT_PASSWORD: ${MYSQL_ROOT_PASSWORD:-root123456}
      MYSQL_DATABASE: oneapi
      MYSQL_USER: oneapi
      MYSQL_PASSWORD: ${MYSQL_PASSWORD:-oneapi123456}
    volumes:
      - /Volumes/Data/DockerData/MySQL/data:/var/lib/mysql
      - /Volumes/Data/DockerData/MySQL/log:/var/log/mysql
    healthcheck:
      test: ["CMD", "mysqladmin", "ping", "-h", "localhost"]

  redis:
    image: redis:7-alpine
    container_name: oneapi-redis
    restart: always
    ports:
      - "6379:6379"
    volumes:
      - /Volumes/Data/DockerData/Redis/data:/data

  one-api:
    image: justsong/one-api:latest
    container_name: one-api
    restart: always
    depends_on:
      mysql:
        condition: service_healthy
      redis:
        condition: service_started
    ports:
      - "3000:3000"
    environment:
      - SQL_DSN=oneapi:${MYSQL_PASSWORD:-oneapi123456}@tcp(mysql:3306)/oneapi?charset=utf8mb4&parseTime=True&loc=Local
      - REDIS_CONN_STRING=redis://redis:6379/0
      - SESSION_SECRET=${SESSION_SECRET:-change-me}
      - TZ=Asia/Shanghai
    volumes:
      - /Volumes/Data/DockerData/OneAPI/logs:/data/logs

  searxng:
    image: searxng/searxng:latest
    container_name: searxng
    restart: always
    ports:
      - "8889:8080"
    volumes:
      - /Volumes/Data/DockerData/SearXNG/settings:/etc/searxng:rw
    environment:
      - SEARXNG_BASE_URL=http://localhost:8889/
      - TZ=Asia/Shanghai

  portainer:
    image: portainer/portainer-ce:latest
    container_name: portainer
    restart: always
    ports:
      - "9000:9000"
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock
```

#### Step 2.4 — 启动

```bash
cd /Volumes/Data/DockerData
docker-compose up -d

# ✅ 验证
docker-compose ps
# 所有服务应为 Up

# 访问 One-API 面板
open http://localhost:3000
```

#### Step 2.5 — 配置 One-API

```
1. 浏览器打开 http://localhost:3000
2. 默认账号 root / 密码 123456 → 立即改密码
3. 添加 5 个渠道：

   渠道 1: DeepSeek V4 Flash（日常代码补全）
   ├── 类型: DeepSeek
   ├── API Key: sk-xxx
   └── 模型: deepseek-v4-flash

   渠道 2: DeepSeek V4 Pro（复杂推理）
   ├── 类型: DeepSeek
   ├── API Key: sk-xxx
   └── 模型: deepseek-v4-pro

   渠道 3: GLM-4.7（架构设计）
   ├── 类型: ChatGLM
   ├── API Key: xxx
   └── 模型: glm-4.7

   渠道 4: Kimi K2（长上下文）
   ├── 类型: Moonshot
   ├── API Key: sk-xxx
   └── 模型: kimi-k2

   渠道 5: MiniMax M2.5（高并发批量）
   ├── 类型: MiniMax
   ├── API Key: xxx
   └── 模型: minimax-m2.5

4. 生成令牌 → 复制 sk-xxx
```

#### Step 2.6 — 配置 SearXNG（可选）

```bash
docker exec -it searxng sh
vi /etc/searxng/settings.yml
# 修改 search: formats: [html, json]
exit
docker restart searxng
```

#### Step 2.7 — ✅ 全链路验证

```bash
# One-API 可用
curl http://localhost:3000/api/status

# 调 DeepSeek（走代理）
curl http://localhost:3000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer sk-xxx" \
  -d '{"model":"deepseek-v4-flash","messages":[{"role":"user","content":"1+1=?"}]}'

# SearXNG
curl "http://localhost:8889/search?q=test&format=json"
```

---

### Phase 3：Ollama 部署（半天）

#### Step 3.1 — 安装并配置存储路径

```bash
brew install ollama

# 模型存到外接 4TB SSD
launchctl setenv OLLAMA_MODELS /Volumes/Data/Ollama-Models/

# 持久化
mkdir -p ~/Library/LaunchAgents
cat > ~/Library/LaunchAgents/com.ollama.models.plist << 'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.ollama.models</string>
    <key>ProgramArguments</key>
    <array>
        <string>/bin/launchctl</string>
        <string>setenv</string>
        <string>OLLAMA_MODELS</string>
        <string>/Volumes/Data/Ollama-Models/</string>
    </array>
    <key>RunAtLoad</key>
    <true/>
</dict>
</plist>
EOF
launchctl load ~/Library/LaunchAgents/com.ollama.models.plist

# 允许远程访问
launchctl setenv OLLAMA_HOST 0.0.0.0:11434
brew services restart ollama
```

#### Step 3.2 — 拉取模型

```bash
# 推理模型
ollama pull qwen2.5:32b        # 日常用，~20GB
ollama pull deepseek-coder-v2  # 代码模型，~40GB

# 嵌入模型
ollama pull bge-m3             # 多语言嵌入

# ✅ 验证
ollama list
ollama run qwen2.5:32b "你好"
```

---

### Phase 4：MBP 端配置（半天）

#### Step 4.1 — 安装 Tailscale

```bash
brew install --cask tailscale
open -a Tailscale
# 登录同一账号

# ✅ 验证
tailscale status
curl -s http://100.x.x.1:3000/api/status    # Mac mini One-API
curl -s http://100.x.x.1:11434/api/tags     # Mac mini Ollama
```

#### Step 4.2 — 配置环境变量

```bash
# 写入 ~/.zshrc（Chezmoi 会自动管理）
export OLLAMA_HOST=http://100.x.x.1:11434
export ONE_API=http://100.x.x.1:3000/v1

# ✅ 验证（从 MBP 调 Mac mini 的服务）
curl http://100.x.x.1:3000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer sk-xxx" \
  -d '{"model":"deepseek-v4-flash","messages":[{"role":"user","content":"hi"}]}'

ollama run qwen2.5:32b "hello"  # 远程调用 Mac mini
```

#### Step 4.3 — 安装 Chezmoi（作为配置源端）

```bash
brew install chezmoi
chezmoi init

# 追踪配置
chezmoi add ~/.zshrc
chezmoi add ~/.gitconfig
chezmoi add ~/.config/hermes/config.yaml

# 添加 Brewfile
brew bundle dump --describe --file=~/Desktop/Brewfile
chezmoi add ~/Desktop/Brewfile

# 编写主机名模板
chezmoi edit ~/.zshrc
# 添加：
# {{ if eq .chezmoi.hostname "MBP-M5" }}
# export OLLAMA_HOST=http://100.x.x.1:11434
# export ONE_API=http://100.x.x.1:3000/v1
# {{ else if eq .chezmoi.hostname "Mac-mini-2" }}
# export OLLAMA_HOST=127.0.0.1:11434
# export ONE_API=http://127.0.0.1:3000/v1
# {{ end }}

# 推送到 GitHub
cd ~/.local/share/chezmoi
gh repo create dotfiles --private
git add -A && git commit -m "init"
git push -u origin main
```

---

### Phase 5：Mac mini 接收 Chezmoi 配置（15 分钟）

```bash
brew install chezmoi
chezmoi init --apply git@github.com:starlink-awaken/dotfiles.git

# ✅ 验证
echo $OLLAMA_HOST    # 127.0.0.1:11434 ✓
source ~/.zshrc
```

---

### Phase 6：备份体系（半天）

#### Step 6.1 — Y7000P 插好 WD_BLACK + 开 SMB 共享

```
1. 插 WD_BLACK P10 到 Y7000P USB 口
2. 创建 G:\MacMini_TM 和 G:\MBP_TM 目录
3. 右键 G:\MacMini_TM → 属性 → 共享 → 高级共享
   共享名: Mac_TimeMachine
   权限: 当前用户完全控制
```

#### Step 6.2 — Mac mini 设置 Time Machine

```bash
# 挂载 SMB 共享
open smb://100.x.x.3/Mac_TimeMachine

# 创建 Sparse Bundle（1TB 上限）
hdiutil create -size 1t \
  -type SPARSEBUNDLE \
  -fs APFS \
  -volname MacMini_Backup \
  /Volumes/Mac_TimeMachine/MacMini_TM.sparsebundle

# 指定备份目标
sudo tmutil setdestination '/Volumes/MacMini_Backup'

# ✅ 验证
tmutil destinationinfo
```

#### Step 6.3 — MBP 设置 Time Machine

```bash
open smb://100.x.x.3/Mac_TimeMachine

hdiutil create -size 500g \
  -type SPARSEBUNDLE \
  -fs APFS \
  -volname MBP_Backup \
  /Volumes/Mac_TimeMachine/MBP_TM.sparsebundle

sudo tmutil setdestination '/Volumes/MBP_Backup'
```

---

## 九、最终服务端口一览

```
Mac mini (100.x.x.1)        端口
────────────────────────────────
One-API 管理面板              :3000
One-API API 接口              :3000/v1
Ollama API                    :11434
SearXNG 搜索                  :8889
Portainer 管理面板            :9000
MySQL                         :3307
Redis                         :6379
SSH                           22

Y7000P (100.x.x.3)
────────────────────────────────
SMB 共享（Time Machine）       :445
```

## 十、日常操作

```
MBP 打开 → 代码写起来
  Hermes 自动调 100.x.x.1:3000 → One-API → 代理 → DeepSeek/GLM/Kimi
  Ollama 自动调 100.x.x.1:11434 → 本地推理
  需要备份 → 自动到 Y7000P 的 WD_BLACK

Mac mini 永不离线
  Docker 跑 One-API 全家桶
  Ollama 当推理服务器
  代理常开 → 所有 AI 厂商可达

Y7000P 想玩就玩
  打游戏 → 开
  不打 → 就是 SMB 文件服务器
```

## 十一、关键说明

| 问题 | 答案 |
|------|------|
| **One-API 在哪？** | **Mac mini**（走本机代理，出墙调 DeepSeek/GLM/Kimi/MiniMax） |
| **Ollama 在哪？** | **Mac mini**（外接 4TB SSD 存模型权重，给 MBP 远程调用） |
| **Y7000P 干啥？** | 挂 WD_BLACK 开 SMB 共享 → Mac 的 Time Machine 目标。以及打游戏 |
| **MBP 2015 干啥？** | 闲置 / 可装 Linux 当实验机 |
| **单位台式机干啥？** | Tailscale 子网路由器，打通单位内网 |
| **Hermes 装几台？** | 只装 **MBP M5 Max** 一台。其他设备 SSH 远程控制 |
| **三星 SSD 干啥？** | MBP 随身携带，出差时放离线模型 + 项目文件 |
