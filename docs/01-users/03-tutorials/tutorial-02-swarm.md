---
Type: Tutorial
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-21'
Authority: docs/AGENTS.md
Layer: L2
Summary: Learn distributed task execution with B-OS Swarm - submit tasks to multiple workers and coordinate parallel execution.
Tags:
  - tutorial
  - swarm
  - distributed
  - parallel
  - intermediate
---

## 0. 形式化摘要 ≝

```logic
Document(Tutorial02) :
    Define(Goal)    : 掌握 B-OS Swarm 分布式任务执行
    Define(Scope)   : Swarm 概念、并行任务提交、结果聚合
□ (Tutorial_Complete ↔ User_can_execute_parallel_tasks)
```

---

# Tutorial 2: Using Swarm

> **Level**: Intermediate  
> **Time**: 15 minutes  
> **Prerequisites**: [Tutorial 1: Basic CLI](tutorial-01-basic.md)

---

## What You'll Learn

By the end of this tutorial, you'll be able to:

- ✅ Understand Swarm concepts
- ✅ Submit tasks to multiple workers
- ✅ Execute tasks in parallel
- ✅ Aggregate results from distributed workers
- ✅ Monitor Swarm health

---

## What is a Swarm?

A **Swarm** is a coordinated group of workers that can execute tasks in parallel.

```mermaid
flowchart TB
    subgraph "Swarm"
        W1[Worker 1]
        W2[Worker 2]
        W3[Worker 3]
        W4[Worker 4]
    end
    
    Task[Your Task] --> Swarm
    Swarm --> W1
    Swarm --> W2
    Swarm --> W3
    Swarm --> W4
    
    W1 --> Result[Combined Results]
    W2 --> Result
    W3 --> Result
    W4 --> Result
```

**Benefits**:
- ⚡ **Faster execution** - Tasks run in parallel
- 🔄 **Fault tolerance** - If one worker fails, others continue
- 📈 **Scalability** - Add more workers as needed
- 🌐 **Distribution** - Workers can be on different machines

---

## Before You Start

### Check Your Swarm

```bash
# View active workers
bos swarm radar

# List all nodes
bos swarm nodes
```

**Expected Output**:
```
Local Workers: 4
  - worker-1: IDLE (CPU: 12%, Memory: 45%)
  - worker-2: IDLE (CPU: 8%, Memory: 38%)
  - worker-3: IDLE (CPU: 15%, Memory: 42%)
  - worker-4: IDLE (CPU: 10%, Memory: 40%)

Global Nodes: 1
  - localhost: ONLINE
```

> 💡 **Note**: If you see fewer workers, that's fine. The concepts work the same.

---

## Exercise 1: Single Task vs Swarm

### Single Worker (Default)

```bash
# This runs on one worker
bos task submit --intent "sleep 5 && echo 'Task complete'"
```

**Time**: ~5 seconds (sequential)

### Swarm Mode

```bash
# This can run on any available worker
bos task submit --intent "sleep 5 && echo 'Task complete'" --swarm
```

**Time**: ~5 seconds, but may use different worker

---

## Exercise 2: Parallel Task Execution

### Submit Multiple Tasks

Let's process multiple files in parallel:

```bash
# Create test data
mkdir -p /tmp/swarm-test
echo "data1" > /tmp/swarm-test/file1.txt
echo "data2" > /tmp/swarm-test/file2.txt
echo "data3" > /tmp/swarm-test/file3.txt
echo "data4" > /tmp/swarm-test/file4.txt

# Submit tasks to swarm (parallel execution)
TASK1=$(bos task submit --intent "cat /tmp/swarm-test/file1.txt" --swarm | grep "Task ID" | awk '{print $3}')
TASK2=$(bos task submit --intent "cat /tmp/swarm-test/file2.txt" --swarm | grep "Task ID" | awk '{print $3}')
TASK3=$(bos task submit --intent "cat /tmp/swarm-test/file3.txt" --swarm | grep "Task ID" | awk '{print $3}')
TASK4=$(bos task submit --intent "cat /tmp/swarm-test/file4.txt" --swarm | grep "Task ID" | awk '{print $3}')

echo "Submitted: $TASK1, $TASK2, $TASK3, $TASK4"
```

### Monitor All Tasks

```bash
# Check all tasks at once
for task in $TASK1 $TASK2 $TASK3 $TASK4; do
  echo "=== $task ==="
  bos task status $task | grep -E "(Task|Status|Duration)"
done
```

**Notice**: All four tasks should complete in roughly the same time, not 4x sequential time.

---

## Exercise 3: Batch Processing

### Process a Batch of Items

```bash
# Create a list of items to process
items=("apple" "banana" "cherry" "date" "elderberry")

# Submit batch to swarm
task_ids=()
for item in "${items[@]}"; do
  task_id=$(bos task submit \
    --intent "echo 'Processing $item...' && sleep 2 && echo '$item processed'" \
    --swarm | grep "Task ID" | awk '{print $3}')
  task_ids+=($task_id)
  echo "Submitted task for $item: $task_id"
done

echo "All ${#task_ids[@]} tasks submitted!"
```

### Wait for Completion

