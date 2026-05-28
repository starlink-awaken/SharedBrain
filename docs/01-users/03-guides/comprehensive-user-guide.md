---
Type: Guide
Status: ACTIVE
Decision: architecture-semantic-layer-contract-v1
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-05-14'
Authority: docs/AGENTS.md
Layer: L1
Summary: 面向日常实操的 SharedBrain B-OS 中文用户手册，覆盖上手、日常运维、排障与安全边界。
Tags:
  - user-guide
  - onboarding
  - operations
  - troubleshooting
  - bos
---

# SharedBrain B-OS 综合用户指南（中文版）

> 本文是“可落地操作”的用户手册。若与零散历史文档冲突，以当前规范文档为准：  
> [CLI Guide](./cli-guide.md) · [Installation](../01-getting-started/01-installation.md) · [Quick Start](../01-getting-started/02-quick-start.md) · [First Task](../01-getting-started/03-first-task.md)
>
> 当前产品真相：SharedBrain 是 **trusted runtime control plane / operator home**。默认路径先走
> runtime core（`init -> doctor -> daemon start -> task/results/pulse`），MCP / plugin /
> federation 等增长面只在明确需要时显式进入。
> 也就是说，日常默认路径先跑 runtime core；`growth surfaces` 只在 runtime core 稳定后按需展开。

## 目录

