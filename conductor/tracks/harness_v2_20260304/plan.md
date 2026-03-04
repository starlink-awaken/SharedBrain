# 实施计划 (Implementation Plan): Harness V2 - 深度确定性与认知护栏

## Phase 1: 认知护栏 - 工具输出动态整形 (Cognitive Guardrails)
- [ ] Task: 输出拦截与长度检测
    - [ ] 在 `organs/D-Execution/organs/tool_dispatcher.py` 中增加对 `stdout/stderr` 的 token 长度估算。
- [ ] Task: 动态降级压缩策略
    - [ ] 实现 `organs/D-Execution/organs/output_reshaper.py`。
    - [ ] 集成 `SynapseHub` 本地模型调用逻辑。
    - [ ] 实现 Regex 兜底截断逻辑（保留前 10% 和后 20% 行）。
- [ ] Task: Conductor - User Manual Verification 'Phase 1: 认知护栏' (Protocol in workflow.md)

## Phase 2: 深度确定性 - 状态快照与回档 (State Snapshotting)
- [ ] Task: Git Worktree 管理器封装
    - [ ] 创建 `nucleus/Z-Microkernel/engine/snapshot_manager.py`，封装 `git worktree add/remove` 命令。
- [ ] Task: ImmunityGuard 回档集成
    - [ ] 升级 `ImmunityGuard.respond_to_threat`，在触发 TL4/TL5 时，触发 `SnapshotManager.rollback()`，并将状态信息注入 Trace 上下文。
- [ ] Task: Conductor - User Manual Verification 'Phase 2: 深度确定性' (Protocol in workflow.md)

## Phase 3: 评估基座 - 内部演习场 (B-OS Arena)
- [ ] Task: 演习场引擎搭建
    - [ ] 在 `bin/devtools/` 下创建 `arena_engine.py`。
    - [ ] 实现静态测试集加载器 (Static Corpus)。
- [ ] Task: Git 历史重放机制
    - [ ] 实现根据 Commit Hash 切出 Bug 分支的逻辑 (Git Replay)。
- [ ] Task: 多维自动评分器
    - [ ] 结合 `traces.db` 和 `ACT-metabolic.db`，计算 EU 消耗和 Trace 节点数，输出 `智力密度评分`。
- [ ] Task: Conductor - User Manual Verification 'Phase 3: 评估基座' (Protocol in workflow.md)