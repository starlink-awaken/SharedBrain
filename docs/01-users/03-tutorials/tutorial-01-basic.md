---
Type: Tutorial
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-21'
Authority: docs/AGENTS.md
Layer: L2
Summary: Learn essential B-OS CLI commands through hands-on exercises - status, tasks, memory, and more.
Tags:
  - tutorial
  - cli
  - basics
  - beginner
---

## 0. 形式化摘要 ≝

```logic
Document(Tutorial01) :
    Define(Goal)    : 通过实践掌握 B-OS 核心 CLI 命令
    Define(Scope)   : status, task, memory, economy 命令的使用
□ (Tutorial_Complete ↔ User_can_perform_basic_operations_confidently)
```

---

# Tutorial 1: Basic CLI Operations

> **Level**: Beginner  
> **Time**: 10 minutes  
> **Prerequisites**: [Installation](../01-getting-started/01-installation.md), [First Task](../01-getting-started/03-first-task.md)

---

## What You'll Learn

By the end of this tutorial, you'll be able to:

- ✅ Check system health and status
- ✅ Submit and monitor tasks
- ✅ Query memory for past results
- ✅ Check your EU balance
- ✅ Use help effectively

---

## Before You Start

Make sure:
```bash
# 1. Virtual environment is active
source .venv/bin/activate

# 2. Daemon is running
bos health
# Should show: ✓ Daemon healthy

# 3. You have EU balance
bos economy balance
# Should show: Balance: 1000+ EU
```

---

## Exercise 1: System Status

### Check Health

```bash
# Quick health check
bos health
```

**Expected Output**:
```
✓ CLI available
✓ Configuration valid
✓ Data directories exist
✓ Dependencies satisfied
✓ Daemon healthy at http://127.0.0.1:7420
```

### View System Status

```bash
# Comprehensive status
bos status
```

**What to Look For**:
- Daemon uptime
- Active workers
- Pending tasks
- System load

### Check Version

```bash
# B-OS version
bos --version

# Full version info
bos version --verbose
```

---

## Exercise 2: Task Management

### Submit Different Task Types

```bash
# Shell command task
bos task submit --intent "echo Hello from B-OS"

# Python task
bos task submit --intent "python: print(2 + 2)"

# System info task
bos task submit --intent "pwd && ls -la"
```

**Save each Task ID!** You'll need them later.

### List All Tasks

```bash
# Recent tasks
bos task list

# Limit results
bos task list --limit 5

# Different formats
bos task list --format json
bos task list --format table
```

### Check Task Status

```bash
# Replace with your Task ID
bos task status task_abc123xyz

# Watch in real-time
watch bos task status task_abc123xyz
```

### Understanding Task States

| State | Meaning | What to Do |
|-------|---------|------------|
| `PENDING` | Waiting | Wait... |
| `ASSIGNED` | Has worker | Wait... |
| `RUNNING` | Executing | Wait... |
| `COMPLETED` | Done | View result |
| `FAILED` | Error | Check logs |

---

## Exercise 3: Memory Operations

### Query Knowledge Graph

```bash
# Search for anything
bos memory query "Hello"

# Search for specific terms
bos memory query "python"
bos memory query "2 + 2"
```

**Expected**: Should show results from tasks you just ran.

### List Memories

```bash
# Recent memories
bos memory list

# With limit
bos memory list --limit 10
```

### Advanced Queries

```bash
# Fuzzy search
bos memory query "hell*"  # Matches "Hello", "hell", etc.

# Multi-term search
bos memory query "python print"

# Date range (if supported)
bos memory list --since "2026-03-21"
```

---

## Exercise 4: Economy (EU)

### Check Balance

```bash
# Current balance
bos economy balance
```

### View Transaction History

```bash
# Recent transactions
bos economy transactions

# Last 10
bos economy transactions --limit 10
```

### Understanding EU Flow

```mermaid
flowchart LR
    Submit[Submit Task] --> Reserve[Reserve EU]
    Reserve --> Execute[Execute]
    Execute --> Success{Success?}
    Success -->|Yes| Earn[Earn EU]
    Success -->|No| Refund[Refund EU]
```

---

## Exercise 5: Getting Help

### CLI Help

```bash
# Main help
bos --help

# Command help
bos task --help
bos memory --help
bos economy --help

# Subcommand help
bos task submit --help
bos memory query --help
```

### Documentation

```bash
# Open docs (if supported)
bos docs

# Or visit:
# https://github.com/starlink-awaken/SharedBrain/tree/main/docs
```

---

## Practice Exercises

### Exercise A: Task Chain

Submit 3 tasks and monitor them:

```bash
# Task 1: Create data
TASK1=$(bos task submit --intent "echo 'data: 123' > /tmp/test.txt" | grep "Task ID" | awk '{print $3}')
echo "Task 1: $TASK1"

# Task 2: Process data
TASK2=$(bos task submit --intent "cat /tmp/test.txt | wc -c" | grep "Task ID" | awk '{print $3}')
echo "Task 2: $TASK2"

# Task 3: Clean up
TASK3=$(bos task submit --intent "rm /tmp/test.txt" | grep "Task ID" | awk '{print $3}')
echo "Task 3: $TASK3"

# Check all statuses
bos task status $TASK1
bos task status $TASK2
bos task status $TASK3
```

### Exercise B: Memory Search

1. Submit a unique task:
```bash
bos task submit --intent "echo 'UNIQUE_TEST_STRING_12345'"
```

2. Query for it:
```bash
bos memory query "UNIQUE_TEST_STRING"
```

3. Verify it appears in results.

### Exercise C: EU Tracking

1. Note your starting balance:
```bash
bos economy balance
```

2. Submit 5 tasks.

3. Check new balance:
```bash
bos economy balance
```

4. Calculate EU spent per task.

---

## Common Commands Cheat Sheet

```bash
# System
bos health                 # Quick health check
bos status                 # Detailed status
bos --version              # Version info

# Tasks
bos task submit --intent "..."    # Submit task
bos task list                    # List tasks
bos task status <id>             # Check status

# Memory
bos memory query "..."           # Search memory
bos memory list                  # List memories

# Economy
bos economy balance              # Check EU
bos economy transactions         # View history

# Help
bos --help                       # Main help
bos <command> --help            # Command help
```

---

## Troubleshooting

### "Command not found"

```bash
# Ensure venv is active
source .venv/bin/activate

# Check bos is in PATH
which bos
```

### "Daemon not responding"

```bash
# Start daemon
bos daemon start

# Or restart
bos daemon restart
```

### "No results in memory"

- Wait a moment after task completion
- Try broader search terms
- Check `bos memory list` first

---

## Quiz

Test your knowledge:

1. **Q**: How do you check if the daemon is running?  
   **A**: `bos health`

2. **Q**: What's the command to submit a task?  
   **A**: `bos task submit --intent "..."`

3. **Q**: How do you search past results?  
   **A**: `bos memory query "term"`

4. **Q**: Where do you check your EU balance?  
   **A**: `bos economy balance`

5. **Q**: How do you get help on a specific command?  
   **A**: `bos <command> --help`

---

## Next Steps

Congratulations! You now know the essential B-OS CLI commands.

Continue learning:

- **[Tutorial 2: Using Swarm](tutorial-02-swarm.md)** - Distributed execution
- **[CLI Guide](../03-guides/cli-guide.md)** - Complete command reference
- **[User Manual](../02-user-manual/user-manual.md)** - All features

---

*Last Updated: 2026-03-21*  
*Previous: [First Task](../01-getting-started/03-first-task.md)*  
*Next: [Tutorial 2: Using Swarm](tutorial-02-swarm.md)*
