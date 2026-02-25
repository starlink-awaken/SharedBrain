# Implementation Plan: Sovereign Governance & Maintenance System (SGMS)

## Phase 1: Infrastructure Integration & Unified Interface (L0-L2)
- [ ] Task: Consolidate Governance Scripts into Bridge Interface
    - [ ] 集成 `synapse.py` 的 search/health 能力到 `brain` 核心类。
    - [ ] 集成 `ils_core.py` 的拦截逻辑，确保 `ask` 指令通过治理门槛。
    - [ ] 集成 `gardener.py` 的自愈接口。
- [ ] Task: Implement TraceID-based Audit Logging
    - [ ] 编写测试：验证 Event Bus 消息是否包含唯一的 TraceID 和有效签名。
    - [ ] 实现审计日志持久化到 SQLite 的逻辑。
- [ ] Task: Conductor - User Manual Verification 'Phase 1' (Protocol in workflow.md)

## Phase 2: Proactive Defense & Automated Interception (L3)
- [ ] Task: Develop Semantic Intent Interceptor
    - [ ] 编写测试：模拟高风险指令（如删除核心元文件），验证拦截触发。
    - [ ] 实现基于 `Pro-GENE` 意图解析引擎的动态拦截器。
- [ ] Task: Enhance FileSystemGuardian (Strong Monitoring)
    - [ ] 编写测试：验证磁盘非预期变更后的自动检测能力。
    - [ ] 实现 `gardener.py` 的实时监控模式，与 ILS 回滚逻辑挂钩。
- [ ] Task: Conductor - User Manual Verification 'Phase 2' (Protocol in workflow.md)

## Phase 3: Intelligent Repair & Evolutionary Loop (L4)
- [ ] Task: Build LLM-powered Auto-Repair Engine
    - [ ] 编写测试：给定一段带有命名违规和断链的文本，验证修正结果。
    - [ ] 实现 Level 2 智能修正逻辑：自动重命名文件并全局更新引用。
- [ ] Task: Implement Anomaly-to-GENE Extraction
    - [ ] 实现从拦截/修复日志中自动提炼治理原则的逻辑。
    - [ ] 自动化生成 GENE 补丁并存入 `GeneRegistry`。
- [ ] Task: Conductor - User Manual Verification 'Phase 3' (Protocol in workflow.md)

## Phase 4: Observability & Dashboard Visualization (UI)
- [ ] Task: Develop Real-time Governance Dashboard
    - [ ] 在 Next.js 仪表盘中添加“治理流”组件，展示实时拦截记录。
    - [ ] 集成 `synapse.py` 的健康指标到 UI 视图。
- [ ] Task: Conductor - User Manual Verification 'Phase 4' (Protocol in workflow.md)
