---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# 实施计划 (Implementation Plan): SharedBrain B-OS 全域演进端到端实装

## Phase 1: 法律蒸馏工程 (Law Distillation)
- [x] Task: 语义扫描与提炼 [c896893]
    - [x] 编写 `distill_legacy_laws.py` 使用 D-Genesis 提取旧法律核心条款
    - [x] 自动填充 `nucleus/Z-Core/L2-Law/distilled/` 中的五个 MD 协议
- [x] Task: 更新规则验证逻辑 [c896893]
    - [x] 修改 `rule_validator.py` 使其主要校验这五个主协议的完整性
- [x] Task: Conductor - User Manual Verification 'Phase 1: 法律蒸馏工程' (Protocol in workflow.md)

## Phase 2: “协作大合奏”验证 (The Grand Symphony)
- [x] Task: 构建高级 AST 合并器 [5614c9c]
    - [x] 升级 `structural_merger.py` 以支持增量 AST 合并
- [x] Task: 模拟多 Agent 并发重构 [5614c9c]
    - [x] 编写测试脚本模拟 3 个 Agent 沙盒并发修改同一文件
    - [x] 验证多 Agent 变更无损收敛
- [x] Task: Conductor - User Manual Verification 'Phase 2: “协作大合奏”验证' (Protocol in workflow.md)

## Phase 3: 物理代谢实装 (Grounding Metabolism)
- [x] Task: 实装资源采集器 [3971e99]
    - [x] 在 `BaseMembrane` 中引入动态物理税计算
- [x] Task: 动态 EU 计费与熔断 [3971e99]
    - [x] 更新 `EnergyLedger` 实现 `Strict/Advisory` 模式
    - [x] 编写测试验证 EU 耗尽熔断
- [x] Task: Conductor - User Manual Verification 'Phase 3: 物理代谢实装' (Protocol in workflow.md)

## Phase 4: 最终系统连通性测试 (End-to-End Connectivity)
- [x] Task: 综合场景演练 [3971e99]
    - [x] 成功模拟“能量受限 -> 熔断 -> 补能 -> 成功合并”全周期
    - [x] 生成最终的全域演进运行报告
- [x] Task: Conductor - User Manual Verification 'Phase 4: 最终系统连通性测试' (Protocol in workflow.md)