```bash
# Check batch status
all_complete=false
while [ "$all_complete" = false ]; do
  all_complete=true
  complete_count=0
  
  for task_id in "${task_ids[@]}"; do
    status=$(bos task status $task_id | grep "Status:" | awk '{print $2}')
    if [ "$status" != "COMPLETED" ]; then
      all_complete=false
    else
      complete_count=$((complete_count + 1))
    fi
  done
  
  echo "Progress: $complete_count/${#task_ids[@]} complete"
  sleep 1
done

echo "All tasks complete!"
```

---

## Exercise 4: Distributed Map-Reduce

### Map Phase (Distribute Work)

```bash
# Split large dataset processing
for i in {1..8}; do
  bos task submit \
    --intent "python: sum(range($((i*1000)), $((i*1000+1000))))" \
    --swarm \
    --label "map-phase" &
done

wait
echo "Map phase complete!"
```

### Check Map Results

```bash
# Query memory for all map results
bos memory query "map-phase"
```

---

## Exercise 5: Worker-Specific Tasks

### Target Specific Worker Types

Sometimes you want tasks to run on specific workers:

```bash
# GPU worker (if available)
bos task submit \
  --intent "python: run_ml_inference('model.pkl')" \
  --worker-type gpu

# High-memory worker
bos task submit \
  --intent "python: process_large_dataset('10GB.csv')" \
  --worker-type high-memory
```

### Check Worker Capabilities

```bash
# View detailed worker info
bos swarm radar --verbose
```

---

## Exercise 6: Swarm Health Monitoring

### Monitor Worker Health

```bash
# Watch swarm in real-time
watch -n 2 bos swarm radar
```

**Key Metrics**:
- **Workers**: How many available
- **Load**: CPU/Memory usage
- **Tasks**: Active/Queued/Completed

### Handle Worker Failures

```bash
# Submit task with retry
bos task submit \
  --intent "critical_operation" \
  --swarm \
  --retries 3 \
  --timeout 300
```

---

## Exercise 7: Swarm Scaling

### Dynamic Scaling (If Available)

```bash
# Scale up workers
bos swarm scale --replicas 8

# Check new capacity
bos swarm radar

# Scale down
bos swarm scale --replicas 4
```

---

## Best Practices

### When to Use Swarm

| Scenario | Use Swarm? | Why |
|----------|-----------|-----|
| Single quick task | ❌ No | Overhead not worth it |
| Multiple independent tasks | ✅ Yes | Parallel execution |
| Long-running tasks | ✅ Yes | Fault tolerance |
| Tasks requiring specific resources | ✅ Yes | Worker selection |
| Sequential dependent tasks | ❌ No | Must wait for previous |

### Performance Tips

1. **Batch Size**: Submit 10-100 tasks at once for best throughput
2. **Task Size**: Each task should take at least 1-5 seconds
3. **Avoid**: Too many tiny tasks (overhead > benefit)
4. **Monitor**: Use `bos swarm radar` to check utilization

### Resource Management

```bash
# Set resource requirements
bos task submit \
  --intent "heavy_computation" \
  --swarm \
  --cpu-request 2 \
  --memory-request 4G
```

---

## Troubleshooting

### "No workers available"

**Problem**: Swarm has no active workers

**Solution**:
```bash
# Start daemon (which starts workers)
bos daemon start

# Check worker status
bos swarm radar

# Restart if needed
bos daemon restart
```

### "Tasks stuck in QUEUED"

**Problem**: Workers are busy or not accepting tasks

**Solution**:
```bash
# Check worker load
bos swarm radar

# Check for stuck tasks
bos task list --status RUNNING

# Kill stuck tasks if needed
bos task cancel <task-id>
```

### Uneven Task Distribution

**Problem**: Some workers overloaded, others idle

**Solution**:
```bash
# Enable load balancing
bos swarm config set load-balancer round-robin

# Or use least-connections
bos swarm config set load-balancer least-connections
```

---

## Quick Reference

```bash
# View swarm status
bos swarm radar

# List all nodes
bos swarm nodes

# Submit to swarm
bos task submit --intent "..." --swarm

# Scale workers (if supported)
bos swarm scale --replicas N

# Check worker load
bos swarm radar --verbose
```

---

## Quiz

1. **Q**: What's the main benefit of using Swarm?  
   **A**: Parallel task execution for faster completion

2. **Q**: When should you NOT use Swarm?  
   **A**: For tiny tasks or sequential dependent tasks

3. **Q**: How do you check worker health?  
   **A**: `bos swarm radar`

4. **Q**: What's a good batch size for Swarm tasks?  
   **A**: 10-100 tasks

5. **Q**: How do you target specific worker types?  
   **A**: `--worker-type <type>` flag

---

## Next Steps

- **[Tutorial 3: Custom Roles](tutorial-03-custom.md)** - Create specialized workers
- **[CLI Guide](../03-guides/cli-guide.md)** - Advanced CLI features
- **[Architecture Intro](../02-core-concepts/architecture-intro.md)** - Understand distribution

---

*Last Updated: 2026-03-21*  
*Previous: [Tutorial 1: Basic CLI](tutorial-01-basic.md)*  
*Next: [Tutorial 3: Custom Roles](tutorial-03-custom.md)*
