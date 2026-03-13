---
Type: Document
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Layer: L3
Authority: organs/D-Execution/organs/engine/worker_pool.py
Created: 2026-06-18
Summary: WorkerPool 伸缩指南 — asyncio Worker 池配置、任务类型、提交 API 与 Hatcher 关系说明
Tags:
- worker-pool
- autoscaling
- execution
- api
---

# WorkerPool 伸缩指南

> WorkerPool 是 B-OS 执行层的核心调度单元：异步协程槽 + 队列深度驱动的自动伸缩。
> 它解决了「任务数量不可预测」的问题，同时保持资源开销可控。
## 2. 配置参数

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `min_size` | `int` | `2` | 池中保持的最小 Worker 槽数量，即使空闲也不缩减 |
| `max_size` | `int` | `10` | 池中允许的最大 Worker 槽数量，达到上限后不再扩容 |
| `scale_up_threshold` | `int` | `3` | 队列深度达到此值时触发扩容（新增一个槽） |
| `scale_down_delay` | `float` | `30.0` | 单位秒。Worker 连续空闲超过此时长后被回收 |
| `worker_timeout` | `float` | `120.0` | 单位秒。单个任务允许的最大执行时间，超时返回错误 |

### 配置示例

```python
from organs.D_Execution.organs.engine.worker_pool import WorkerPool, WorkerPoolConfig

config = WorkerPoolConfig(
    min_size=2,
    max_size=20,
    scale_up_threshold=5,   # 队列积压 5 个时开始扩容
    scale_down_delay=60.0,  # 空闲 60 s 后回收槽
    worker_timeout=300.0,   # 长任务（如大模型生成）允许 5 min
)
pool = WorkerPool(config=config)
```
## 4. 任务提交与获取结果

### 4.1 完整生命周期

```python
import asyncio
from organs.D_Execution.organs.engine.worker_pool import WorkerPool, WorkerPoolConfig

async def main():
    pool = WorkerPool()
    await pool.start()                          # 启动：创建 min_size 个槽 + ScalerLoop

    try:
        # 提交任务
        task_id = await pool.submit({
            "type": "passthrough",
            "payload": {"msg": "hello"},
        })

        # 等待结果（最多 30 秒）
        result = await pool.get_result(task_id, timeout=30.0)
        print(result)  # {"status": "done", "result": {"msg": "hello"}}

        # 查看池状态
        metrics = pool.get_metrics()
        print(metrics)
        # {
        #   "active_workers": 2,
        #   "queue_depth": 0,
        #   "processed_total": 1,
        #   "min_size": 2,
        #   "max_size": 10,
        # }
    finally:
        await pool.shutdown(timeout=30.0)       # 排空队列后关闭所有槽

asyncio.run(main())
```

### 4.2 批量并发提交

```python
async def batch_submit(pool: WorkerPool, prompts: list[str]) -> list[dict]:
    task_ids = [
        await pool.submit({"type": "llm_generate", "request": {"prompt": p}})
        for p in prompts
    ]
    return [await pool.get_result(tid, timeout=120.0) for tid in task_ids]
```
## 6. 与 Hatcher 的关系

```
Hatcher (D-Genesis)           WorkerPool (D-Execution)
─────────────────────         ─────────────────────────
生成 Agent 实例        ──►    提交 AgentTask 到队列
维护 Agent 生命周期           调度 WorkerSlot 执行任务
协调多 Agent 协作    ◄──      返回执行结果
```

**职责边界：**

- **Hatcher** 负责 *Agent 的诞生与管理*：根据 Genome 实例化 Agent、绑定工具、注入上下文。
- **WorkerPool** 负责 *Task 的调度与执行*：不感知 Agent 语义，只管队列深度与槽资源。
- Hatcher 通过 `pool.submit({"type": "llm_generate", ...})` 将 Agent 推理任务下发给 WorkerPool，拿到 `task_id` 后调用 `pool.get_result(task_id)` 取回结果。
## 8. 运维提示

- **监控**: `pool.get_metrics()` 可接入 Prometheus/监控看板，重点关注 `queue_depth` 趋势。
- **调优**: 若任务耗时不均匀（有长尾），适当增大 `worker_timeout` 并降低 `scale_down_delay`。
- **测试**: 使用 `task_type: "passthrough"` + 并发提交压测池行为，无需真实 LLM 密钥。
- **异常**: `_execute_task` 内部异常会被 WorkerSlot 捕获并以 `{"status": "error"}` 返回，不会崩溃整个池。
