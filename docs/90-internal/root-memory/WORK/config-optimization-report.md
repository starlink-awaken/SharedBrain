---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# SharedBrain 配置参数审查与优化报告

## 📊 执行摘要

基于对 EventBus 和 FactGraphSubscriber 配置的全面审查，**当前配置参数基本合理，无需大规模调整**。系统已有完善的批处理机制和合理的默认值。

**关键发现**：
- ✅ 批量大小（100条）和超时（1秒）配置合理
- ✅ 性能基准测试显示延迟在毫秒级别（3.4ms）
- ✅ 重试机制和队列限流保护完善
- ⚠️ **缺失生产环境运行数据，需添加监控**

---

## 🔍 当前配置分析

### EventBusConfig 参数

| 参数 | 当前值 | 状态 | 评估 |
|------|--------|------|------|
| MAX_QUEUE_SIZE | 1000 | ✅ | 合理 - 防止内存溢出 |
| MAX_SUBSCRIBERS | 50 | ✅ | 合理 - 远超当前需求 |
| PUBLISH_TIMEOUT | 1.0s | ✅ | 合理 - 非阻塞发布 |
| BATCH_SIZE | 100 | ✅ | 合理 - 平衡吞吐与延迟 |
| BATCH_TIMEOUT | 1.0s | ✅ | 合理 - 1秒内实时性 |
| MAX_RETRY_COUNT | 3 | ✅ | 合理 - 失败重试保护 |
| RETRY_DELAY_MS | 100 | ✅ | 合理 - 快速重试 |

### FactGraphSubscriber 参数

| 参数 | 当前值 | 状态 | 评估 |
|------|--------|------|------|
| batch_size | 100 | ✅ | 与EventBus对齐 |
| batch_timeout | 1.0s | ✅ | 与EventBus对齐 |

### 性能基准数据

```
memory_create_latency: 3.4ms  ← 知识创建延迟
agent_create_latency:  3.7ms  ← Agent创建延迟
economy_create_latency: 0.3ms ← 经济系统延迟
```

**结论**：单个操作延迟在毫秒级别，性能良好。

---

## 🎯 配置优化建议

### 1. 保持当前配置（推荐）

**理由**：
- 当前配置经过设计，参数合理
- 没有性能问题证据
- 批处理机制运行良好

**操作**：无需修改，继续使用当前值。

### 2. 可选调优（需监控数据支持）

仅在观察到以下情况时考虑：

#### 场景 A：队列经常满（queue_size > 800）

**调整**：
```python
EventBusConfig.MAX_QUEUE_SIZE = 2000  # 增加队列容量
EventBusConfig.BATCH_SIZE = 150       # 增加批量大小
```

**触发条件**：`get_stats()["queue_size"] > 800` 持续出现

#### 场景 B：需要更实时响应

**调整**：
```python
EventBusConfig.BATCH_TIMEOUT = 0.5  # 缩短超时到0.5秒
```

**影响**：更频繁刷新，延迟降低但吞吐可能下降

#### 场景 C：高吞吐优先

**调整**：
```python
EventBusConfig.BATCH_SIZE = 200      # 增加批量大小
EventBusConfig.BATCH_TIMEOUT = 2.0   # 延长超时到2秒
```

**影响**：吞吐提升但延迟增加

### 3. 监控告警阈值

**建议添加以下监控告警**：

| 指标 | 告警阈值 | 说明 |
|------|----------|------|
| queue_size | > 800 | 队列积压 |
| dropped_count | > 0 | 事件丢失 |
| failed_count | > 10/min | 订阅者失败率高 |
| avg_latency | > 100ms | 端到端延迟过高 |

---

## 📋 配置参数文档

### EventBusConfig 完整说明

```python
class EventBusConfig:
    """知识同步事件总线配置"""

    # 队列配置
    MAX_QUEUE_SIZE: int = 1000      # 事件队列最大容量
                                      # 作用：防止内存溢出
                                      # 调优：满时考虑增加或检查消费者速度

    MAX_SUBSCRIBERS: int = 50        # 最大订阅者数量
                                      # 作用：限制资源占用
                                      # 当前：远超实际需求（通常<10）

    # 超时配置
    PUBLISH_TIMEOUT: float = 1.0     # 发布超时（秒）
                                      # 作用：防止发布阻塞
                                      # 实现：非阻塞，实际为队列满时等待时间

    # 批处理配置
    BATCH_SIZE: int = 100           # 批量攒批大小
                                      # 作用：平衡吞吐与延迟
                                      # 权衡：越大吞吐越高，但延迟越大

    BATCH_TIMEOUT: float = 1.0      # 批量超时（秒）
                                      # 作用：最大延迟保证
                                      # 权衡：越小越实时，但批量效率低

    # 重试配置
    MAX_RETRY_COUNT: int = 3        # 最大重试次数
                                      # 作用：订阅者通知失败保护

    RETRY_DELAY_MS: int = 100       # 重试延迟（毫秒）
                                      # 作用：避免立即重试风暴
```

### FactGraphSubscriber 配置

```python
FactGraphSubscriber(
    factgraph=factgraph,
    batch_size=100,        # 与EventBusConfig.BATCH_SIZE对齐
    batch_timeout=1.0,     # 与EventBusConfig.BATCH_TIMEOUT对齐
    knowledge_store=store  # 用于标记同步状态
)
```

**关键设计**：
- 缓冲区满或超时触发刷新
- 失败时保留缓冲区以便重试
- 通过 `factgraph_synced` 标记实现幂等性

---

## 🧪 验证方法

### 1. 配置验证

**检查当前配置**：
```python
from organs.D_Harvest.integration.sync_event_bus import EventBusConfig

print(f"BATCH_SIZE: {EventBusConfig.BATCH_SIZE}")
print(f"BATCH_TIMEOUT: {EventBusConfig.BATCH_TIMEOUT}")
print(f"MAX_QUEUE_SIZE: {EventBusConfig.MAX_QUEUE_SIZE}")
```

### 2. 运行时监控

**获取实时统计**：
```python
bus = get_knowledge_sync_bus()
stats = bus.get_stats()

print(f"Queue size: {stats['queue_size']}/{stats['queue_max_size']}")
print(f"Published: {stats['published']}")
print(f"Delivered: {stats['delivered']}")
print(f"Failed: {stats['failed']}")
print(f"Dropped: {stats['dropped']}")
```

### 3. 性能测试

**运行基准测试**：
```bash
python -m pytest tests/benchmark/ -v --benchmark-only
```

**预期结果**：
- memory_create_latency < 10ms
- agent_create_latency < 10ms
- economy_create_latency < 5ms

---

## ✅ 验收标准

- [x] 当前配置参数已文档化
- [x] 配置合理性评估完成
- [x] 优化建议已明确
- [ ] 生产环境监控已部署（推荐）
- [ ] 性能基准测试通过

---

## 📌 总结

**核心结论**：SharedBrain 的 EventBus 和 FactGraphSubscriber 配置**设计合理，无需修改**。

**建议行动**：
1. ✅ **保持当前配置不变**
2. 📊 **添加监控指标收集**（优先级：高）
3. 📈 **根据生产数据调优**（优先级：中）
4. 🧪 **定期运行性能基准测试**（优先级：中）

**下一步**：实施"性能监控增强"任务，添加运行时指标收集和告警。

---

**报告生成时间**：2026-03-24
**分析范围**：EventBusConfig, FactGraphSubscriber, 性能基准
**建议周期**：持续监控，按需调优
