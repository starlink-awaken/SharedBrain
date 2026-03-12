---
Type: Document
Status: ACTIVE
Layer: L3
Authority: organs/D-Execution/organs/engine/worker_pool.py
Owner: "@Prime"
Created: 2026-06-18
Version: 1.0.0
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

---

## 1. 架构概述

```
提交方 (Hatcher / CLI / API)
        │
        ▼
  asyncio.Queue  ←──────────────────────────── ScalerLoop (每 5 s 评估)
        │                                            │
        ▼                                     ┌──────────────┐
  WorkerSlot-0  ──► _execute_task()           │ scale-up:    │
  WorkerSlot-1  ──► _execute_task()           │  queue ≥ 3   │
  WorkerSlot-N  ──► _execute_task()           │ scale-down:  │
                                              │  idle ≥ 30 s │
                                              └──────────────┘
```

每个 WorkerSlot 是一个长驻 `asyncio.Task`，从共享队列中拉取任务并调用 `_execute_task()`。
ScalerLoop 在后台并发运行，根据 `queue_depth / active_workers` 比值决定扩容或缩容。

---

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

---

## 3. 任务类型

WorkerPool 通过 `task["type"]` 字段路由到不同的处理分支。

### 3.1 `passthrough` — 直通模式

最简单的任务类型：原样返回 `payload`，主要用于测试和基准评估。

```python
task = {
    "type": "passthrough",
    "payload": {"key": "value", "data": [1, 2, 3]},
}
task_id = await pool.submit(task)
result = await pool.get_result(task_id)
# result == {"status": "done", "result": {"key": "value", "data": [1, 2, 3]}}
```

### 3.2 `llm_generate` — LLM 生成模式

通过 `LLMProviderFactory.get_best_available()` 自动选择可用的 LLM Provider 执行推理。

```python
task = {
    "type": "llm_generate",
    "request": {
        "prompt": "请用三句话总结量子纠缠的物理含义",
        "system": "你是一位物理学专家",
        "max_tokens": 512,
        "temperature": 0.3,
        "model": "",  # 留空则由 Provider 自动选择默认模型
    },
}
task_id = await pool.submit(task)
result = await pool.get_result(task_id, timeout=60.0)
# result == {"status": "done", "result": {"content": "...", "model": "claude-3-5-sonnet-..."}}
```

若无可用 Provider，返回 `{"status": "error", "error": "No LLM provider available"}`。

---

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

---

## 5. 自动伸缩触发条件

| 条件 | 动作 | 限制 |
|------|------|------|
| `queue_depth >= scale_up_threshold` AND `active_workers < max_size` | 新增一个 WorkerSlot | 每次 ScalerLoop tick（5 s）最多扩容 1 个 |
| 某槽连续空闲 `scale_down_delay / 5` 个 tick AND `active_workers > min_size` | 回收最空闲的一个槽 | 不低于 `min_size` |

### 伸缩比值参考

| queue_depth / active_workers | 建议调整 |
|-----------------------------|---------|
| < 1.0 | 保持或等待缩容 |
| 1.0 – 2.9 | 保持（在 `scale_up_threshold` 默认值 3 以下） |
| ≥ 3.0 | 自动触发扩容 |
| Worker 连续空闲 ≥ 6 tick（30 s） | 自动触发缩容 |

---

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

---

## 7. 完整 API 参考

### `WorkerPool`

| 方法 | 签名 | 描述 |
|------|------|------|
| `start` | `async () -> None` | 启动池：创建 min_size 个槽 + ScalerLoop |
| `shutdown` | `async (timeout: float = 30.0) -> None` | 排空队列，取消所有槽 |
| `submit` | `async (task: dict) -> str` | 入队任务，返回 `task_id` (UUID4) |
| `get_result` | `async (task_id: str, timeout: float = 60.0) -> dict` | 阻塞等待结果，超时返回 `{"status": "timeout", ...}` |
| `get_metrics` | `() -> dict` | 返回 `active_workers`, `queue_depth`, `processed_total` 等快照 |

### `WorkerPoolConfig`

| 字段 | 类型 | 默认 | 约束 |
|------|------|------|------|
| `min_size` | `int` | `2` | ≥ 1 |
| `max_size` | `int` | `10` | ≥ `min_size` |
| `scale_up_threshold` | `int` | `3` | ≥ 1 |
| `scale_down_delay` | `float` | `30.0` | > 0 |
| `worker_timeout` | `float` | `120.0` | > 0 |

### 任务 dict schema

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `type` | `str` | ✅ | `"passthrough"` \| `"llm_generate"` |
| `payload` | `dict` | passthrough 时 | 直接返回的数据 |
| `request` | `dict` | llm_generate 时 | 对应 `LLMRequest` 字段（见 63-llm-provider-integration.md） |

### 结果 dict schema

| 字段 | 类型 | 说明 |
|------|------|------|
| `status` | `str` | `"done"` \| `"error"` \| `"timeout"` |
| `result` | `dict` | 任务输出（status=done 时） |
| `error` | `str` | 错误描述（status=error/timeout 时） |

---

## 8. 运维提示

- **监控**: `pool.get_metrics()` 可接入 Prometheus/监控看板，重点关注 `queue_depth` 趋势。
- **调优**: 若任务耗时不均匀（有长尾），适当增大 `worker_timeout` 并降低 `scale_down_delay`。
- **测试**: 使用 `task_type: "passthrough"` + 并发提交压测池行为，无需真实 LLM 密钥。
- **异常**: `_execute_task` 内部异常会被 WorkerSlot 捕获并以 `{"status": "error"}` 返回，不会崩溃整个池。
