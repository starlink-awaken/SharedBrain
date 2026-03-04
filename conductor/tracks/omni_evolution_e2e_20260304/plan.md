# 实施计划 (Implementation Plan): SharedBrain B-OS 全域演进端到端实装

## Phase 1: 法律蒸馏工程 (Law Distillation)
- [ ] Task: 语义扫描与提炼
    - [ ] 编写 `distill_legacy_laws.py` 使用 D-Genesis 提取旧法律核心条款
    - [ ] 自动填充 `nucleus/Z-Core/L2-Law/distilled/` 中的五个 MD 协议
- [ ] Task: 更新规则验证逻辑
    - [ ] 修改 `rule_validator.py` 使其主要校验这五个主协议的完整性
- [ ] Task: Conductor - User Manual Verification 'Phase 1: 法律蒸馏工程' (Protocol in workflow.md)

## Phase 2: “协作大合奏”验证 (The Grand Symphony)
- [ ] Task: 构建高级 AST 合并器
    - [ ] 升级 `structural_merger.py` 以支持简单的函数级 AST 合并
- [ ] Task: 模拟多 Agent 并发重构
    - [ ] 编写测试脚本模拟 3 个 Agent 沙盒并发修改同一文件
    - [ ] 触发 `Polishing` 阶段并验证 `@Devil` 审计决策
- [ ] Task: Conductor - User Manual Verification 'Phase 2: “协作大合奏”验证' (Protocol in workflow.md)

## Phase 3: 物理代谢实装 (Grounding Metabolism)
- [ ] Task: 实装资源采集器
    - [ ] 在 `BaseMembrane` 中引入 psutil 采集 CPU/内存指标
    - [ ] 在 `SynapseHub` 记录 Token 消耗并反馈至 Membrane
- [ ] Task: 动态 EU 计费与熔断
    - [ ] 更新 `EnergyLedger` 实现动态计费公式
    - [ ] 实现 `Strict` 与 `Advisory` 熔断开关
- [ ] Task: Conductor - User Manual Verification 'Phase 3: 物理代谢实装' (Protocol in workflow.md)

## Phase 4: 最终系统连通性测试 (End-to-End Connectivity)
- [ ] Task: 综合场景演练
    - [ ] 模拟一个“在能量受限情况下完成的自主演化任务”
    - [ ] 生成最终的全域演进运行报告
- [ ] Task: Conductor - User Manual Verification 'Phase 4: 最终系统连通性测试' (Protocol in workflow.md)