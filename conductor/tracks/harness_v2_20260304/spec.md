# 规格说明 (Specification): Harness V2 - 深度确定性与认知护栏

## 1. 概述 (Overview)
基于 OpenAI 和 Anthropic 的前沿 Agent Harness 理念，本 Track 旨在为 SharedBrain B-OS 打造“Harness V2”。核心目标是将 B-OS 从一个“运行环境”升级为一个具备“沙盒评估、时间回溯和认知导航”能力的超级孵化器，以安全、确定地释放大模型的长周期编码能力。

## 2. 核心功能需求 (Functional Requirements)

### 2.1 认知护栏：工具输出整形 (Cognitive Guardrails)
- **目标**: 解决大模型因冗长报错或复杂环境卡死的问题，提供语义化的“出路” (Affordance)。
- **策略**: 在 `ToolDispatcher` 拦截长输出（如 > 2000 tokens）。
- **动态降级压缩**: 
  - **优先**: 调用本地轻量级模型 (Local LLM) 对冗长日志进行浓缩并提取关键错误，附加修复建议。
  - **降级**: 若 Local LLM 响应过慢或不可用，自动降级为“规则截断”（保留头尾关键行）+ 正则匹配常见错误。

### 2.2 深度确定性：状态快照与时间回溯 (State Snapshotting)
- **目标**: 应对长周期复杂任务带来的环境污染与大模型“状态崩溃”。
- **机制**: 引入基于 `Git Worktree` 的轻量级快照。
  - **Snapshot**: 在 Agent 执行高危操作序列前（或基于 EU 消耗节点），利用 Git Worktree 切出一个隔离的工作区快照。
  - **Rollback**: 当 `ImmunityGuard` 判定操作失败（如进入死循环或破坏文件）时，销毁受损 Worktree，将 Agent “时间回溯”到上一个健康快照，并在上下文中注入失败反思提示。

### 2.3 评估基座：内部演习场 (B-OS Arena)
- **目标**: 提供确定性的沙盒化评分系统，自动化评估 D-Genesis 中不同大模型的代码自愈能力。
- **双模数据源**:
  - **模式 A (Static Corpus)**: 系统内置一组固定的错误代码库，用于基准能力冒烟测试。
  - **模式 B (Git Replay)**: 动态拉取仓库中带特定标签的 Issue/历史 Commit，还原当时的错误现场。
- **评分维度**: 基于代码执行结果（测试通过率）、EU 消耗量以及 Trace 的冗余度，综合计算 Agent 的“智力密度评分”。

## 3. 验收标准 (Acceptance Criteria)
- **护栏验证**: 执行一个输出长达一万行的错误编译脚本，系统能拦截并返回不超过 500 token 的精炼总结与下一步建议（通过 Local LLM 或降级规则）。
- **快照回溯**: 模拟 Agent 误删核心文件被 `ImmunityGuard` 拦截后，系统能自动恢复 Git Worktree，并向 Agent 返回“操作撤销”的上下文。
- **Arena 演习**: 运行 `bos arena run`，系统自动在一个隔离的 Worktree 中重放一个历史 Bug，调用 LLM 尝试修复，并输出包含 EU 消耗与修复结果的评估报告。

## 4. 范围外 (Out of Scope)
- 跨物理机器的分布式环境快照恢复（本期快照仅限本地单节点环境）。
- 重新设计底层的 Git 核心存储结构，我们仅使用标准的 `git worktree` 命令封装。