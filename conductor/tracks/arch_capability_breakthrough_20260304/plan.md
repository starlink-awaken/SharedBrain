# 实施计划 (Implementation Plan): 架构能力突破 - 视界、智能、物理与代谢

## Phase 1: 视界突破 - 全息 TUI 面板 (Holographic TUI) [checkpoint: c5d726f]
- [x] Task: TUI 基础框架搭建 [3ea23c5]
    - [x] 引入 `textual` 依赖并在 `bin/devtools/health_dashboard.py` 中初始化应用。
    - [x] 布局设计：左侧菜单，右侧三分屏 (EU 账本、Trace 流、免疫日志)。
- [x] Task: 实时数据流接入 [3ea23c5]
    - [x] 开发数据库轮询机制，实时读取 SQLite `traces.db` 和 `audit_log.db`。
    - [x] 实现基于 `plotext` 的 EU 趋势折线图组件。
- [x] Task: Conductor - User Manual Verification 'Phase 1: 视界突破 - 全息 TUI 面板' (Protocol in workflow.md)

## Phase 2: 智能突破 - 真实自主演化 (True Genesis Loop) [checkpoint: 731c1e0]
- [x] Task: LLM 修复能力接入 [c254d1b]
    - [x] 在 `ArchetypeExtractor` 中调用 `SynapseHub` 生成 `diff.patch`。
- [x] Task: 动态风险合并网关 [c254d1b]
    - [x] 升级 `@Devil` 逻辑，根据拦截的 Threat Level 决定是自动调用 `StructuralMerger` 还是将补丁放入 Staging 并发出通知。
- [x] Task: Conductor - User Manual Verification 'Phase 2: 智能突破 - 真实自主演化' (Protocol in workflow.md)

## Phase 3: 物理突破 - 多脑互联 (Distributed HTTP Nodes) [checkpoint: 7f1a51e]
- [x] Task: HTTP RPC 中继器实装 [3ea23c5]
    - [x] 在 `nucleus/Z-Microkernel/engine/http_rpc_relay.py` 中实现 HTTP Client 转发。
    - [x] 更新 `URIRouter.resolve`，集成 `Discovery.lookup` 逻辑，实现透明代理转发。
- [x] Task: 跨进程连通性验证 [3ea23c5]
    - [x] 编写 `test_distributed_routing.py` 验证路由中继链.
- [x] Task: Conductor - User Manual Verification 'Phase 3: 物理突破 - 多脑互联' (Protocol in workflow.md)

## Phase 4: 代谢突破 - 数字遗忘引擎 (D-Excretion) [checkpoint: 77ed20d]
- [x] Task: 数据库与存储 GC [3ea23c5]
    - [x] 实现 `D-Excretion/organs/garbage_collector.py`。
    - [x] 编写 SQL 删除旧 Trace 记录，并成功验证 `.trash/` 物理打包逻辑.
- [x] Task: Conductor - User Manual Verification 'Phase 4: 代谢突破 - 数字遗忘引擎' (Protocol in workflow.md)