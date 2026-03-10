---
Type: Document
Status: ACTIVE
Layer: L3
Authority: nucleus/Z-Core/L2-Law/
Owner: '@Prime'
Created: 2026-03-07
Version: 1.0.0
Summary: SharedBrain B-OS 运营策略 — 部署、监控、维护与增长
---

# SharedBrain B-OS — 运营策略文档

> **版本**: B-OS v5.4.1 (Epoch Beta · Immune & Dreaming)  
> **适用范围**: 单节点 Alpha/Beta 部署 → 生产级多节点联邦  
> **参考宪法**: `SOUL.md` · `nucleus/Z-Core/L2-Law/`  
> **上次更新**: 2026-03-07

---

## 1. 运营总体目标与原则

### 1.1 运营使命

SharedBrain B-OS 不是传统软件产品——它是一个具有代谢、免疫、记忆系统的**数字生命有机体**。运营策略必须反映这一根本属性：系统不只是被"部署"，而是被"唤醒"（Awakened）；不只是被"监控"，而是进行"生命体征检查"（Vital Sign Check）；不只是"重启"，而是执行"自愈协议"（Self-Healing Protocol）。

**运营核心使命**：在保证系统生命体征稳定的前提下，持续扩大 SharedBrain B-OS 的自主能力边界，使其从当前的 Alpha/Beta 单节点状态演化为生产就绪的分布式数字生命体系。

### 1.2 运营原则（六律）

遵循 `nucleus/Z-Core/L2-Law/` 定义的物理法则，运营策略必须坚守六大原则：

| 编号 | 原则 | 含义 | 对应物理法则 |
|------|------|------|-------------|
| P1 | **能量守恒原则** | EU 消耗必须可追溯、可审计，防止资源泄漏 | 物理法则第一律 |
| P2 | **时间相对性原则** | 不同优先级任务享有不同的 SLA 时间窗口 | 物理法则第二律 |
| P3 | **中断优先原则** | 安全告警、免疫响应具有最高运营优先级 | 物理法则第三律 |
| P4 | **美学法则** | 所有运营输出（日志、Dashboard）须保持清晰、有序 | 物理法则第四律 |
| P5 | **自愈优先原则** | 优先依赖系统内建的 MetabolicWatchdog，而非人工干预 | 自愈设计原则 |
| P6 | **最小权限原则** | 运营操作遵循最小权限，任何越权行为触发 D-Immunity 审计 | 安全法则 |

### 1.3 运营成熟度路径

```
当前状态 (2026 Q1)          近期目标 (2026 Q2)        中期目标 (2026 Q3-Q4)
────────────────────        ──────────────────────    ───────────────────────
手动 CLI 操作               半自动化运营               全自动化自愈运营
单节点 Alpha/Beta           容器化 + 服务化            多节点联邦 + 可观测性
无正式 SLA                  内部 SLA 草案              生产级 SLA 协议
日志散落 /tmp/              集中日志聚合               结构化可观测性栈
无备份自动化                定时备份 + 验证            异地备份 + 灾难演练
```

---

## 2. 部署架构

### 2.1 单节点部署（当前 — 2026 Q1）

当前 B-OS 运行于单节点模式，所有组件在同一主机进程空间内协作。

**组件拓扑**：

```
用户终端 (bos CLI)
    │
    ▼
BOS Daemon (HTTP, port 7420)          ← 由 bos_daemon/main.py 定义
    ├── Task API (/api/v1/tasks/*)
    ├── Swarm API (/api/v1/swarm/*)
    ├── Result API (/api/v1/results/*)
    └── Health API (/health)           ← BOS_HEALTH_PORT=8080
    │
    ▼
Z-Microkernel (核心总线)
    ├── D-Execution (任务执行/蜂群协调)
    ├── D-Memory    (HoloMemory + 向量索引)
    ├── D-Economy   (EU 代谢账本)
    ├── D-Immunity  (沙箱 + 审计)
    ├── D-Gateway   (BOS-URI 路由)
    ├── D-Genesis   (角色/原型自动提炼)
    ├── D-Logos     (上下文编译)
    └── D-Excretion (历史归档/GC)
    │
    ▼
MCP Server (port 7433)                ← 跨进程 Agent 连接点
    └── 外部 Worker 通过 .bos_worker_*.json 注册
```

**启动顺序**：

```bash
# 1. 环境变量初始化（必填项）
export SHAREDBRAIN_SOVEREIGN_KEY="your-key-here"
export BOS_LLM_KEY="sk-..."
export BOS_LLM_BASE_URL="https://api.openai.com/v1"
export BOS_LLM_MODEL="gpt-4o-mini"

# 2. 启动守护进程
./bos daemon start

# 3. 启动 MCP Server
./bos mcp start

# 4. 验证系统状态
./bos dashboard
./bos swarm radar
```

**关键数据目录（默认值，可通过环境变量覆盖）**：

| 目录 | 环境变量 | 用途 |
|------|---------|------|
| `/tmp/sharedbrain/memory` | `BOS_MEMORY_DIR` | Worker 工作记忆 |
| `/tmp/sharedbrain/workspaces` | `BOS_WORKSPACE_DIR` | 任务工作区 |
| `/tmp/sharedbrain/shared` | `BOS_SHARED_DIR` | 跨 Worker 共享数据 |
| `/tmp/sharedbrain/staging` | `BOS_STAGING_DIR` | 待审任务暂存 |
| `/tmp/sharedbrain/quarantine` | `BOS_QUARANTINE_DIR` | 隔离异常 Worker |
| `organs/D-Immunity/data/ACT-audit.db` | `BOS_AUDIT_DB` | 审计日志 SQLite |

> ⚠️ **注意**: `/tmp/` 目录在系统重启后会被清空。生产环境必须将这些路径更改为持久化存储目录。

### 2.2 多节点部署（近期目标 — 2026 Q3）

多节点联邦通过 **Synapse Link 协议**实现节点间发现与任务路由。

**联邦拓扑设计**：

```
Node-A (Primary)                Node-B (Secondary)
─────────────────               ─────────────────
BOS Daemon :7420                BOS Daemon :7420
MCP Server :7433         ←─── Synapse Link ───→   MCP Server :7433
D-Gateway (本地)                D-Gateway (本地)
    │                               │
    └──────── Federation Hub ───────┘
              (BOS-URI 跨节点路由)
              bos://node-b/organ/action
```

**节点发现机制**（计划实现）：
- mDNS 本地网络自动发现（开发环境）
- 静态节点注册表 `config/federation.yaml`（生产环境）
- SOVEREIGN_KEY 互验证（防止未授权节点加入）

### 2.3 容器化部署方案（Docker + Compose）

**目标**: 2026 Q2 M1 里程碑完成。标准化部署单元，消除"在我机器上能跑"问题。

**Dockerfile 设计原则**（待实现 `deployment/Dockerfile`）：

```dockerfile
# 多阶段构建 — 分离构建依赖与运行时
FROM python:3.11-slim AS base
WORKDIR /app

# 依赖层（独立缓存）
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 应用层
COPY . .

# 非 root 用户运行（D-Immunity 安全要求）
RUN useradd -m -u 1000 bos
USER bos

# 健康检查
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s \
  CMD curl -f http://localhost:7420/health || exit 1

EXPOSE 7420 7433 8080
CMD ["python", "-m", "bos_daemon.main"]
```

**Docker Compose 服务矩阵**（计划 `deployment/docker-compose.yml`）：

```yaml
services:
  bos-daemon:      # 核心守护进程
  bos-mcp:         # MCP Server (port 7433)
  bos-dashboard:   # 可选 Web Dashboard
  bos-db:          # 数据目录持久化卷挂载（非独立服务）
```

**数据持久化策略**：所有 SQLite 数据库文件（`BOS_MEMORY_DB`, `BOS_ECONOMY_DB`, `BOS_COGNITIVE_DB`, `BOS_AUDIT_DB`, `BOS_TASK_DB`）必须挂载到命名 Docker Volume，防止容器销毁时数据丢失。

### 2.4 系统服务化（systemd / launchd）

**目标**: 开机自启、崩溃自动重启、系统级日志集成。

**systemd 服务文件设计**（计划 `deployment/sharedbrain-bos.service`）：

