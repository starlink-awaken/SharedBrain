# Video Script: CLI Deep Dive

**Duration:** 15 minutes  
**Level:** Beginner to Intermediate  
**Target Audience:** Users wanting to master the CLI

---

## Scene 1: Introduction (0:00 - 0:45)

### Visual
- Title: "Mastering the B-OS CLI"
- Quick montage of CLI commands

### Script
"Welcome back to SharedBrain B-OS! In our getting started video, you learned the basics. Today, we're going deep into the CLI - the command line interface that gives you complete control over the system.

By the end of this video, you'll know every major command and how to chain them together for powerful workflows."

---

## Scene 2: CLI Structure (0:45 - 2:00)

### Visual
- Terminal showing command tree
- Animated command hierarchy

### Script
"The B-OS CLI follows a hierarchical structure. Let's explore:"

```bash
# Show top-level commands
./bin/bos --help
```

"See these categories?
- System commands - Status, health, monitoring
- Task commands - Submit, manage tasks
- Memory commands - Store, retrieve data
- Governance commands - Roles, policies

Each category has subcommands. Let's explore them one by one."

---

## Scene 3: System Commands (2:00 - 4:00)

### Visual
- Terminal with system commands
- Split screen showing output

### Script
"First, system commands. These are your day-to-day diagnostics:"

```bash
# System status
./bin/bos status

# Health check with details
./bin/bos health --detailed

# Watch system pulse in real-time
./bin/bos pulse --watch

# Get specific metrics
./bin/bos metrics --format json
```

"The pulse command is particularly useful. It's like taking the system's heartbeat. Use `--watch` to monitor continuously."

---

## Scene 4: Task Management (4:00 - 6:30)

### Visual
- Terminal showing task lifecycle
- Task status transitions

### Script
"Tasks are the core of B-OS execution. Let's see the full task lifecycle:"

```bash
# Submit a task
./bin/bos task submit --type analysis --payload '{"query": "sales data"}'
# Returns: task-id-123

# Check task status
./bin/bos task status task-id-123

# List all active tasks
./bin/bos task list --status active

# Cancel a task if needed
./bin/bos task cancel task-id-123

# Get task logs
./bin/bos task logs task-id-123 --tail 50
```

"Pro tip: You can pipe task IDs for automation:"

```bash
# Submit and monitor
TASK_ID=$(./bin/bos task submit --type analysis --payload '{}')
./bin/bos task status $TASK_ID
```

---

## Scene 5: Memory Operations (6:30 - 9:00)

### Visual
- Terminal with memory commands
- Visual representation of key-value store

### Script
"B-OS provides a distributed memory system. Here's how to use it:"

```bash
# Store a value
./bin/bos memory store config.theme "dark"

# Retrieve it
./bin/bos memory get config.theme

# Store complex JSON
./bin/bos memory store user.preferences '{"theme": "dark", "lang": "zh"}'

# Search memory
./bin/bos memory search "config"

# List all keys with prefix
./bin/bos memory list --prefix config.

# Delete a key
./bin/bos memory delete config.theme

# Check if key exists
./bin/bos memory exists config.theme
```

"The memory system supports TTL (time-to-live):"

```bash
# Auto-expire after 1 hour
./bin/bos memory store temp.data "value" --ttl 3600
```

---

## Scene 6: Advanced Features (9:00 - 11:30)

### Visual
- Terminal with advanced commands
- Split screen with multiple terminals

### Script
"Now let's explore some advanced features:"

```bash
# AI Assistant
./bin/bos assistant "What's the system status?"

# Self-healing
./bin/bos heal run --dry-run
./bin/bos heal run

# XAI - Explain AI decisions
./bin/bos xai explain decision-id-123

# Governance
./bin/bos role list
./bin/bos policy check deployment.production
```

"Batch operations are powerful:"

```bash
# Process multiple items
for i in {1..10}; do
    ./bin/bos task submit --type process --payload "{\"id\": $i}"
done
```

---

## Scene 7: Real-World Workflow (11:30 - 13:30)

### Visual
- Terminal showing complete workflow
- Side panel with explanations

### Script
"Let's put it all together in a real-world workflow - deploying a new feature:"

```bash
#!/bin/bash
# Deployment workflow

echo "🔍 Pre-deployment checks"
./bin/bos health
./bin/bos policy check deployment.production

echo "📦 Submitting deployment task"
TASK_ID=$(./bin/bos task submit \
    --type deployment \
    --payload '{"version": "2.0.0"}')

echo "⏳ Waiting for deployment..."
while true; do
    STATUS=$(./bin/bos task status $TASK_ID --format json | jq -r '.status')
    if [ "$STATUS" = "completed" ]; then
        echo "✅ Deployment successful!"
        break
    elif [ "$STATUS" = "failed" ]; then
        echo "❌ Deployment failed"
        ./bin/bos task logs $TASK_ID
        exit 1
    fi
    sleep 5
done

echo "🧪 Running post-deployment tests"
./bin/bos task submit --type test --payload '{"suite": "smoke"}'
```

---

## Scene 8: Tips and Tricks (13:30 - 14:30)

### Visual
- Terminal with tips
- Animated highlights

### Script
"Here are some pro tips:"

```bash
# 1. Use JSON output for scripting
./bin/bos status --format json | jq '.version'

# 2. Tab completion
source <(./bin/bos completion bash)

# 3. Aliases for common commands
alias bos='./bin/bos'
alias bos-status='bos status'
alias bos-pulse='bos pulse --limit 10'

# 4. Filter output
./bin/bos task list | grep failed

# 5. Logging levels
./bin/bos --verbose status    # Debug
./bin/bos --quiet status      # Errors only
```

---

## Scene 9: Summary (14:30 - 15:00)

### Visual
- Command cheat sheet
- Links to documentation

### Script
"Let's recap what we covered:

✅ System commands - Monitor health and status
✅ Task management - Full task lifecycle
✅ Memory operations - Store and retrieve data
✅ Advanced features - AI, healing, XAI
✅ Real-world workflows - Putting it together

Remember:
- Use `--help` for any command
- Check the cheat sheet in docs/
- Practice makes perfect!

Thanks for watching! Next up: Building your first plugin."

---

## Production Notes

### Key Commands to Demonstrate
1. `./bin/bos --help`
2. `./bin/bos status`
3. `./bin/bos pulse --watch`
4. `./bin/bos task submit/list/cancel`
5. `./bin/bos memory store/get/search`
6. `./bin/bos assistant`
7. `./bin/bos heal run`

### Common Mistakes to Address
- Forgetting `--format json` for scripting
- Not checking task status after submission
- Ignoring error messages

### Resources Shown
- CLI Cheat Sheet: docs/50-reference/cheat-sheets/cli-commands.md
- Full Guide: docs/01-users/03-guides/cli-guide.md