1. [阅读入口与学习路径](#阅读入口与学习路径)
2. [上手前准备（Prerequisites）](#上手前准备prerequisites)
3. [安装与初始化（Installation + Init）](#安装与初始化installation--init)
4. [Daemon 生命周期管理](#daemon-生命周期管理)
5. [第一次任务路径（First Task Path）](#第一次任务路径first-task-path)
6. [日常操作速查（含 CLI 示例）](#日常操作速查含-cli-示例)
7. [运行模式：离线可用 vs 必须 Daemon](#运行模式离线可用-vs-必须-daemon)
8. [常见故障与恢复步骤](#常见故障与恢复步骤)
9. [最佳实践与安全边界](#最佳实践与安全边界)

## 阅读入口与学习路径

建议按以下顺序阅读并实操：

1. [安装指南](../01-getting-started/01-installation.md)
2. [快速开始](../01-getting-started/02-quick-start.md)
3. [首个任务教程](../01-getting-started/03-first-task.md)
4. [CLI 命令总览](./cli-guide.md)
5. [用户手册](../02-user-manual/user-manual.md)
6. [常见问题 FAQ](../04-faq/faq.md)

## 上手前准备（Prerequisites）

在本机完成以下前置条件：

- Python 3.13+
- Git 2.30+
- 已克隆仓库并进入项目根目录
- 建议使用虚拟环境（`.venv`）

```bash
cd /path/to/SharedBrain
python3.13 -m venv .venv
source .venv/bin/activate
python --version
git --version
```

## 安装与初始化（Installation + Init）

完整安装步骤见 [Installation](../01-getting-started/01-installation.md)。最短可用路径：

```bash
pip install -r requirements.txt
# 或开发模式
pip install -e .
```

初始化工作区（首次推荐）：

```bash
bos init
bos doctor
```

> 如果你的 `bos` 不在 PATH，可直接用 `bin/bos`（例如 `bin/bos init`）。
>
> `bos init`、`bos doctor`、`bos status`、`bos health`、`bos task list`、`bos memory query`
> 可离线运行；从 `bos daemon start` 开始进入 daemon-backed 流程。

## Daemon 生命周期管理

部分命令依赖 Daemon（默认地址 `http://127.0.0.1:7420`）。

```bash
# 启动
bos daemon start

# 查看状态
bos daemon status
bos health

# 停止 / 重启
bos daemon stop
bos daemon restart
```

建议启动后先做健康检查：

```bash
bos status
bos health
```

## 第一次任务路径（First Task Path）

参考 [First Task](../01-getting-started/03-first-task.md)，推荐最短路径：

```bash
# 1) 初始化并自检（离线可用）
bos init
bos doctor

# 2) 启动 daemon
bos daemon start

# 3) 提交任务
bos task submit --intent "echo Hello, SharedBrain!" --yes

# 4) 查看单任务状态（替换 task_id）
bos task status task_xxx

# 5) 查看结果
bos results show <task_id>

# 6) 观察实时 pulse
bos pulse --follow
```

`bos task list`、`bos memory query`、`bos approval *` 等都属于 runtime core 周边的 follow-up
surface；先跑通上面这条 daemon-backed first-success 主链，再扩展到其他能力。

若命令返回 `approval required`，转到审批面：

```bash
bos approval guide
bos approval doctor
bos approval pending --limit 10
bos approval show <proposal_id>
bos approval submit <proposal_id> --approver you --reason "looks good"
```

## 日常操作速查（含 CLI 示例）

以下命令面向日常巡检与操作：

### 1) 状态 / 健康

```bash
bos status
bos health
```

### 2) 任务提交 / 列表 / 状态

```bash
bos task submit --intent "Refactor router error handling" --yes
bos task list
bos task status task_b8e3a1f2
```

### 3) 记忆查询

```bash
bos knowledge guide --goal find-facts
bos knowledge doctor --goal find-facts
bos memory query "D-Execution" --depth 2
```

### 4) Pulse / Monitor

```bash
# 推荐：新流程使用 pulse
bos pulse --limit 20
bos pulse --follow

# 兼容：monitor 是 pulse --follow 的别名
bos monitor
```

### 5) Approval / 审批

```bash
bos approval guide
bos approval doctor
bos approval pending --limit 10
bos approval show <proposal_id>
bos approval submit <proposal_id> --approver you --reason "looks good"
```

### 6) 条件能力：Swarm Radar / Nodes

```bash
bos swarm radar
bos swarm nodes
```

### 7) 条件能力：call 基础用法（直接 BOS-URI）

```bash
# 查询经济账本余额
bos call bos://economy/ledger/balance

# 查询 FactGraph（带 payload）
bos call bos://memory/fact_graph/query \
  --payload '{"entity":"D-Execution","depth":2}'
```

## 运行模式：离线可用 vs 必须 Daemon

| 命令 | 离线可用 | 需要 Daemon |
|---|---|---|
| `bos status` | ✅ | ❌ |
| `bos health` | ✅（本地可做基础检查） | ❌ |
| `bos init` | ✅ | ❌ |
| `bos task list` | ✅ | ❌ |
| `bos memory query` | ✅ | ❌ |
| `bos task submit` | ❌ | ✅ |
| `bos task status` | ❌ | ✅ |
| `bos approval pending/show/submit` | ❌ | ✅ |
| `bos swarm radar` | ❌ | ✅ |
| `bos swarm nodes` | ❌ | ✅ |
| `bos call` | ❌ | ✅ |

> 详细边界请以 [CLI Guide - Command Availability Matrix](./cli-guide.md#command-availability-matrix) 为准。
>
> 其中 `swarm`、`call`、MCP / plugin / federation 等都不属于 newcomer 默认 first-success；
> 它们是进入 runtime core 之后才按需展开的能力面。

## 常见故障与恢复步骤

### 1) Daemon 启动失败 / 端口占用

现象：`bos daemon start` 卡住或报错（如端口冲突）。

```bash
bos doctor
lsof -i :7420
# 用实际 PID 替换
kill <PID>
bos daemon start
bos health
```

### 2) 提示 Daemon 未运行（提交任务失败）

现象：`bos task submit` 报连接错误。

```bash
bos health
bos daemon start
bos task submit --intent "echo daemon check"
```

### 3) 首次安装后 import 错误

现象：`ModuleNotFoundError`。

```bash
source .venv/bin/activate
pip install -e .
pip install -r requirements/core.txt
bos doctor
```

### 4) 命令可用但结果异常

优先做最小诊断链路：

```bash
bos status
bos health
bos pulse --limit 20
bos task list
```

若仍异常，转到 [FAQ](../04-faq/faq.md) 或提交 issue。

## 最佳实践与安全边界

1. **先认准 operator home 主链**：优先使用 [CLI Guide](./cli-guide.md) 与 [Getting Started](../01-getting-started/02-quick-start.md)，先跑通 `init -> doctor -> daemon start -> task/results/pulse`。  
2. **避免历史/实验文档过度假设**：看到 `archive`、`legacy`、实验命令时，先在 CLI Guide 复核。  
3. **先健康检查再执行重任务**：执行前跑 `bos health` / `bos doctor`。  
4. **先小任务验证，再放大规模**：先提交小意图，确认链路稳定后再批量提交。  
5. **增长面按需进入**：MCP / plugin / federation / `bos call` 只在确认 runtime core 已稳定后再进入。  
6. **问题排查遵循“先观测后操作”**：先看 `status/health/pulse`，再做 `restart/kill`。

---

## 相关文档（Canonical）

- CLI 命令参考：[`./cli-guide.md`](./cli-guide.md)
- 安装：[`../01-getting-started/01-installation.md`](../01-getting-started/01-installation.md)
- 快速开始：[`../01-getting-started/02-quick-start.md`](../01-getting-started/02-quick-start.md)
- 第一个任务：[`../01-getting-started/03-first-task.md`](../01-getting-started/03-first-task.md)
- 用户手册：[`../02-user-manual/user-manual.md`](../02-user-manual/user-manual.md)
- FAQ：[`../04-faq/faq.md`](../04-faq/faq.md)
