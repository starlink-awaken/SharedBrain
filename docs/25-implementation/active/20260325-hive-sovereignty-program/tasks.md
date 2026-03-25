---
Type: Tasks
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-25'
Authority: docs/AGENTS.md
Summary: Task backlog for the Hive Sovereignty Program.
Tags:
- tasks
- backlog
- sovereignty
- hive
---

# Hive Sovereignty Program Tasks

## Phase 1 — 定义期

- [x] 完成当前实现复评
- [x] 完成双轨蓝图设计
- [x] 完成实施计划
- [x] 落盘恢复记忆
- [x] 创建 active program 入口
- [x] 创建 operating model RFC
- [ ] 冻结术语表
- [x] 建立 Node Identity Contract
- [x] 建立 Sovereignty & Possession Contract
- [x] 建立 Memory Mount Contract
- [x] 建立 Role / Skill / Tool Assembly Contract
- [x] 建立 Collective Runtime Contract

## Phase 2 — 收束期

- [x] 补齐 `WorkerContext` 治理字段设计
- [x] 补齐 `PossessionSession` 主权字段设计
- [x] 让 `RoleRegistry` 支持数字生命模板兼容解析
- [ ] 为 `DomainCapabilityCatalog` 增加治理元数据
- [x] 为 extension manifest 增加主权、风险、挂载信息
- [ ] 建立第一版 compatibility adapters

## Phase 3 — 编排期

- [ ] 定义 cockpit mode 运行协议
- [ ] 定义 collective runtime 编排契约
- [ ] 定义外部 AgentCLI / MCP / A2A onboarding 机制
- [ ] 定义节点装配流程
- [x] 定义 lineage record 结构

## Phase 4 — 治理期

- [x] 建立 freeze / downgrade / reclaim SOP（第一版 contract）
- [ ] 建立 release readiness checklist
- [ ] 建立 monitoring / audit / ops runbook
- [ ] 形成第一轮 quarterly review 模版

## 风险清单

- [ ] 现有 `RoleRegistry` 与数字分身模板格式分叉
- [ ] `PossessionManager` 仍以单会话 env 注入为主
- [ ] `WorkerContext` 治理字段不完整
- [ ] memory 层仍偏存储模型，不是主权视图模型
- [ ] extension/catalog 仍偏能力注册，不是节点治理注册

## 验收原则

- 不把终局愿景误写成当前已完成能力
- 不用大规模重构替代协议收束
- 每个阶段都必须有权威文档、测试策略和 gate 说明