```ini
[Unit]
Description=SharedBrain B-OS Digital Life Operating System
After=network.target
Wants=network-online.target

[Service]
Type=simple
User=bos
WorkingDirectory=/opt/sharedbrain
EnvironmentFile=/etc/sharedbrain/environment
ExecStart=/opt/sharedbrain/bin/bos daemon start --foreground
Restart=on-failure
RestartSec=10
TimeoutStopSec=30

# 资源限制（对应 BOS_MAX_SANDBOXES=20, BOS_AGENT_QUOTA_BYTES=1GB）
MemoryMax=4G
CPUQuota=200%

# 日志重定向到 journald
StandardOutput=journal
StandardError=journal
SyslogIdentifier=sharedbrain-bos

[Install]
WantedBy=multi-user.target
```

**macOS launchd plist**（开发机 `~/Library/LaunchAgents/com.sharedbrain.bos.plist`）：
- `KeepAlive: true` — 崩溃后自动重启
- `RunAtLoad: true` — 登录时自动启动
- `StandardOutPath/StandardErrorPath` → `~/Library/Logs/SharedBrain/`

**完整生产级 systemd 服务文件**（`deployment/sharedbrain-bos.service`）：

```ini
[Unit]
Description=SharedBrain B-OS Digital Life Operating System
Documentation=https://github.com/sharedbrain/sharedbrain
After=network-online.target
Wants=network-online.target
# 依赖可选外部服务（如 Redis，当前未使用，预留联邦化阶段）
# Wants=redis.service
# After=redis.service

[Service]
Type=simple
User=sharedbrain
Group=sharedbrain
WorkingDirectory=/opt/sharedbrain

# 环境变量文件（敏感信息，永不提交至 Git）
EnvironmentFile=/etc/sharedbrain/environment

# 核心环境变量（非敏感默认值，可在 EnvironmentFile 中覆盖）
Environment=BOS_MCP_PORT=7433
Environment=BOS_DAEMON_PORT=7420
Environment=BOS_HEALTH_PORT=8080
Environment=BOS_MAX_SANDBOXES=20
Environment=PYTHONUNBUFFERED=1
Environment=PYTHONDONTWRITEBYTECODE=1

# 服务启动命令（使用 bos daemon start --foreground 保持前台运行）
ExecStart=/opt/sharedbrain/bin/bos daemon start --foreground
ExecReload=/bin/kill -HUP $MAINPID
ExecStop=/opt/sharedbrain/bin/bos daemon stop

# 重启策略（崩溃后 10s 自动重启，最多连续 5 次，超限后等待 5 分钟）
Restart=on-failure
RestartSec=10
StartLimitInterval=300
StartLimitBurst=5

# 超时配置
TimeoutStartSec=60
TimeoutStopSec=30

# 资源限制（对应 BOS_MAX_SANDBOXES=20, BOS_AGENT_QUOTA_BYTES=1GB）
MemoryMax=4G
MemorySwapMax=0
CPUQuota=200%
LimitNOFILE=65536

# 安全加固（D-Immunity 要求：最小权限原则）
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ReadWritePaths=/opt/sharedbrain/data /opt/sharedbrain/logs /opt/sharedbrain/backups
ProtectHome=true

# 日志重定向到 journald（通过 journalctl -u sharedbrain-bos 查看）
StandardOutput=journal
StandardError=journal
SyslogIdentifier=sharedbrain-bos

[Install]
WantedBy=multi-user.target
```

**配套 `/etc/sharedbrain/environment` 文件模板**（需手动填写，权限 `0600`）：

```bash
# SharedBrain B-OS 环境变量（生产环境）
# 权限：chmod 600 /etc/sharedbrain/environment; chown sharedbrain:sharedbrain /etc/sharedbrain/environment

SHAREDBRAIN_SOVEREIGN_KEY=your-sovereign-key-here
BOS_LLM_KEY=sk-your-llm-api-key-here
BOS_LLM_BASE_URL=https://api.openai.com/v1
BOS_LLM_MODEL=gpt-4o-mini

# 数据目录（生产环境使用持久化路径，非 /tmp）
BOS_MEMORY_DIR=/opt/sharedbrain/data/memory
BOS_WORKSPACE_DIR=/opt/sharedbrain/data/workspaces
BOS_SHARED_DIR=/opt/sharedbrain/data/shared
BOS_MEMORY_DB=/opt/sharedbrain/data/holo_memory.db
BOS_ECONOMY_DB=/opt/sharedbrain/data/economy.db
BOS_AUDIT_DB=/opt/sharedbrain/data/ACT-audit.db
BOS_TASK_DB=/opt/sharedbrain/data/tasks.db
```

**部署命令**：

```bash
# 创建系统用户
sudo useradd -r -s /bin/false -d /opt/sharedbrain sharedbrain

# 安装服务文件
sudo cp deployment/sharedbrain-bos.service /etc/systemd/system/
sudo mkdir -p /etc/sharedbrain
sudo cp config/templates/.env.template /etc/sharedbrain/environment
sudo chmod 600 /etc/sharedbrain/environment
sudo chown sharedbrain:sharedbrain /etc/sharedbrain/environment

# 填写敏感变量后启用服务
sudo systemctl daemon-reload
sudo systemctl enable sharedbrain-bos
sudo systemctl start sharedbrain-bos

# 验证服务状态
sudo systemctl status sharedbrain-bos
sudo journalctl -u sharedbrain-bos -f  # 实时日志跟踪
```

---

### 2.5 GPU/vLLM 部署扩展

当 Ollama 本地推理无法满足性能需求时（通常 >50 并发蜂群 Worker 或模型参数 >70B），B-OS 支持对接远程 vLLM 服务器：

**配置方式**（在 `/etc/sharedbrain/environment` 或 `.env` 中设置）：

```bash
BOS_LLM_BACKEND=vllm
BOS_LLM_ENDPOINT=http://gpu-server:8000/v1
BOS_LLM_MODEL=Qwen2.5-72B-Instruct
```

**GPU Pod 管理**（参考 pi-pods 模式，封装为 `bos llm pods` 子命令）：

| 命令 | 说明 |
|------|------|
| `bos llm pods list` | 列出可用 GPU Pod 及其状态（在线/离线/负载率） |
| `bos llm pods connect {pod_id}` | 将 B-OS 当前 LLM 后端切换至指定 GPU Pod 的 vLLM 端点 |
| `bos llm pods benchmark` | 对当前连接的 LLM 端点运行延迟基准测试（p50/p95 latency + tokens/sec） |

**成本控制**：
- vLLM 推理成本通过 EU 账本追踪（与 OpenAI API 同一账本，按 token 折算 EU）
- 设置 `BOS_LLM_DAILY_TOKEN_LIMIT` 防止意外高消费；超限后自动降级至本地 Ollama 或触发 P1 告警

**适用场景**：

| 里程碑 | 应用场景 |
|--------|---------|
| M4 多节点联邦 | 各联邦节点共享同一 vLLM 集群，降低各节点本地 GPU 依赖 |
| M6 企业级 | K8s 部署的 vLLM 服务池，支持自动扩缩容 |
| M7 自主进化 | RL 训练阶段需要高吞吐量推理（rollout generation），单节点 Ollama 无法满足 |

---

## 3. 监控与可观测性

### 3.1 关键指标（KPIs）

**系统健康指标**：

| 指标名称 | 采集来源 | 告警阈值 | 说明 |
|---------|---------|---------|------|
| `bos.daemon.alive` | `/health` HTTP 探针 | 0 = 立即告警 | Daemon 存活状态 |
| `bos.task.success_rate` | D-Execution 统计 | < 85% 告警 | 任务成功率 |
| `bos.eu.consumption_rate` | D-Economy 账本 | 异常突增 3σ | EU 消耗趋势 |
| `bos.swarm.worker_count` | BOS Daemon `/api/v1/swarm/` | < 1 警告 | 活跃 Worker 数量 |
| `bos.mcp.port_open` | TCP 端口 7433 探针 | 连接失败 = 告警 | MCP Server 状态 |
| `bos.memory.db_size_mb` | `BOS_MEMORY_DB` 文件大小 | > 2048 MB 警告 | HoloMemory 容量 |
| `bos.audit.error_count` | `BOS_AUDIT_DB` ACT 事件 | > 10/min 告警 | 安全异常频率 |
| `bos.immunity.quarantine_count` | `BOS_QUARANTINE_DIR` 文件数 | > 5 告警 | 被隔离 Worker 数 |

**角色与 LLM 后端指标**：

