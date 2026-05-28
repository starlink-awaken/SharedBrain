---
Type: LeafNavigator
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-21'
Authority: docs/AGENTS.md
Layer: L1
Domain: docs/01-users/01-getting-started
Summary: Step-by-step tutorial for running your first task in SharedBrain B-OS, from starting the daemon to retrieving results.
Tags:
  - tutorial
  - first-task
  - getting-started
  - daemon
  - task
---

## 0. 形式化摘要 ≝

```logic
Document(FirstTaskTutorial) :
    Define(Goal)    : 引导用户完成首次成功的 B-OS 任务执行
    Define(Scope)   : 启动 daemon、提交任务、监控状态、查看结果
□ (First_Success ↔ Daemon_started ∧ Task_submitted ∧ Result_retrieved)
Constraint: "[!!] All commands verified on clean installation"
```

## 🤖 AI Semantic Context

> **AI 指引**: 用户说"运行第一个任务"或"Hello World"时使用本页。
>
> **使用时机**:
> 1. 完成安装后的第一步
> 2. 验证系统是否正常工作
> 3. 学习基本工作流程
>
> **禁止行为**:
> - 不要跳过 daemon 启动步骤
> - 不要使用复杂意图作为首个示例

---

# Your First Task

> **Prerequisites**: [Installation completed](01-installation.md)  
> **Time Required**: 5 minutes  
> **Difficulty**: Beginner

## Overview

In this tutorial, you'll:
1. Bootstrap the workspace with `init` + `doctor`
2. Start the B-OS daemon
3. Submit a simple task and capture the task ID
4. Check `task list`, `task status`, `results show`, and `pulse`
5. Use the approval surface only if the CLI asks for it

```mermaid
flowchart LR
    A[Init + Doctor] --> B[Start Daemon]
    B --> C[Submit Task]
    C --> D[Task List / Status / Pulse]
    D --> E[Approval if Prompted]
    E --> F[Explore Memory]
```

---

## Step 1: Bootstrap and start the daemon

Start with the offline-safe setup commands, then cross into the daemon-backed task path.

```bash
bin/bos init
bin/bos doctor
bin/bos health
```

The B-OS daemon manages task orchestration, approvals, and live observability.

### Start the daemon

```bash
bin/bos daemon start
bin/bos health
```

> 💡 **Tip**: `bin/bos daemon start` launches the daemon process and returns. Logs are written to
> `analysis/logs/bos_daemon.log`, and `bin/bos health` confirms reachability.

---

## Step 2: Submit Your First Task

Use the same terminal or open a new one with the same virtual environment activated.

### Simple Echo Task

```bash
# Submit a simple task and skip the confirmation prompt
bin/bos task submit --intent "echo Hello, SharedBrain!" --yes
```

Expected result: the CLI accepts the intent and returns a `Task ID` you will reuse below.

> 📝 **Note**: Omit `--yes` if you want the interactive confirmation prompt. `--headless`
> exists for daemon-free execution, but this tutorial follows the canonical daemon-backed path.

### Understanding the Command

```bash
bin/bos task submit \
  --intent "echo Hello, SharedBrain!" \
  --yes
```

- `bin/bos task submit` - The CLI command
- `--intent` - What you want to accomplish
- `"echo Hello, SharedBrain!"` - A simple shell command
- `--yes` - Skip the confirmation prompt for copy/paste onboarding

---

## Step 3: Monitor Task Status

### Check Task Status

```bash
# Replace <task_id> with your actual Task ID
bin/bos task status <task_id>
```

You'll see the task progress through these states:

| Status | Meaning | Action |
|--------|---------|--------|
| `PENDING` | Task queued | Wait... |
| `ASSIGNED` | Worker assigned | Wait... |
| `RUNNING` | Executing | Wait... |
| `COMPLETED` | Done! | View results |
| `FAILED` | Error occurred | Check logs |

### List All Tasks

```bash
# See all recent tasks
bin/bos task list
```

---

## Step 4: Observe the run with pulse

### View task output

Once status shows `COMPLETED`:

```bash
# Re-check the latest task details
bin/bos task status <task_id>

# Show the final aggregated result payload
bin/bos results show <task_id>
```

### Inspect the live pulse stream

```bash
# Recent events
bin/bos pulse --limit 20

# Live follow mode
bin/bos pulse --follow
```

---

## Step 5: Handle approval only if prompted

If `bin/bos task submit` or `bin/bos task status <task_id>` reports `approval required`, stay on the
dedicated approval journey instead of retrying the task blindly. This is the canonical
task → approval handoff for the runtime core path:

```bash
bin/bos approval guide
bin/bos approval doctor
bin/bos approval pending --limit 10
bin/bos approval show <proposal_id>
bin/bos approval submit <proposal_id> --approver you --reason "looks good"
```

`bin/bos approval guide` explains the control-plane path, and `bin/bos approval doctor` tells you the
next safe review command before you inspect or submit a decision.

