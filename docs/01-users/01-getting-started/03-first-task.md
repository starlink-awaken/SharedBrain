---
Type: Tutorial
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-21'
Authority: docs/AGENTS.md
Layer: L1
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
1. Start the B-OS daemon
2. Submit a simple echo task
3. Monitor task execution
4. View the results

```mermaid
flowchart LR
    A[Start Daemon] --> B[Submit Task]
    B --> C[Monitor Status]
    C --> D[View Results]
    D --> E[Explore Memory]
```

---

## Step 1: Start the Daemon

The B-OS daemon is the brain of the system. It manages tasks, memory, and coordination.

### Check Current Status

```bash
# Check if daemon is already running
bos health
```

If you see:
```
✓ Daemon healthy at http://127.0.0.1:7420
```
Skip to Step 2.

If you see:
```
⚠ Daemon not running
```
Continue below.

### Start the Daemon

```bash
# Start daemon in foreground (good for first time)
bos daemon start

# You should see:
# [INFO] Starting B-OS daemon...
# [INFO] API server listening on :7420
# [INFO] Health server listening on :8080
```

> 💡 **Tip**: Keep this terminal open. The daemon needs to run continuously.

### Alternative: Background Mode

In a new terminal:

```bash
# Start daemon in background
bos daemon start --detach

# Check status
bos health
```

---

## Step 2: Submit Your First Task

Open a **new terminal** (keep daemon running in the first one).

### Simple Echo Task

```bash
# Submit a simple echo task
bos task submit --intent "echo Hello, SharedBrain!"
```

Expected output:
```
✓ Task submitted successfully
Task ID: task_abc123xyz
Status: PENDING

View task: bos task status task_abc123xyz
```

> 📝 **Note**: The `Task ID` is important. Save it for the next steps.

### Understanding the Command

```bash
bos task submit \
  --intent "echo Hello, SharedBrain!"  # The task description
```

- `bos task submit` - The CLI command
- `--intent` - What you want to accomplish
- `"echo Hello, SharedBrain!"` - A simple shell command

---

## Step 3: Monitor Task Status

### Check Task Status

```bash
# Replace task_abc123xyz with your actual Task ID
bos task status task_abc123xyz
```

You'll see the task progress through these states:

| Status | Meaning | Action |
|--------|---------|--------|
| `PENDING` | Task queued | Wait... |
| `ASSIGNED` | Worker assigned | Wait... |
| `RUNNING` | Executing | Wait... |
| `COMPLETED` | Done! | View results |
| `FAILED` | Error occurred | Check logs |

### Watch Task Progress

```bash
# Watch status in real-time (refreshes every 2 seconds)
watch bos task status task_abc123xyz

# Press Ctrl+C to stop watching
```

### List All Tasks

```bash
# See all recent tasks
bos task list

# Limit to last 5 tasks
bos task list --limit 5
```

---

## Step 4: View Results

### Get Task Output

Once status shows `COMPLETED`:

```bash
# View task details and output
bos task status task_abc123xyz
```

Expected output:
```
Task: task_abc123xyz
Status: COMPLETED
Created: 2026-03-21 10:30:00
Completed: 2026-03-21 10:30:05
Duration: 5s

Output:
Hello, SharedBrain!
```

### View System Logs (Optional)

```bash
# View daemon logs
bos logs --tail 50

# Follow logs in real-time
bos logs --follow
```

---

## Step 5: Explore Memory

B-OS automatically stores task results in its knowledge graph.

### Query Memory

```bash
# Search for your task in memory
bos memory query "Hello SharedBrain"

# Or list recent memories
bos memory list --limit 10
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
# Check daemon logs
bos logs --tail 20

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
2. **[Tutorial 2: Using Swarm](../03-docs/archive/root_cleanup_20260428/tutorials/tutorial-02-swarm.md)** - Distributed task execution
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
bos task submit --intent "your command here"

# Check status
bos task status <task-id>
bos task list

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
| 1 | `bos daemon start` | Start the system |
| 2 | `bos task submit --intent "..."` | Submit work |
| 3 | `bos task status <id>` | Monitor progress |
| 4 | View output | Get results |
| 5 | `bos memory query` | Explore knowledge |

---

*Last Updated: 2026-03-21*  
*Previous: [Installation](01-installation.md)*  
*Next: [CLI Guide](../03-guides/cli-guide.md)*