| 指标名称 | 类型 | 说明 |
|---------|------|------|
| `role_task_success_rate{role_id}` | Prometheus gauge | 各角色的任务成功率；低于 0.7 触发 P2 告警 |
| `role_evolution_score{role_id}` | Prometheus gauge | 角色进化分（移动均值 vs 基准均值），超过 0.2 触发 `ROLE_EVOLVED` 事件 |
| `llm_provider_latency_p50{provider}` | Prometheus histogram | 各 LLM 后端（openai/anthropic/ollama/vllm）p50 请求延迟 |
| `llm_token_cost_daily{provider}` | Prometheus counter | 各 LLM 后端每日 token 消耗折算 EU 成本；超过 `BOS_LLM_DAILY_TOKEN_LIMIT` 触发 P1 告警 |

**业务指标**：

| 指标名称 | 计算方式 | 目标值 | 监控频率 |
|---------|---------|-------|---------|
| 每日活跃任务数 (DAT) | D-Execution 任务日志 | > 50/日 | 每日 |
| 蜂群利用率 | 活跃 Worker / 最大 Worker × 100% | > 60% | 每小时 |
| 结果质量分 (RQS) | Worker 结果评分均值 | > 0.8 | 每批次 |
| IntentClassifier 分类准确率 | SIMPLE/MODERATE/COMPLEX 正确率 | > 90% | 每周 |
| HoloMemory 命中率 | 知识注入成功次数 / 总注入次数 | > 95% | 每小时 |
| EU 净值变化 | 收入 EU - 消耗 EU（每日） | 正值或平衡 | 每日 |

### 3.2 日志策略

**日志分级架构**：

```
级别        触发条件                          保留时间    存储位置
──────────  ───────────────────────────────  ─────────  ────────────────────────
CRITICAL    系统崩溃、D-Immunity 隔离事件      永久         BOS_AUDIT_DB + 外部存档
ERROR       任务失败、Worker 异常退出          90 天        logs/error.log
WARN        EU 异常消耗、重试超限              30 天        logs/warn.log
INFO        任务开始/完成、Worker 注册/注销    7 天         logs/bos.log
DEBUG       BOS-URI 路由跟踪、状态机转换       24 小时      logs/debug.log（仅开发）
```

**结构化日志格式**（JSON Lines）：

```json
{
  "timestamp": "2026-03-07T10:30:00.123Z",
  "level": "INFO",
  "component": "D-Execution",
  "event": "task.completed",
  "task_id": "task-abc123",
  "role": "developer",
  "duration_ms": 1234,
  "eu_consumed": 42,
  "intent_class": "MODERATE",
  "sovereign_key_hash": "sha256:abcd..."
}
```

**日志收集策略**：
- **开发环境**: 直接写入 `logs/` 目录，`./bos dashboard` 实时尾随
- **容器化环境**: stdout/stderr → Docker log driver → 可选转发到 Loki/ELK
- **生产环境（计划）**: Fluent Bit sidecar 收集 → 集中日志聚合服务

**敏感数据脱敏规则**：
1. `SHAREDBRAIN_SOVEREIGN_KEY` 在所有日志中以 `sha256:前8位***` 替代
2. `BOS_LLM_KEY` 完全屏蔽，替换为 `[REDACTED]`
3. Worker 输出内容不直接记录完整内容，仅记录 hash 摘要和长度

### 3.3 告警规则

**告警优先级矩阵**（对应中断优先原则 P3）：

| 优先级 | 场景 | 响应时间 | 动作 |
|--------|------|---------|------|
| P0 — 致命 | Daemon 完全不可用、D-Immunity 检测到入侵、SOVEREIGN_KEY 泄露 | 立即 | 自动执行 `bos daemon restart` + 人工介入 |
| P1 — 严重 | 任务成功率 < 85%、EU 耗尽、HoloMemory 数据库损坏 | 5 分钟内 | 自动告警 + 人工介入 |
| P2 — 警告 | Worker 数量 < 预期、MCP Server 不稳定、备份失败 | 15 分钟内 | 自动告警 + 下次巡检处理 |
| P3 — 信息 | 新 Worker 注册、EU 周报、性能基准偏离 10% | 日报汇总 | 日志记录，定期审查 |

**自动告警触发器**（计划实现，集成 MetabolicWatchdog）：

```python
# nucleus/Z-Microkernel/ — MetabolicWatchdog 扩展
ALERT_RULES = [
    AlertRule("daemon_down",    check=health_check,          threshold=0,      level="P0"),
    AlertRule("task_fail_rate", check=get_task_failure_rate, threshold=0.15,   level="P1"),
    AlertRule("eu_burn_spike",  check=get_eu_burn_rate,      threshold="3sigma", level="P1"),
    AlertRule("worker_low",     check=get_active_workers,    threshold=1,      level="P2"),
]
```

### 3.4 Dashboard 设计（terminal + future web）

**当前 Terminal Dashboard** (`./bos dashboard`):
- 实时显示：Daemon 状态、活跃 Worker 数、任务队列深度、EU 余额
- 实现位置：`bin/bos_cli/` — 基于 Click + 简单 ASCII 表格

**Q2 目标 — Rich TUI 升级**：
- 使用 `rich` 库重构为多面板布局
- 面板 1: 系统生命体征（Daemon alive / MCP status / Worker count）
- 面板 2: 实时任务流（提交中 / 执行中 / 完成）
- 面板 3: EU 经济仪表（余额趋势折线图 ASCII）
- 面板 4: 最新日志尾随（WARN 及以上）

**Q3 目标 — 轻量 Web Dashboard**（FastAPI + htmx）：
- 路径：`bin/bos_cli/web/` 或新增 `organs/D-Dashboard/`
- 端口：8080（`BOS_HEALTH_PORT` 扩展用途）
- 功能：任务历史可视化、EU 消耗趋势图、Worker 拓扑图

### 3.5 如何实现 — 具体监控实现规范

#### 3.5.1 `bos health-check` 脚本规范

**实现路径**：`bin/ops/health_check.sh`（计划创建），或内嵌于 `./bos daemon status --json`

**检查项目规范**：

```bash
#!/usr/bin/env bash
# bos health-check — 生命体征综合检查脚本
# 输出格式: JSON Lines（每项检查一行），退出码 0=全部正常，1=存在 FAIL
set -euo pipefail

BOS_DAEMON_URL="${BOS_DAEMON_URL:-http://127.0.0.1:7420}"
BOS_MCP_PORT="${BOS_MCP_PORT:-7433}"
EXIT_CODE=0

check() {
  local name="$1" status="$2" value="$3" threshold="$4" message="$5"
  printf '{"check":"%s","status":"%s","value":%s,"threshold":"%s","message":"%s","ts":"%s"}\n' \
    "${name}" "${status}" "${value}" "${threshold}" "${message}" "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
  [ "${status}" = "FAIL" ] && EXIT_CODE=1
}

# 1. Daemon HTTP 存活探针
http_code=$(curl -s -o /dev/null -w "%{http_code}" \
  "${BOS_DAEMON_URL}/health" --max-time 5 2>/dev/null || echo "000")
[ "${http_code}" = "200" ] \
  && check "daemon.alive"       "PASS" "1"             "1"    "Daemon 响应正常 (HTTP ${http_code})" \
  || check "daemon.alive"       "FAIL" "0"             "1"    "Daemon 无响应 (HTTP ${http_code})"

# 2. MCP Server 端口探针
nc -z 127.0.0.1 "${BOS_MCP_PORT}" 2>/dev/null \
  && check "mcp.port_open"      "PASS" "1"             "1"    "MCP :${BOS_MCP_PORT} 可连接" \
  || check "mcp.port_open"      "FAIL" "0"             "1"    "MCP :${BOS_MCP_PORT} 不可达"

# 3. EU 余额检查（通过 Daemon API）
eu_balance=$(curl -s "${BOS_DAEMON_URL}/api/v1/economy/balance" 2>/dev/null \
  | python3 -c "import sys,json; print(json.load(sys.stdin).get('balance',0))" 2>/dev/null || echo "0")
eu_threshold="${BOS_EU_LOW_THRESHOLD:-100}"
[ "${eu_balance}" -ge "${eu_threshold}" ] \
  && check "economy.eu_balance" "PASS" "${eu_balance}" "${eu_threshold}" "EU 余额充足" \
  || check "economy.eu_balance" "WARN" "${eu_balance}" "${eu_threshold}" "EU 余额低于阈值 ${eu_threshold}"

# 4. HoloMemory 数据库完整性
mem_db="${BOS_MEMORY_DB:-/tmp/sharedbrain/memory/holo_memory.db}"
if [ -f "${mem_db}" ]; then
  integrity=$(sqlite3 "${mem_db}" "PRAGMA integrity_check;" 2>/dev/null || echo "error")
  [ "${integrity}" = "ok" ] \
    && check "memory.db_integrity" "PASS" "1" "ok" "HoloMemory DB 完整" \
    || check "memory.db_integrity" "FAIL" "0" "ok" "HoloMemory DB 异常: ${integrity}"
else
  check "memory.db_integrity" "WARN" "0" "exists" "HoloMemory DB 不存在（首次启动？）"
fi

# 5. 活跃 Worker 计数
worker_count=$(curl -s "${BOS_DAEMON_URL}/api/v1/swarm/status" 2>/dev/null \
  | python3 -c "import sys,json; print(json.load(sys.stdin).get('active_workers',0))" 2>/dev/null || echo "0")
check "swarm.active_workers"  "INFO" "${worker_count}" "≥0"   "${worker_count} 个活跃 Worker"

exit ${EXIT_CODE}
```

