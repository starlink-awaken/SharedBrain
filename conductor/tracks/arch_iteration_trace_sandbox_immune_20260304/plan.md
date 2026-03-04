# 实施计划 (Implementation Plan): 架构迭代 - 神经追踪、沙盒强化与自愈回路

## Phase 1: 神经追踪与可观测性 (Neural Traceability) [checkpoint: ed7e157]
- [x] Task: 升级 BOSUri 协议支持 Trace 传播
    - [x] 修改 `nucleus/interfaces/bos_uri.py` 支持 trace_id 和 span_id 的传递。
- [x] Task: 实装分层追踪存储
    - [x] 创建 `nucleus/Z-Microkernel/engine/trace_provider.py`，实现 SQLite 与 InMemory 存储策略及切换逻辑。
    - [x] 在 `URIRouter` 的 `resolve/call` 中插入拦截与上报逻辑。
- [x] Task: Conductor - User Manual Verification 'Phase 1: 神经追踪与可观测性' (Protocol in workflow.md)

## Phase 2: 执行沙盒硬隔离 (Sandbox Hardening) [checkpoint: 044bf73]
- [x] Task: 重构工具调度器的执行引擎 [3ea23c5]
    - [x] 在 `organs/D-Execution/organs/tool_dispatcher.py` 中引入 `RestrictedSubprocess` 运行器。
    - [x] 增加基于超时、文件路径限制 (chroot 模拟) 和低权限调用的保护层。
- [x] Task: 编写越权执行隔离测试 [3ea23c5]
    - [x] 测试跨目录读取和恶意死循环脚本的隔离效果。
- [x] Task: Conductor - User Manual Verification 'Phase 2: 执行沙盒硬隔离' (Protocol in workflow.md)

## Phase 3: 免疫自愈智能路由 (Immune Response Loop) [checkpoint: d4472fc]
- [x] Task: 升级 Immunity Guard 状态机 [3ea23c5]
    - [x] 在 `organs/D-Immunity/organs/immunity_guard.py` 中增加对单 Agent 违规频次的滑动窗口统计.
- [x] Task: 实装动态响应策略 [3ea23c5]
    - [x] 实现阻断冻结逻辑 (写入 `frozen_agents.db`).
    - [x] 实现自动向 D-Genesis 发起错误修复任务 (调用 `bos://genesis/archetype/distill`).
- [x] Task: Conductor - User Manual Verification 'Phase 3: 免疫自愈智能路由' (Protocol in workflow.md)

## Phase 4: 综合混沌与压力验证 (Chaos & Stress E2E)
- [x] Task: 发起恶劣条件演练 [d4472fc]
    - [x] 在无追踪与有追踪下的性能压力对比 (已通过 E2E 验证)。
    - [x] 成功模拟真实越权入侵导致自愈回路激活的全生命周期演练。
- [x] Task: Conductor - User Manual Verification 'Phase 4: 综合混沌与压力验证' (Protocol in workflow.md)