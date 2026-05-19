---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Implementation Plan: 全域体验升维与架构淬炼 (Omni-UX & Architecture Refinement)

## Phase 1: 基础设施层与 Lifecycle 淬炼 (Daemon & Init)
- [x] Task: 深入重构 `bos daemon` 和 `bos init`
    - 补全所有核心函数的 Type Hints。
    - 增强异常捕获，提供统一的 Hybrid UX (`--json` 与交互式 TUI 支持)。
    - 消除现有代码中的 `TODO`/`FIXME` 技术债。
- [x] Task: 编写与完善 Lifecycle 测试用例
    - 为冷启动和节点恢复场景编写自动化测试。
- [x] Task: Conductor - User Manual Verification 'Phase 1: 基础设施层与 Lifecycle 淬炼' (Protocol in workflow.md)

## Phase 2: 任务流转与群体智能优化 (Swarm & Task)
- [x] Task: 升级 `bos task` 与 `bos vision` 交互
    - 细化任务状态流转的 CLI 输出，确保在交互模式下具备美学反馈。
    - 增强容错机制：当任务提交失败时提供 "Did you mean?" 或诊断建议。
- [x] Task: 补充 Swarm 层自动化测试
    - 覆盖任务提交、失败自愈、状态查询的单元与集成测试。
- [x] Task: Conductor - User Manual Verification 'Phase 2: 任务流转与群体智能优化' (Protocol in workflow.md)

## Phase 3: 记忆联结与生态拓展 (Memory & Ecosystem)
- [x] Task: 优化 `bos memory`, `bos mcp` 与 `bos plugin`
    - 统一指令的帮助文档（Epianalysis/logs/Examples），维持生物学隐喻（如突触、神经元）。
    - 确保查询结果和插件列表完美支持 `--json` 输出。
- [x] Task: 补充 Memory 与 Ecosystem 层自动化测试
    - 验证 CRDT 联邦同步状态反馈以及 MCP 服务生命周期的鲁棒性。
- [x] Task: Conductor - User Manual Verification 'Phase 3: 记忆联结与生态拓展' (Protocol in workflow.md)

## Phase 4: 文档升维与架构对齐 (Documentation)
- [x] Task: 更新 `conductor/product.md` 与 `conductor/tech-stack.md`
    - 将本次混合 UX 范式与架构淬炼的成果写入产品定义与技术栈文档。
- [x] Task: 撰写/更新《B-OS 用户操作手册 (User Manual)》
    - 在 `docs/` 下整合所有 CLI 指令的最佳实践和错误恢复指南。
- [x] Task: 全量系统回归测试
    - 运行所有测试并确保 100% 通过。
- [x] Task: Conductor - User Manual Verification 'Phase 4: 文档升维与架构对齐' (Protocol in workflow.md)