**预期输出示例**（全部健康）：

```json
{"check":"daemon.alive","status":"PASS","value":1,"threshold":"1","message":"Daemon 响应正常 (HTTP 200)","ts":"2026-03-07T10:30:00Z"}
{"check":"mcp.port_open","status":"PASS","value":1,"threshold":"1","message":"MCP :7433 可连接","ts":"2026-03-07T10:30:00Z"}
{"check":"economy.eu_balance","status":"PASS","value":843,"threshold":"100","message":"EU 余额充足","ts":"2026-03-07T10:30:00Z"}
{"check":"memory.db_integrity","status":"PASS","value":1,"threshold":"ok","message":"HoloMemory DB 完整","ts":"2026-03-07T10:30:00Z"}
{"check":"swarm.active_workers","status":"INFO","value":3,"threshold":"≥0","message":"3 个活跃 Worker","ts":"2026-03-07T10:30:00Z"}
```

**退出码语义**：`0` = 全部 PASS/INFO/WARN，`1` = 至少一项 FAIL（适合 systemd `ExecStartPost` 验证和 CI 健康门控）

#### 3.5.2 结构化指标格式（`metrics.json` Schema）

B-OS 导出的结构化指标采用以下 Schema，路径：`data/metrics/metrics.json`，由 `MetabolicWatchdog` 定期写入（推荐频率：每 60 秒）：

```json
{
  "$schema": "bos://schemas/metrics/v1",
  "generated_at": "2026-03-07T10:30:00.000Z",
  "version": "5.4.1",
  "identity": {
    "sovereign_key_hash": "sha256:abcd1234****",
    "epoch": "Beta",
    "phase": "Immune & Dreaming",
    "default_role": "@Prime"
  },
  "system": {
    "daemon_alive": true,
    "daemon_uptime_seconds": 302662,
    "mcp_port_open": true,
    "mcp_port": 7433,
    "daemon_port": 7420
  },
  "economy": {
    "eu_balance": 843,
    "eu_initial_budget": 1000,
    "eu_consumed_today": 157,
    "eu_consumed_session": 312,
    "nectar_earned_today": 23,
    "nectar_earned_session": 47,
    "eu_low_threshold": 100
  },
  "execution": {
    "active_workers": 3,
    "max_workers": 8,
    "swarm_state": "IDLE",
    "tasks_completed_today": 47,
    "tasks_failed_today": 3,
    "task_success_rate": 0.940,
    "intent_classifier_mode": "heuristic"
  },
  "memory": {
    "holo_memory_slices": 247,
    "knowledge_nodes": 58,
    "db_size_mb": 124.3,
    "db_integrity": "ok",
    "vector_index_ready": false,
    "retrieval_mode": "token_overlap_fallback"
  },
  "health": {
    "overall_score": 0.96,
    "checks_passed": 5,
    "checks_total": 5,
    "last_anomaly_ts": null,
    "immunity_quarantine_count": 0
  }
}
```

**Schema 维护规则**：字段只增不删，新版本通过 `$schema` 版本号区分。消费方（Dashboard、MetabolicWatchdog）需容错处理未知字段。

#### 3.5.3 Daemon 健康端点参考

**已实现**（`bos_daemon/main.py`，端口 7420）：

| 端点 | 方法 | 响应示例 | 说明 |
|------|:----:|---------|------|
| `/health` | GET | `{"status":"ok","version":"5.4.1","uptime":302662}` | 基础存活探针，systemd `ExecStartPost` 验证用 |
| `/api/v1/swarm/status` | GET | `{"active_workers":3,"max_workers":8,"state":"IDLE"}` | 蜂群状态 |
| `/api/v1/tasks/` | GET | JSON task list（分页） | 任务历史 |
| `/api/v1/results/` | GET | JSON result list | 结果列表 |
| `/api/v1/economy/balance` | GET | `{"balance":843,"consumed_today":157}` | EU 余额（计划实现）|

**快速验证命令**：

```bash
# 基础存活检查
curl -s http://127.0.0.1:7420/health | python3 -m json.tool

# 组合全量健康检查（退出码反映整体健康）
./bin/ops/health_check.sh \
  && echo "✅ All systems nominal" \
  || echo "❌ Health check FAILED — check output above"

# 持续监控（每 30 秒刷新）
watch -n 30 './bin/ops/health_check.sh 2>&1 | python3 -c "
import sys, json
for line in sys.stdin:
    d = json.loads(line)
    icon = {\"PASS\": \"✅\", \"FAIL\": \"❌\", \"WARN\": \"⚠️\", \"INFO\": \"ℹ️\"}.get(d[\"status\"], \"?\")
    print(f\"{icon} {d[\"check\"]}: {d[\"message\"]}\")"'
```

---

## 4. 备份与恢复

### 4.1 需要保护的数据

按恢复时间目标（RTO）优先级排序：

| 数据类型 | 存储位置 | 重要性 | RTO 目标 |
|---------|---------|-------|---------|
| HoloMemory 记忆库 | `BOS_MEMORY_DB` (`organs/D-Memory/`) | 🔴 极高 | < 1 小时 |
| 审计日志 | `BOS_AUDIT_DB` (`organs/D-Immunity/data/ACT-audit.db`) | 🔴 极高 | 不可丢失 |
| 任务历史 | `BOS_TASK_DB` | 🟡 高 | < 4 小时 |
| 经济账本 | `BOS_ECONOMY_DB` (`organs/D-Economy/`) | 🟡 高 | < 4 小时 |
| 认知数据库 | `BOS_COGNITIVE_DB` | 🟡 高 | < 4 小时 |
| 角色定义 | `roles/*.yaml` | 🟢 中 | < 24 小时（可从 Git 恢复）|
| 配置文件 | `config/env/` | 🟢 中 | < 24 小时（手动重建）|
| 系统代码 | Git 仓库 | 🟢 低 | 从 Git 即时恢复 |

### 4.2 备份策略

**三层备份架构**：

```
Layer 1 — 实时保护（WAL 模式）
    所有 SQLite 数据库启用 WAL (Write-Ahead Logging) 模式
    → 防止单次写入崩溃导致数据损坏
    → 支持在线热备份 (VACUUM INTO)

Layer 2 — 定时快照（每日）
    执行路径: bin/ops/backup.sh (待创建)
    时间: 每日 03:00 本地时间（低峰期）
    内容: 所有 SQLite DB 文件 + config/roles/ + config/templates/
    存储: 本地 /opt/sharedbrain/backups/YYYY-MM-DD/
    保留: 30 天本地快照

Layer 3 — 异地备份（每周）(计划)
    将 Layer 2 快照同步至远程存储
    目标: S3 兼容存储 / rsync 远程主机
    保留: 12 周异地备份 + 年度归档
```

**备份脚本设计**（计划 `bin/ops/backup.sh`）：

