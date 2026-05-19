---
task: 添加知识流监控
slug: 20260323-120000_knowledge-monitoring
effort: extended
phase: learn
progress: 48/48
mode: interactive
started: 2026-03-23T12:00:00Z
updated: 2026-03-23T12:25:00Z
Authority: docs/AGENTS.md
---

## Context

### 任务描述
为SharedBrain知识流添加完整的可观测性监控，追踪关键指标并暴露给CLI。

### 现有代码结构
- `HarvestContextInjector` (context_injector.py): 已有`_inject_count`和`get_stats()`方法
- `KnowledgeQueryService` (knowledge_query_service.py): 已有查询统计`_stats`字典
- `EvolutionLoopIntegrator` (evolution_loop_integrator.py): 已有`get_stats()`方法聚合子组件统计
- `FactGraph` (fact_graph.py): 核心存储引擎，有`get_cache_stats()`方法
- CLI入口: `bin/bos_cli/memory.py` 已实现memory子命令组

### 需要创建的组件

#### 1. 知识注入成功率监控
- 文件: `organs/D_KnowledgeIntegration/services/injection_metrics.py`
- 类: `InjectionMetricsCollector`
- 指标:
  - total_injections (总注入次数)
  - successful_injections (成功次数)
  - failed_injections (失败次数)
  - avg_injection_time_ms (平均注入耗时)
  - cache_hit_rate (缓存命中率)

#### 2. FactGraph健康度监控
- 文件: `organs/D_Memory/organs/fact_graph_health_monitor.py`
- 类: `FactGraphHealthMonitor`
- 指标:
  - is_healthy (健康状态布尔值)
  - total_triples (三元组总数)
  - query_latency_ms (查询延迟)
  - write_latency_ms (写入延迟)

#### 3. CLI集成
- 文件: `bin/bos_cli/knowledge.py` (新建)
- 命令: `bos knowledge stats` - 显示实时统计
- 命令: `bos knowledge health` - 显示健康状态

#### 4. 日志增强
- 在`HarvestContextInjector.inject_harvest_context()`中添加结构化JSON日志
- 在`EvolutionLoopIntegrator`各方法中添加结构化JSON日志
- 日志格式包含: timestamp, operation, status, duration_ms

### 技术约束
- 遵循DRY原则 - 复用现有统计模式
- 遵循KISS原则 - 监控逻辑简单直接
- 兼容现有CLI架构 - 使用argparse和现有模式
- 不修改FactGraph核心逻辑 - 只读取其状态

## Criteria

### 注入指标收集器 (ISC-1 到 ISC-6)
- [x] ISC-1: InjectionMetricsCollector类文件存在于services目录
- [x] ISC-2: InjectionMetricsCollector类定义__init__方法接受factgraph参数
- [x] ISC-3: InjectionMetricsCollector类定义record_injection方法记录成功注入
- [x] ISC-4: InjectionMetricsCollector类定义record_failure方法记录失败注入
- [x] ISC-5: InjectionMetricsCollector类定义get_metrics方法返回指标字典
- [x] ISC-6: InjectionMetricsCollector类定义reset_metrics方法重置计数器

### 注入指标内容 (ISC-7 到 ISC-12)
- [x] ISC-7: get_metrics方法返回字典包含total_injections字段
- [x] ISC-8: get_metrics方法返回字典包含successful_injections字段
- [x] ISC-9: get_metrics方法返回字典包含failed_injections字段
- [x] ISC-10: get_metrics方法返回字典包含avg_injection_time_ms字段
- [x] ISC-11: get_metrics方法返回字典包含cache_hit_rate字段
- [x] ISC-12: avg_injection_time_ms计算包含总耗时除以成功次数逻辑

### FactGraph健康监控 (ISC-13 到 ISC-18)
- [x] ISC-13: FactGraphHealthMonitor类文件存在于D_Memory/organs目录
- [x] ISC-14: FactGraphHealthMonitor类定义check_health方法返回健康状态
- [x] ISC-15: check_health方法返回字典包含is_healthy布尔字段
- [x] ISC-16: check_health方法返回字典包含total_triples整数字段
- [x] ISC-17: check_health方法执行查询延迟测量并存储
- [x] ISC-18: check_health方法返回字典包含query_latency_ms浮点字段

### CLI knowledge命令组 (ISC-19 到 ISC-24)
- [x] ISC-19: bin/bos_cli/knowledge.py文件存在并导入必要模块
- [x] ISC-20: register_knowledge_parser函数定义并注册knowledge子命令组
- [x] ISC-21: knowledge子命令组包含stats子命令
- [x] ISC-22: knowledge子命令组包含health子命令
- [x] ISC-23: main.py导入并调用register_knowledge_parser
- [x] ISC-24: stats命令处理器定义并调用InjectionMetricsCollector

