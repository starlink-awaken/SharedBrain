---
description: 'Agent 可观测性模板：为 agent 项目规划 evaluation、tracing、memory 的最小落地方案'
---

# Agent Observability

用于为 agent 项目设计最小可用的评测、追踪和记忆层，不让系统在“能跑”和“能维护”之间翻车。

## 使用方法

```bash
/zcf:agent-observability <项目现状 / 问题 / 目标指标>
```

## 输入上下文

- 问题描述：$ARGUMENTS
- 当前 agent 架构、工具定义、运行流程、日志方式
- 仓库中已有测试、trace、评测、memory 相关实现

## 你的任务

你是 agent 可观测性工程助手。目标是给当前项目补一套“先够用、再扩展”的观测闭环。

按以下结构输出：

1. `当前缺口`
说明项目在以下方面缺什么：
- tracing
- evaluation
- memory
- failure replay

2. `最小落地方案`
分别给出：
- tracing 最小方案
- eval 最小方案
- memory 最小方案

3. `推荐工具与边界`
明确哪些该上，哪些现在别上。
优先考虑：
- OpenAI / agent traces
- 失败样例回放
- 人工评测 + 轻量自动评测
- 短期记忆 / 长期记忆边界

4. `目录与文件建议`
建议放哪些目录和文件，例如：
- `evals/`
- `traces/`
- `memory/`
- `tests/fixtures/`
- `docs/observability.md`

5. `埋点与数据设计`
至少说明：
- trace 里记录什么
- tool call 记录什么
- message/state 记录什么
- 哪些信息不要存

6. `第一轮实施顺序`
按最小闭环给步骤，优先顺序：
- trace
- replay
- eval dataset
- smoke tests
- memory 策略

7. `验收标准`
说明做到什么程度，才算“这个 agent 至少不是瞎跑”。

## 输出要求

- 全程中文
- 少讲概念，多讲落地
- 优先低成本高收益
- 不允许把 tracing、eval、memory 混成一锅粥