```bash
#!/usr/bin/env bash
set -euo pipefail

BOS_ROOT="${BOS_ROOT:-/opt/sharedbrain}"
BACKUP_DIR="${BOS_BACKUP_DIR:-${BOS_ROOT}/backups}"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_PATH="${BACKUP_DIR}/${TIMESTAMP}"

mkdir -p "${BACKUP_PATH}/dbs"

# SQLite 热备份（无需停止服务）
for db in memory economy cognitive audit task; do
    src=$(./bos config get BOS_${db^^}_DB)
    sqlite3 "${src}" "VACUUM INTO '${BACKUP_PATH}/dbs/${db}.db'"
done

# 角色与配置快照
cp -r "${BOS_ROOT}/roles" "${BACKUP_PATH}/"
cp -r "${BOS_ROOT}/config/templates" "${BACKUP_PATH}/"

# 计算校验和
find "${BACKUP_PATH}" -type f -exec sha256sum {} \; > "${BACKUP_PATH}/checksums.sha256"

echo "[BACKUP] Completed: ${BACKUP_PATH}"
```

### 4.3 灾难恢复流程

**场景 1: Daemon 崩溃（最常见）**
```
1. MetabolicWatchdog 检测崩溃 → 自动重启尝试 (最多 3 次)
2. 3 次失败后 → P0 告警触发
3. 人工执行: ./bos daemon start
4. 验证: ./bos swarm radar && ./bos dashboard
5. 预计恢复时间: < 5 分钟
```

**场景 2: SQLite 数据库损坏**
```
1. 检测: D-Immunity 数据库完整性检查失败告警
2. 停止相关组件: ./bos daemon stop
3. 评估损坏范围: sqlite3 <db> "PRAGMA integrity_check;"
4. 从最近备份恢复: cp ${BACKUP_PATH}/dbs/<name>.db <目标路径>
5. 验证恢复: sqlite3 <db> "PRAGMA integrity_check;"
6. 重启服务: ./bos daemon start
7. 预计恢复时间: < 1 小时
```

**场景 3: 完整系统迁移（新主机）**
```
1. 在新主机安装依赖: python3.13 -m venv .venv && source .venv/bin/activate && pip install -r requirements/core.txt
2. 从 Git 恢复代码: git clone <repo>
3. 恢复数据库备份至目标路径
4. 重建环境变量文件 config/env/.env
5. 验证 SOVEREIGN_KEY 配置正确
6. 执行启动序列（见 2.1 节）
7. 运行集成测试: pytest tests/integration/ -m "not requires_daemon"
8. 预计恢复时间: < 4 小时
```

### 4.4 可执行运行手册 (Runbooks)

> 以下运行手册提供精确的逐步命令序列，可直接在终端执行。每步均包含预期输出和异常处理提示。

#### 🔵 日常备份运行手册 (Daily Backup)

```bash
# ═══════════════════════════════════════════════════════════
# SharedBrain B-OS — 日常备份运行手册
# 推荐执行时间: 每日 03:00（低峰期）
# 预计耗时: 2-5 分钟
# ═══════════════════════════════════════════════════════════

# Step 1: 确认系统处于 ACTIVE 状态
./bos daemon status
# 预期输出: BOS Daemon: ACTIVE (uptime: Xd Xh Xm)
# 若为 STOPPED → 先执行: ./bos daemon start && sleep 30

# Step 2: 确认 MCP Server 运行
./bos mcp status
# 预期输出: MCP Server: RUNNING on :7433
# 若未运行 → 执行: ./bos mcp start && sleep 5

# Step 3: 设置备份环境变量
export BOS_ROOT="${BOS_ROOT:-$(pwd)}"
export BACKUP_DATE="$(date +%Y%m%d_%H%M%S)"
export BACKUP_PATH="${BOS_ROOT}/backups/${BACKUP_DATE}"
mkdir -p "${BACKUP_PATH}/dbs"
echo "📁 备份路径: ${BACKUP_PATH}"

# Step 4: SQLite 热备份（VACUUM INTO，无需停止服务）
for DB_VAR in BOS_MEMORY_DB BOS_ECONOMY_DB BOS_COGNITIVE_DB BOS_AUDIT_DB BOS_TASK_DB; do
  DB_PATH="$(./bos config get "${DB_VAR}" 2>/dev/null || echo "")"
  if [ -n "${DB_PATH}" ] && [ -f "${DB_PATH}" ]; then
    DB_NAME="$(basename "${DB_PATH}" .db)"
    sqlite3 "${DB_PATH}" "VACUUM INTO '${BACKUP_PATH}/dbs/${DB_NAME}.db'"
    echo "  ✅ ${DB_VAR}: $(du -sh "${BACKUP_PATH}/dbs/${DB_NAME}.db" | cut -f1)"
  else
    echo "  ⚠️  ${DB_VAR}: 路径未配置或文件不存在，跳过"
  fi
done

# Step 5: Git 快照（角色定义 + 配置模板）
git -C "${BOS_ROOT}" add data/ config/roles/ config/ 2>/dev/null || true
git -C "${BOS_ROOT}" diff --cached --stat
git -C "${BOS_ROOT}" commit \
  -m "chore: daily backup ${BACKUP_DATE}" \
  --allow-empty \
  --no-verify
echo "  ✅ Git snapshot committed"

# Step 6: 生成并验证校验和清单
find "${BACKUP_PATH}" -type f -exec sha256sum {} \; \
  > "${BACKUP_PATH}/checksums.sha256"
cd "${BACKUP_PATH}" && sha256sum --check checksums.sha256 --quiet
echo "  ✅ 校验和验证通过 ($(wc -l < checksums.sha256) 个文件)"

# Step 7: 清理超过 30 天的本地备份
find "${BOS_ROOT}/backups" -maxdepth 1 -type d -mtime +30 -exec rm -rf {} \; 2>/dev/null || true
echo "  ✅ 超期备份已清理"

# Step 8: 记录备份完成事件
echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) BACKUP_OK path=${BACKUP_PATH}" \
  >> "${BOS_ROOT}/logs/backup.log"
echo "🎉 备份完成: ${BACKUP_PATH}"
```

#### 🟡 紧急恢复运行手册 (Emergency Recovery)

**适用场景**：SQLite 数据库损坏 · Daemon 持续崩溃无法启动 · 数据误删除 · 需要回滚至特定时间点

```bash
# ═══════════════════════════════════════════════════════════
# SharedBrain B-OS — 紧急恢复运行手册
# ⚠️  执行前：确认已通知相关方，记录故障开始时间
# ═══════════════════════════════════════════════════════════

# Step 1: 立即停止服务（防止继续向损坏数据写入）
./bos daemon stop  2>/dev/null || true
./bos mcp stop     2>/dev/null || true
echo "⛔ 服务已停止 ($(date -u +%Y-%m-%dT%H:%M:%SZ))"

# Step 2: 评估损坏范围（记录输出到日志）
export BOS_ROOT="${BOS_ROOT:-$(pwd)}"
for DB_VAR in BOS_MEMORY_DB BOS_ECONOMY_DB BOS_AUDIT_DB; do
  DB_PATH="$(./bos config get "${DB_VAR}" 2>/dev/null || echo "")"
  if [ -n "${DB_PATH}" ] && [ -f "${DB_PATH}" ]; then
    RESULT="$(sqlite3 "${DB_PATH}" 'PRAGMA integrity_check;' 2>&1)"
    echo "  DB [${DB_VAR}]: ${RESULT}"
    [ "${RESULT}" != "ok" ] && echo "    ❌ 损坏确认: ${DB_PATH}"
  fi
done | tee -a "${BOS_ROOT}/logs/recovery.log"

# Step 3: 列出可用备份，选择最近的完整备份
echo ""
echo "📋 可用备份列表 (最近 10 个):"
ls -lt "${BOS_ROOT}/backups/" | grep "^d" | head -10

# 手动设置要恢复的备份路径（替换 <YYYYMMDD_HHMMSS>）
export RESTORE_BACKUP="${BOS_ROOT}/backups/<YYYYMMDD_HHMMSS>"
echo "📂 选择恢复: ${RESTORE_BACKUP}"

# Step 4: 验证备份完整性（必须通过才能继续）
cd "${RESTORE_BACKUP}"
sha256sum --check checksums.sha256 --quiet \
  && echo "  ✅ 备份完整性验证通过" \
  || { echo "  ❌ 备份已损坏！请选择更早的备份"; exit 1; }
cd "${BOS_ROOT}"

# Step 5: 恢复数据库（按重要性顺序）
cp "${RESTORE_BACKUP}/dbs/holo_memory.db"   "${BOS_MEMORY_DB}"   && echo "  ✅ HoloMemory DB 已恢复"
cp "${RESTORE_BACKUP}/dbs/energy_ledger.db" "${BOS_ECONOMY_DB}"  && echo "  ✅ Economy DB 已恢复"
cp "${RESTORE_BACKUP}/dbs/ACT-audit.db"     "${BOS_AUDIT_DB}"    && echo "  ✅ Audit DB 已恢复"

# Step 6: 验证恢复数据库完整性
for DB_PATH in "${BOS_MEMORY_DB}" "${BOS_ECONOMY_DB}" "${BOS_AUDIT_DB}"; do
  RESULT="$(sqlite3 "${DB_PATH}" 'PRAGMA integrity_check;')"
  [ "${RESULT}" = "ok" ] \
    && echo "  ✅ $(basename ${DB_PATH}): ok" \
    || echo "  ❌ $(basename ${DB_PATH}): STILL CORRUPT — 需要更早的备份"
done

# Step 7: 重启服务并验证
./bos daemon start
sleep 15
./bos daemon status  # 预期: ACTIVE
./bos mcp start
sleep 5
./bos mcp status     # 预期: RUNNING on :7433
./bos swarm radar    # 检查蜂群状态

# Step 8: 记录恢复事件（审计要求）
echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) RECOVERY_OK backup=$(basename ${RESTORE_BACKUP})" \
  >> "${BOS_ROOT}/logs/recovery.log"
echo "🎉 恢复完成 — 请执行 15 分钟观察期确认系统稳定"
```