---

## Step 6: Explore Memory

B-OS automatically stores task results in its knowledge graph.

### Query Memory

```bash
# Search for your task in memory
bin/bos memory query "Hello SharedBrain"
```

You should see your task result indexed and available for future queries.

---

## Try More Examples

Now that you've completed your first task, try these:

### Python Calculation

```bash
bos task submit --intent "python: calculate 2 + 2"
```

### File Operations

```bash
bos task submit --intent "create a file test.txt with content 'Hello World'"
```

### System Information

```bash
bos task submit --intent "show current directory and list files"
```

### Chain Multiple Commands

```bash
bos task submit --intent "echo Step 1 && echo Step 2 && echo Step 3"
```

---

## Understanding the Workflow

```mermaid
sequenceDiagram
    participant User
    participant CLI
    participant Daemon
    participant Worker
    participant Memory

    User->>CLI: bos task submit
    CLI->>Daemon: POST /tasks
    Daemon->>Worker: Assign task
    Worker->>Worker: Execute
    Worker->>Daemon: Return result
    Daemon->>Memory: Store result
    Daemon->>CLI: Task completed
    CLI->>User: Show output
```

---

## Common Issues

### "Daemon not responding"

**Problem**: Commands fail with connection error

**Solution**:
```bash
# Check if daemon is running
bos health

# If not running, start it
bos daemon start
```

### "Task stuck in PENDING"

**Problem**: Task never progresses

**Solution**:
```bash
# Re-check task and pulse state
bos task list
bos pulse --limit 20

# Restart daemon if needed
bos daemon restart
```

### "Permission denied"

**Problem**: Cannot create files or execute commands

**Solution**:
```bash
# Check you're in the correct directory
pwd

# Verify virtual environment is active
which python  # Should show .venv path
```

---

## Next Steps

Congratulations! You've successfully run your first B-OS task. 🎉

Now explore:

1. **[CLI Guide](../03-guides/cli-guide.md)** - Learn all available commands
2. **Tutorial 2: Using Swarm** - Distributed task execution
3. **[User Manual](../02-user-manual/user-manual.md)** - Comprehensive feature guide
4. **[Core Concepts](../02-core-concepts/key-concepts.md)** - Understand B-OS architecture

---

## Quick Reference Card

```bash
# Essential commands you'll use often:

# Start/stop daemon
bos daemon start
bos daemon stop
bos daemon restart

# Submit tasks
bos task submit --intent "your command here" --yes

# Check status
bos task status <task-id>
bos task list

# Approval workflow (when prompted)
bos approval pending --limit 10
bos approval show <proposal-id>

# Query results
bos memory query "search term"

# Get help
bos --help
bos <command> --help
```

---

## Summary

| Step | Command | Purpose |
|------|---------|---------|
| 1 | `bos init` + `bos doctor` | Prepare the workspace |
| 2 | `bos daemon start` | Start the daemon-backed workflow |
| 3 | `bos task submit --intent "..." --yes` | Submit work |
| 4 | `bos task list` + `bos task status <id>` | Monitor progress |
| 5 | `bos pulse --follow` | Observe live system activity |
| 6 | `bos approval ...` (if prompted) | Complete approval-required flows |

---

*Last Updated: 2026-03-21*  
*Previous: [Installation](01-installation.md)*  
*Next: [CLI Guide](../03-guides/cli-guide.md)*

## 🗺️ 位置与职责

本页是首任务 tutorial，负责把 `submit -> list/status -> results/pulse` 跑通。  
它比 quickstart 更详细，但仍只覆盖 first-success，不承担完整命令参考职责。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|---|---|---|
| `docs/01-users/01-getting-started/03-first-task.md` | 首任务 tutorial | 已完成安装、准备跑第一个任务时 |
| `docs/01-users/01-getting-started/02-quick-start.md` | 更短 quickstart | 只想看最短路径时 |
| `docs/01-users/03-guides/cli-guide.md` | CLI 命令真值 | 需要更完整 task/results 语义时 |

## ✍️ 操作规范

- 示例命令必须能直接复制
- 占位 task id 统一使用 `<task_id>`
- 结果查看路径统一写成 `bos results show <task_id>`

## 🔗 依赖关系

- 依赖于：`bin/bos_cli/task_cmd.py`、`bin/bos_cli/main.py`、`docs/01-users/03-guides/cli-guide.md`
- 被依赖于：新用户 onboarding、公共 docs 质量门

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/01-users/01-getting-started/03-first-task.md
python3 -m pytest tests/unit/test_public_docs_quality.py -q --override-ini="addopts=" --tb=no
```

## 📚 文档位置

- quickstart：`02-quick-start.md`
- CLI Guide：`../03-guides/cli-guide.md`
- 用户入口：`../README.md`

## 🔄 如何更新本文件

- 当首任务命令链变化时同步 Overview、步骤和 Quick Reference Card
- 修改后重新运行本页验证命令