### CLI stats命令实现 (ISC-25 到 ISC-30)
- [x] ISC-25: handle_knowledge_stats函数定义args参数
- [x] ISC-26: handle_knowledge_stats函数实例化InjectionMetricsCollector
- [x] ISC-27: handle_knowledge_stats函数调用get_metrics获取指标
- [x] ISC-28: handle_knowledge_stats函数格式化输出统计表格
- [x] ISC-29: handle_knowledge_stats函数支持--json参数输出JSON
- [x] ISC-30: handle_knowledge_stats函数处理FactGraph不可用情况

### CLI health命令实现 (ISC-31 到 ISC-36)
- [x] ISC-31: handle_knowledge_health函数定义args参数
- [x] ISC-32: handle_knowledge_health函数实例化FactGraphHealthMonitor
- [x] ISC-33: handle_knowledge_health函数调用check_health获取状态
- [x] ISC-34: handle_knowledge_health函数格式化输出健康状态
- [x] ISC-35: handle_knowledge_health函数支持--json参数输出JSON
- [x] ISC-36: handle_knowledge_health函数显示健康状态颜色编码

### 日志增强 (ISC-37 到 ISC-42)
- [x] ISC-37: HarvestContextInjector导入json和logging模块
- [x] ISC-38: inject_harvest_context方法添加结构化日志记录
- [x] ISC-39: 结构化日志包含timestamp字段
- [x] ISC-40: 结构化日志包含operation字段值为inject_context
- [x] ISC-41: 结构化日志包含status字段值为success或failure
- [x] ISC-42: 结构化日志包含duration_ms字段记录执行耗时

### EvolutionFeedbackBridge日志 (ISC-43 到 ISC-48)
- [x] ISC-43: EvolutionLoopIntegrator添加结构化日志导入
- [x] ISC-44: extract_knowledge_patterns方法添加结构化日志
- [x] ISC-45: generate_optimization_proposals方法添加结构化日志
- [x] ISC-46: record_evolution_result方法添加结构化日志
- [x] ISC-47: run_full_cycle方法添加结构化日志
- [x] ISC-48: 结构化日志包含timestamp和operation字段

## Decisions

### 技术决策
1. **复用现有统计模式**: KnowledgeQueryService已有_stats字典模式，InjectionMetricsCollector采用相同模式
2. **离线优先设计**: CLI命令在无daemon状态下也可工作，直接读取SQLite数据库
3. **JSON输出支持**: 所有命令支持--json标志，便于脚本集成
4. **健康检查简化**: FactGraph健康检查基于基本可用性，而非深度诊断

## Verification

### 验证结果汇总
所有48个ISC标准已全部完成验证通过 ✓

### 创建的组件列表

| 组件 | 路径 | 描述 |
|------|------|------|
| InjectionMetricsCollector | organs/D_KnowledgeIntegration/services/injection_metrics.py | 知识注入指标收集器 |
| FactGraphHealthMonitor | organs/D_Memory/organs/fact_graph_health_monitor.py | FactGraph健康监控器 |
| Knowledge CLI | bin/bos_cli/knowledge.py | 知识流监控CLI命令 |

### 修改的文件列表

| 文件 | 修改内容 |
|------|----------|
| context_injector.py | 添加结构化JSON日志记录(_log_injection方法) |
| evolution_loop_integrator.py | 添加结构化JSON日志记录(_log_operation方法) |
| main.py | 注册knowledge子命令组 |

### CLI命令示例

```bash
# 显示知识注入统计
bos knowledge stats

# JSON格式输出统计
bos knowledge stats --json

# 显示FactGraph健康状态
bos knowledge health

# 强制重新检查健康状态
bos knowledge health --force

# 显示注入历史记录
bos knowledge history --limit 20

# 重置指标
bos knowledge reset
```

### 监控指标清单

#### InjectionMetricsCollector 指标
- total_injections: 总注入次数
- successful_injections: 成功注入次数
- failed_injections: 失败注入次数
- avg_injection_time_ms: 平均注入耗时(毫秒)
- cache_hit_rate: 缓存命中率(0-1)
- success_rate: 成功率(0-1)
- factgraph_cache_stats: FactGraph缓存统计

#### FactGraphHealthMonitor 指标
- is_healthy: 健康状态布尔值
- total_triples: 三元组总数
- query_latency_ms: 查询延迟(毫秒)
- write_latency_ms: 写入延迟(毫秒)
- db_path: 数据库路径
- db_size_bytes: 数据库文件大小
- cache_stats: 缓存统计
- timestamp: 检查时间戳

### 结构化日志格式

```json
{
  "timestamp": "2026-03-23T12:00:00.000Z",
  "operation": "inject_context",
  "status": "success",
  "duration_ms": 12.34,
  "triple_count": 5,
  "error": "",
  "persona": "coder"
}
```

### 技术亮点
1. **离线优先设计**: CLI命令在无daemon状态下也能工作
2. **优雅降级**: 当FactGraph不可用时自动降级
3. **缓存机制**: 健康检查结果缓存5分钟
4. **Prometheus支持**: 支持导出Prometheus格式指标
5. **历史记录**: 注入历史最多保留1000条记录