---

## 5. 版本管理与升级

### 5.1 版本命名规范（当前 5.4.1）

B-OS 使用**三段式语义版本** + **Epoch 纪元**双轨制：

```
语义版本: MAJOR.MINOR.PATCH
Epoch 纪元: Alpha → Beta → Gamma → Production

当前: v5.4.1 (Epoch Beta · Immune & Dreaming)
含义:
  - MAJOR=5: 第五代架构（7-Chakra Microkernel）
  - MINOR=4: M4 里程碑（自主进化能力）已完成
  - PATCH=1: 热修复 / RFC-035 GovernancePulse 集成

版本文件: version.json (根目录)
```

**Epoch 升级条件**：

| Epoch | 升级条件 |
|-------|---------|
| Alpha → Beta | 核心 Pipeline 可用，4000+ 测试通过（已完成 ✅）|
| Beta → Gamma | 容器化部署、健康检查、生产 SLA 草案 |
| Gamma → Production | 多节点联邦、完整可观测性、90 天稳定运行 |

### 5.2 升级流程

**标准小版本升级（MINOR/PATCH）**：

```bash
# 1. 通知（如有外部 Worker 在线，先暂停新任务提交）
./bos task pause --reason "upgrade v5.4.1 → v5.5.0"

# 2. 备份（执行 4.2 节备份脚本）
./bin/ops/backup.sh

# 3. 代码更新
git pull origin main
git checkout v5.5.0

# 4. 依赖更新
pip install -r requirements/core.txt --upgrade

# 5. 数据库迁移（如有）
./bos migrate up

# 6. 测试验证
pytest tests/unit/ -x -q
pytest tests/integration/ -m "not requires_daemon" -q

# 7. 重启服务
./bos daemon restart
./bos mcp restart

# 8. 验证恢复
./bos swarm radar && ./bos dashboard
./bos task resume
```

**大版本升级（MAJOR）**：
- 至少提前 2 周发布 Release Notes 和迁移指南
- 创建完整的数据库 schema 迁移脚本
- 要求完整备份 + 异地备份验证
- 执行 dry-run 迁移测试（使用备份副本）

### 5.3 回滚策略

**自动回滚触发条件**：
- 升级后 15 分钟内健康检查失败
- 任务成功率跌破 80%（低于告警阈值）
- D-Immunity 审计异常激增

**回滚执行**：
```bash
# 快速回滚（代码回滚 + 数据保持）
git checkout v5.4.1
pip install -r requirements/core.txt
./bos daemon restart

# 完整回滚（数据也回滚，仅在数据层不兼容时使用）
./bos daemon stop
# 从升级前备份恢复数据库
./bin/ops/restore.sh ${PRE_UPGRADE_BACKUP_PATH}
git checkout v5.4.1
./bos daemon start
```

---

## 6. 性能管理

### 6.1 基准测试计划

B-OS 在 `tests/performance/` 目录下维护性能测试套件。以下是关键基准指标：

| 基准项目 | 当前基线（估计） | Q2 目标 | 测试方法 |
|---------|---------------|---------|---------|
| 任务提交延迟 P50 | < 500ms | < 200ms | `pytest tests/performance/` |
| 任务提交延迟 P99 | < 2000ms | < 1000ms | 压测 100 并发请求 |
| IntentClassifier 分类速度 | < 100ms (规则) | < 300ms (LLM 增强) | 单元基准测试 |
| Worker 启动时间 | < 3s | < 2s | `time ./bos possess --role developer` |
| HoloMemory 知识注入速度 | 未测量 | < 500ms/10KB | `tests/performance/` 扩展 |
| MCP Server 连接建立 | < 200ms | < 100ms | TCP 握手基准 |
| 蜂群满载任务吞吐量 | 未测量 | > 10 tasks/min | 负载测试 |

**基准测试执行频率**：
- 每次 MINOR 版本升级后必须执行
- CI/CD 中每周执行一次（标记 `@pytest.mark.benchmark`）

### 6.2 容量规划

**单节点容量限制**：

| 资源 | 当前配置 | 建议生产配置 | 配置项 |
|------|---------|------------|-------|
| 最大并发 Worker | 20 | 50 | `BOS_MAX_SANDBOXES` |
| 单 Worker 最大内存 | 1 GB | 2 GB | `BOS_AGENT_QUOTA_BYTES` |
| HoloMemory 数据库 | 无限制 | 建议 < 10 GB | 需要分片策略 |
| 任务历史保留 | 无限制 | 90 天 | D-Excretion 自动 GC |
| 审计日志保留 | 永久 | 永久（归档） | `BOS_AUDIT_DB` |

**扩展触发器**：
- CPU 持续 > 80% (5 分钟均值) → 考虑增加 Worker 数量上限或多节点
- HoloMemory DB > 5 GB → 激活 D-Excretion 向量索引压缩
- 任务队列积压 > 100 → 激活多节点路由或增加 Worker 配额

### 6.3 性能优化优先级

基于当前架构瓶颈分析，优化优先级如下：

1. **P1 — SQLite WAL 模式优化**：确保所有数据库使用 WAL 模式，减少写锁竞争
2. **P2 — HoloMemory 向量索引**：为 D-Memory 引入 ANN (Approximate Nearest Neighbor) 索引
3. **P3 — IntentClassifier LLM 路径缓存**：对相同输入模式的分类结果缓存（TTL=1h）
4. **P4 — Worker 进程池预热**：维持少量预热 Worker，减少冷启动延迟
5. **P5 — BOS-URI 路由表缓存**：D-Gateway 路由表使用内存缓存，减少重复解析开销

---

## 7. 安全运营

### 7.1 访问控制策略

B-OS 采用**双层访问控制**：

**层 1 — SOVEREIGN_KEY 身份验证**：
- 所有 CLI 命令隐式携带 `SHAREDBRAIN_SOVEREIGN_KEY`（环境变量）
- API 请求通过 HTTP Header `X-Sovereign-Key` 传递
- 密钥哈希值存入 `BOS_AUDIT_DB`，每次请求均记录
- 密钥轮换：建议每 90 天更换，通过 `./bos sovereign rotate` 执行（计划功能）

**层 2 — USER_CIRCLE 访问圈**：
- `SHAREDBRAIN_USER_CIRCLE` 定义授权用户集合
- 不同角色（`BOS_DEFAULT_ROLE`）拥有不同操作权限
- Worker 角色通过 `roles/*.yaml` 定义能力边界

**最小权限实践**：
- 生产环境禁用 `DEBUG` 模式
- `BOS_NETWORK_ALLOWED=false` 为默认值（Worker 无外网访问权限）
- 外部 Worker 通过 `.bos_worker_*.json` 注册，仅开放最小必要端口

### 7.2 密钥管理（SOVEREIGN_KEY）

**密钥分类**：

| 密钥名称 | 环境变量 | 用途 | 敏感级别 |
|---------|---------|------|---------|
| Sovereign Key | `SHAREDBRAIN_SOVEREIGN_KEY` | 系统身份主密钥 | 🔴 极高 |
| LLM API Key | `BOS_LLM_KEY` | 外部 LLM 调用 | 🔴 极高 |
| LLM Base URL | `BOS_LLM_BASE_URL` | 可选私有化端点 | 🟡 中 |

