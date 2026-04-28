---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# 规格说明 (Specification): Harness V2 - 深度确定性与认知护栏

## 1. 概述 (Overview)
基于最新的架构状态，Harness V2 旨在解决长周期 Agent 运行时的两大核心痛点：“状态污染”与“认知迷失”。我们将放弃在主仓库直接快照的危险做法，转而引入**任务级 Git Worktree 隔离**；同时，将工具输出从“人类友好的纯文本”升级为“大模型友好的结构化启示 (Affordance)”。最终打造一个能自动评估大模型编码能力的内部演习场 (B-OS Arena)。

## 2. 核心功能需求 (Functional Requirements)

### 2.1 认知护栏：结构化环境启示 (Cognitive Affordances)
- **目标**: 防止大模型被冗长日志淹没，或在报错时无所适从。
- **策略**: 升级 `ToolDispatcher` 的标准输出格式，强制约束为包含 `affordance` 的 JSON 结构。
- **动态重塑机制**:
  - **截断与总结**: 当 stdout/stderr 过长时，通过规则或 Local LLM 进行截断提炼。
  - **启发生成 (Affordance)**: 在报错时，系统自动附加行动建议（例如：“文件找不到，建议先 ls 当前目录”或“编译报语法错误，建议检查第 24 行”）。

### 2.2 深度隔离：任务级沙盒与时空回溯 (Task Workspace & Time-Travel)
- **目标**: 彻底消除长周期任务对全局环境的污染，实现确定性的回档。
- **任务隔离 (Task Isolation)**:
  - 实现 `TaskWorkspaceManager`。任何进入 `D_Execution` 的复杂任务，自动在 `.runtime/workspaces/` 下通过 `git worktree add` 创建专属物理目录。
  - Agent 的所有命令被强制 `chroot`（路径约束）至该 Worktree 内。
- **认知冲击与回档 (Rollback & Cognitive Shock)**:
  - 当 `ImmunityGuard` 判定高危破坏或 EU 极度浪费时，直接销毁并重建该 Worktree。
  - 系统同时向 Agent 注入 `CognitiveShock`（认知冲击）信号：“环境已物理回档，你之前的尝试方向错误，请抛弃旧假设重新规划。”

### 2.3 评估基座：内部演习场 (B-OS Arena)
- **目标**: 利用上述隔离沙盒，建立确定性的自动化打分系统。
- **测试机制**: `bos arena run` 将自动切出一个带 Bug 的 Worktree，放入一个 Agent 实例去修复。
- **多维评分**:
  - **完成度**: 运行配套单测验证是否修复。
  - **智力密度**: 消耗的 EU 总量（越低越好）+ 产生的 Trace 跨度数量（越少代表越不绕弯路）。

## 3. 验收标准 (Acceptance Criteria)
- **护栏验证**: 执行导致长输出或特定错误的命令，`ToolDispatcher` 稳定返回包含 `{"affordance": "..."}` 字段的重塑 JSON。
- **沙盒验证**: 启动一个任务，系统在 `.runtime/workspaces/` 生成对应的 git worktree；任务结束后或执行彻底失败被隔离时，工作区被干净地重置/清理。
- **演习场验证**: 运行一次基准测试，演习场能在隔离区跑完并生成包含“EU 消耗与智力得分”的综合评估报告。

## 4. 范围外 (Out of Scope)
- 暂时不引入外部的重量级容器技术（如 Docker/K8s 集群调度），继续坚持极简的 `git worktree` 和进程级限制。