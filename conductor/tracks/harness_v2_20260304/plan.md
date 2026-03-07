---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# 实施计划 (Implementation Plan): Harness V2 - 深度确定性与认知护栏

## Phase 1: 认知护栏 - 结构化环境启示 (Cognitive Affordances) [checkpoint: 16c5922]
- [x] Task: ToolDispatcher 输出契约升级 [commit_pending]
    - [x] 重构 `organs/D-Execution/organs/tool_dispatcher.py` 的返回值，强制返回包含 `status`, `stdout`, `stderr`, `affordance` 的 JSON。
- [x] Task: 动态启示生成器 (Affordance Generator) [b5825df]
    - [x] 创建 `OutputReshaper` 模块。
    - [x] 实现针对常见错误（如 FileNotFoundError, SyntaxError）的正则匹配与建议生成。
    - [x] 实现超长输出的智能截断。
- [x] Task: Conductor - User Manual Verification 'Phase 1: 认知护栏' (Protocol in workflow.md)

## Phase 2: 深度隔离 - 任务级沙盒与时空回溯 (Task Workspace) [checkpoint: 7582254]
- [x] Task: Git Worktree 管理器 [5ef9b1a]
    - [x] 创建 `nucleus/Z-Microkernel/engine/workspace_manager.py`。
    - [x] 封装 `git worktree add <path> <branch>` 与清理逻辑。
- [x] Task: D-Execution 环境挂载 [ad3e2f0]
    - [x] 升级 `Coordinator` 与 `AgentOrchestrator`，在分配复杂任务时，动态注入 Workspace 路径。
    - [x] 确保 `ToolDispatcher` 限制命令只能在该 Workspace 内执行。
- [x] Task: 认知冲击与回档机制 [afbc789]
    - [x] 升级 `ImmunityGuard`：当决定冻结或回档时，不仅清理 Worktree，还要向 Trace 注入特殊的 `CognitiveShock` 反馈流。
- [x] Task: Conductor - User Manual Verification 'Phase 2: 深度隔离' (Protocol in workflow.md)

## Phase 3: 评估基座 - 内部演习场 (B-OS Arena) [checkpoint: 1116c0d]
- [x] Task: 演习引擎 (Arena Engine) [3ea23c5]
    - [x] 在 `bin/devtools/` 建立 `arena_runner.py`。
    - [x] 实现静态缺陷代码库的自动加载机制 (注入 Workspace)。
- [x] Task: 多维评分器 (Scoring System) [3ea23c5]
    - [x] 关联 `metabolic.db` 与 `traces.db`，读取特定 Task ID 的 EU 消耗与 Trace 跳数。
    - [x] 产出类似 SWE-bench 风格的测试报告。
- [x] Task: Conductor - User Manual Verification 'Phase 3: 评估基座' (Protocol in workflow.md)