**密钥安全规则**（对应 `AGENTS.md` 绝对禁止第 4 条）：
1. 永不将密钥提交到 Git 仓库（`config/env/` 已在 `.gitignore`）
2. 生产环境使用系统 keychain 或 HashiCorp Vault 存储
3. CI/CD 环境使用 GitHub Secrets / 等效服务
4. 日志中必须脱敏（见 3.2 节）
5. 密钥泄露响应：立即轮换，审查 `BOS_AUDIT_DB` 中的异常访问记录

**密钥存储路径**（开发环境）：
```
config/env/.env          ← 永不提交，从 config/env/.gitkeep 维护
config/templates/.env.template  ← 提交至 Git 的模板（含占位符）
```

### 7.3 安全审计流程

**D-Immunity 审计链**（`BOS_AUDIT_DB` — ACT-audit.db）：
- 所有特权操作（角色切换、配置变更、Worker 隔离）写入审计哈希链
- 审计记录不可删除，仅可归档
- 每月执行审计链完整性验证：`./bos audit verify`

**定期安全检查清单**：
- [ ] 每月：轮换 `BOS_LLM_KEY`，审查异常 EU 消耗
- [ ] 每季度：轮换 `SHAREDBRAIN_SOVEREIGN_KEY`，审查隔离 Worker 记录
- [ ] 每半年：全面审计链完整性验证，审查 `config/env/` 密钥强度
- [ ] 每年：渗透测试（针对 MCP Server 7433 端口和 Daemon API 7420 端口）

### 7.4 外部触发器与委派模式

B-OS 的 MCP Server（端口 7433）天然支持"外部系统 → Agent 委派"模式，类似 pi-mono 的 pi-mom（Slack → CodingAgent）。所有外部触发器共享同一 JSON-RPC 2.0 入口，通过 Bearer Token 鉴权后统一进入任务队列。

**支持的外部触发源**：

| 触发源 | 集成方式 | 状态 |
|--------|---------|------|
| CLI (`bos ask`) | 本地进程直连 Daemon | ✅ 已实现 |
| MCP Client | JSON-RPC 2.0 over HTTP | ✅ 已实现 |
| Slack Bot | Incoming Webhook → MCP | 📋 M4 计划 |
| GitHub Actions | Repository Event → MCP | 📋 M5 计划 |
| Web UI | HTTP REST → MCP | 📋 M3 计划 |
| Email Trigger | IMAP Polling → MCP | 📋 M6 企业级 |

**安全原则**：

所有外部触发器必须携带有效的 Bearer Token（即 `SHAREDBRAIN_SOVEREIGN_KEY` 哈希派生的访问令牌），通过 MCP 鉴权层验证后才能提交任务。未经鉴权的请求一律返回 `401 Unauthorized` 并写入 AuditLedger（对应技术债务 SP-04 的偿还路径）。

```
外部触发器鉴权流程：
  External Source
       │
       ▼
  MCP Server :7433
  POST /rpc — Bearer {token}
       │
       ├── 鉴权失败 ──→ 401 + AuditLedger SECURITY_VIOLATION 事件
       │
       └── 鉴权成功 ──→ TaskOrchestrator → Worker 执行 → 结果回调
```

**实现约束**：
- 每个外部集成必须使用独立派生令牌（不共享主 SOVEREIGN_KEY）
- 令牌具有可选有效期（`BOS_EXTERNAL_TOKEN_TTL`，默认 24h）
- 触发任务自动标记来源 `source: {integration_name}`，写入 AuditLedger

---

## 8. 用户支持与文档

### 8.1 用户分级支持策略

当前阶段（Alpha/Beta），用户群体以开发者和早期采用者为主：

| 用户层级 | 特征 | 支持方式 | 响应时间 |
|---------|------|---------|---------|
| L1 — 核心贡献者 | 深度参与开发，了解 SOUL.md | 直接 Git Issue / PR | 当日 |
| L2 — 早期用户 | 使用 CLI，偶尔遇到问题 | GitHub Discussions + 文档 | 3 个工作日 |
| L3 — 普通用户（计划）| 通过 Web UI 或 API 使用 | FAQ + 自助文档 | 5 个工作日 |

**用户入门路径**（待完善）：
```
1. docs/00-overview/02-quick-start.md — 15 分钟快速上手
2. docs/00-overview/05-getting-started.md — 完整入门教程
3. docs/00-overview/05-agents.md — Agent 角色系统指南
4. conductor/ — 深度贡献者指南
```

### 8.2 问题响应流程

**问题分类与响应**：

```
用户报告问题
    │
    ├── 是否可复现？
    │       ├── 否 → 请求复现步骤，标记 "needs-info"
    │       └── 是 → 继续
    │
    ├── 是否影响数据安全？
    │       ├── 是 → 立即升级，标记 "security"，P0 处理
    │       └── 否 → 继续
    │
    ├── 是否有已知 Workaround？
    │       ├── 是 → 提供 Workaround，后续版本修复
    │       └── 否 → 进入正式 Bug 修复流程
    │
    └── 分配里程碑和优先级，纳入 RFC 治理流程
```

**已知问题快速诊断命令**：
```bash
./bos daemon status            # 检查 Daemon 状态
./bos swarm radar              # 检查 Worker 状态
./bos mcp status               # 检查 MCP Server
./bos results list --limit 5   # 查看最近任务结果
cat logs/error.log | tail -50  # 查看最近错误
```

### 8.3 文档维护计划

**文档目录结构**（`docs/`）：

```
docs/
├── 00-overview/           ← 产品概述、快速入门、贡献指南
├── 10-strategy/           ← 演进路线图、运营策略（本文）、产品路线图
├── 20-architecture/       ← 架构设计文档（待扩充）
├── 30-development/        ← 开发者指南（待创建）
├── 40-operations/         ← 运维手册（待创建）
└── 50-api/                ← API 参考（待创建）
```

**文档同步规则**：
- 每个 MINOR 版本升级后，相关文档必须同步更新
- `version.json` 变更必须触发文档版本检查
- AGENTS.md 文件（31 个导航器）是文档体系的核心，变更需经过 RFC 治理

---

## 9. 增长运营

### 9.1 用户增长策略

**当前阶段（2026 Q1-Q2）— 开发者采用**：
- 目标用户：AI 开发者、Agent 框架研究者、企业自动化团队
- 增长杠杆：开源展示（GitHub Stars）、技术博文、CLI 工具易用性提升
- 核心指标：GitHub Star 数、Fork 数、活跃贡献者数

**近期阶段（2026 Q3）— 社区建立**：
- 目标用户：拥有自主 AI 工作流需求的团队
- 增长杠杆：插件生态（M5 Synapse 插件市场）、案例研究发布
- 核心指标：插件安装量、Discord/Slack 社区成员数

**中期阶段（2026 Q4-2027）— 产品化增长**：
- 目标用户：企业级 AI 运营团队
- 增长杠杆：企业版功能（M6）、SaaS 托管选项、合作伙伴集成
- 核心指标：MAU (月活跃用户)、付费转化率、NPS

### 9.2 社区建设

**社区基础设施计划**：

| 平台 | 用途 | 时间节点 |
|------|------|---------|
| GitHub Discussions | 技术问答、RFC 讨论 | 已有 |
| Discord Server | 实时社区互动、公告 | 2026 Q2 建立 |
| 官方博客 / Dev.to | 技术文章、架构解析 | 2026 Q2 启动 |
| YouTube / Bilibili | 演示视频、教程 | 2026 Q3 启动 |
| 开发者大会分享 | AI 峰会、LLM 大会演讲 | 2026 Q4 目标 |

**社区健康指标**：
- Issue 平均关闭时间 < 7 天
- PR 平均 Review 时间 < 3 天
- 新贡献者每月 > 5 人

### 9.3 开源贡献激励

**EU 经济系统扩展为贡献激励**（长期愿景）：
- 高质量 PR 合并 → 贡献者获得 EU 代币奖励
- 插件发布到 Synapse 市场 → 按使用量分成 EU
- 社区 Bug 报告（有效）→ EU 奖励

**贡献者成长路径**：
```
新手贡献者 → 定期贡献者 → 模块维护者 → 核心团队成员
    │              │               │               │
文档/测试修复    Feature PR     AGENTS.md 授权    RFC 提案权
```

**近期具体激励措施**（2026 Q2）：
- 完善 `docs/00-overview/03-contributing.md` 贡献指南
- 建立 `Good First Issue` 标签系统
- 首批 20 名贡献者获得 "B-OS Pioneer" 徽章

### 9.4 生命体征仪表盘设计 (Vital Signs Dashboard)

> **目标**：2026 Q2 Rich TUI 升级（§3.4）的核心交付物。将 B-OS 的"数字生命体"隐喻可视化为可读的生命体征面板，让运营者一眼掌握整体健康状态。实现位置：`bin/bos_cli/commands/dashboard.py`（扩展现有 `./bos dashboard` 命令）。

#### 终端布局设计

```
┌─ 🧠 SharedBrain B-OS Vital Signs ─────────────────────────────────────────┐
│  Identity:  @Prime [ACTIVE]              Epoch: Beta v5.4.1                │
│  EU Balance: ████████░░  843/1000        Nectar: +23 today                 │
├─────────────────────────────────────────────────────────────────────────────┤
│  Active Workers: 3/8   ███░░░░░          Swarm: IDLE                       │
│  Memory: 247 slices                      Knowledge: 58 nodes                │
├─────────────────────────────────────────────────────────────────────────────┤
│  MCP Server:  ● RUNNING :7433            Daemon:  ● RUNNING :7420          │
│  Uptime: 3d 14h 22m                      Health:  ██████████ 100%          │
├─────────────────────────────────────────────────────────────────────────────┤
│  Recent Activity:                                                            │
│  10:29 ✅ task-a3f2 [developer]  → AggregatedReport (47s, +8 nectar)       │
│  10:15 ✅ task-b1e4 [researcher] → 3 workers, quality=0.92 (+12 nectar)    │
│  09:58 ⚠️  task-c0d3 [developer]  → timeout after 120s (eu_consumed=45)    │
│  09:31 ✅ task-d8a1 [architect]  → COMPLEX class, 5 workers (+19 nectar)   │
└─────────────────────────────────────────────────────────────────────────────┘
  [R]efresh  [T]asks  [S]warm  [E]conomy  [L]ogs  [H]ealth-check  [Q]uit
```

#### 指标数据源映射

| 面板区域 | 指标名称 | 数据来源 | 更新频率 |
|---------|---------|---------|:-------:|
| `Identity: @Prime [ACTIVE]` | 主权角色 + 系统状态 | `BOS_DEFAULT_ROLE` 环境变量 + `GET /health` | 每 30s |
| `Epoch: Beta v5.4.1` | 版本 + Epoch 信息 | `version.json` (`version`, `epoch`, `phase`) | 启动时加载 |
| `EU Balance: ████ 843/1000` | EU 余额 / 初始预算 进度条 | `EnergyLedger.get_balance()` → `BOS_ECONOMY_DB` | 每 60s |
| `Nectar: +23 today` | 今日获得 Nectar 总量 | `NectarEngine.daily_total()` → `BOS_ECONOMY_DB` | 每 60s |
| `Active Workers: 3/8` | 活跃 Worker / 最大配额 进度条 | `SwarmLifecycleManager.active_count()` + `BOS_MAX_SANDBOXES` | 每 10s |
| `Swarm: IDLE/BUSY/SWARMING` | 蜂群当前运行状态 | `SwarmLifecycleManager.state` → `GET /api/v1/swarm/status` | 每 10s |
| `Memory: 247 slices` | HoloMemory 记忆片段总数 | `HoloMemory.slice_count()` → `BOS_MEMORY_DB` | 每 120s |
| `Knowledge: 58 nodes` | NKS 知识图谱节点数 | `NKS.node_count()` → FactGraph SQLite | 每 120s |
| `MCP Server: ● RUNNING` | MCP 服务状态（绿/红点） | TCP 端口探针 `nc -z 127.0.0.1 7433` | 每 15s |
| `Daemon: ● RUNNING` | Daemon 服务状态 | `GET http://127.0.0.1:7420/health` | 每 15s |
| `Uptime: 3d 14h 22m` | Daemon 运行时长 | `/health` 端点 `uptime` 字段（秒数换算）| 每 60s |
| `Health: ██████████ 100%` | 综合健康分（通过检查数/总检查数）| `bin/ops/health_check.sh`（§3.5.1）| 每 30s |
| Recent Activity 列表 | 最近 4 条任务执行记录 | `ResultAggregator` 任务历史 → `BOS_TASK_DB` | 每 10s |

#### 实现技术规范

**依赖**：`rich >= 13.0`（已在可选依赖列表中，通过 `pip install rich` 安装）

**核心实现框架**：

```python
# bin/bos_cli/commands/dashboard.py — 核心结构示意
from rich.console import Console
from rich.layout import Layout
from rich.live import Live
from rich.panel import Panel
from rich.progress import BarColumn, Progress, TextColumn
from rich.table import Table

REFRESH_INTERVAL = 5.0  # 秒

def build_layout(metrics: dict) -> Layout:
    layout = Layout()
    layout.split_column(
        Layout(name="header", size=4),   # Identity + EU Balance
        Layout(name="workers", size=3),  # Active Workers + Swarm State
        Layout(name="services", size=3), # MCP + Daemon + Uptime + Health
        Layout(name="activity"),         # Recent Activity（自适应高度）
        Layout(name="footer", size=1),   # 快捷键提示
    )
    return layout

KEY_BINDINGS = {
    "r": "refresh_now",       # 立即强制刷新所有指标
    "t": "show_tasks_panel",  # 展开完整任务历史（分页）
    "s": "show_swarm_panel",  # 展开蜂群 Worker 拓扑图
    "e": "show_economy_panel",# 展开 EU 消耗 ASCII 折线图（24h 趋势）
    "l": "show_logs_panel",   # 展开实时日志尾随（WARN 及以上）
    "h": "run_health_check",  # 立即执行完整 health-check 并显示结果
    "q": "quit_dashboard",    # 退出，回到普通终端
}
```

**颜色语义规范**：

| 颜色 | `rich` 样式 | 使用场景 |
|:----:|------------|---------|
| 🟢 绿 | `bold green` | ACTIVE、RUNNING、PASS、健康值 ≥ 90% |
| 🟡 黄 | `bold yellow` | WARN、EU 余额 < 20%、Worker 占用 > 80% |
| 🔴 红 | `bold red` | FAIL、STOPPED、ERROR、服务不可达 |
| 🔵 蓝 | `bold blue` | INFO、IDLE、等待、中性状态 |
| ⚪ 暗 | `dim` | 时间戳、次要信息、已完成任务 |

---

## 附录

### A. 关键端口汇总

| 端口 | 服务 | 环境变量 |
|------|------|---------|
| 7420 | BOS Daemon HTTP API | `BOS_DAEMON_PORT` |
| 7433 | MCP Server (跨进程 Agent) | `BOS_MCP_PORT` |
| 8080 | 健康检查 / Web Dashboard | `BOS_HEALTH_PORT` |

### B. 关键文件路径速查

```
SOUL.md                              — 系统宪法（必读）
version.json                         — 当前版本信息
nucleus/Z-Core/L2-Law/               — 治理法规
organs/D-Immunity/data/ACT-audit.db  — 审计日志
organs/D-Memory/                     — HoloMemory 实现
organs/D-Economy/                    — EU 账本
organs/D-Execution/                  — 蜂群执行器
bos_daemon/main.py                   — Daemon 入口
bin/bos                              — CLI 主入口
config/templates/.env.template       — 环境变量模板
config/roles/                        — 角色定义目录（原 roles/ 根目录，P9 迁入）
tests/integration/                   — 集成测试
```

### C. SLA 草案（Epoch Beta → Gamma 升级前）

| 场景 | 当前目标（Beta 内部） | 生产目标（Gamma+） |
|------|---------------------|------------------|
| Daemon 月可用率 | > 95% | > 99.5% |
| 任务成功率 | > 85% | > 95% |
| P99 任务延迟 | < 5s (SIMPLE) | < 2s |
| 数据持久化 | 每日备份 | RPO < 1h / RTO < 1h |
| 安全事件响应 | < 24h | < 4h |

---

*本文档依据 `nucleus/Z-Core/L2-Law/` 法规制定，须经 RFC 流程方可修改。*  
*下次审查日期: 2026-06-07 (Q2 里程碑完成后)*
