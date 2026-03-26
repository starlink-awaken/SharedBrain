---
Type: Checklist
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-25'
Authority: docs/90-internal/governance/rfc/RFC-2026-005-Hive-Sovereignty-Operating-Model.md
Summary: Release readiness checklist for Hive Sovereignty changes before integration or rollout.
Tags:
- release
- readiness
- checklist
- sovereignty
- governance
---

# Hive Sovereignty Release Readiness Checklist

## 1. 适用范围

本清单适用于以下类型的改动进入共享分支、集成环境或生产发布前的收口检查：

- 主权协议
- 附身 / 驾驶舱 / 群体运行协议
- 角色模板 / 节点装配
- 记忆挂载 / 治理 / 谱系
- 外部 AgentCLI / MCP / A2A 接入协议

## 2. Blueprint Gate

- [ ] 关键术语已经在权威文档中冻结
- [ ] 当前阶段能力与终局愿景有清晰边界
- [ ] 新增协议文档已经写明目标、约束、非目标和成功标准

## 3. Architecture Review Gate

- [ ] 没有违反层级依赖方向
- [ ] 没有新增直接跨域硬耦合
- [ ] 新能力优先复用了现有器官、事件总线和接口层
- [ ] 对现有 `SOUL.md`、`nucleus/`、`organs/D-*` 的兼容影响已评估

## 4. Implementation Readiness Gate

- [ ] `tasks.md` 已同步当前状态
- [ ] 责任人、影响面、风险点已记录
- [ ] 至少有一个最小 contract test 证明行为边界
- [ ] 文档入口已建立，不依赖口头约定
- [ ] 如果涉及 Governance Cockpit 演示面，已同步 `docs/30-user-guides/36-governance-cockpit-demo.md`、`demos/README.md` 与 unified demo runner 入口

## 5. Verification Gate

- [ ] 相关单元测试已通过
- [ ] 相关文档守门测试已通过
- [ ] `ruff check` 已通过
- [ ] `context_compiler --validate` 已通过
- [ ] 剩余风险和未覆盖面已明确记录
- [ ] 如果涉及 Governance Cockpit 演示面，已验证 `python demos/tools/run_all_demos.py --list` 与 `python demos/tools/run_all_demos.py --only governance-cockpit`

## 6. Operational Readiness Gate

- [ ] 已定义降级路径
- [ ] 已定义冻结 / 回收或回滚路径
- [ ] 已补齐监控 / 审计 / 运行手册
- [ ] 新协议字段在日志、事件或上下文文件中可见

## 7. 发布结论

### 发布建议

- [ ] Ready
- [ ] Ready with Risk Acceptance
- [ ] Not Ready

### 风险接受记录

- 风险摘要：
- 接受人：
- 观察窗口：
- 回滚触发条件：

### 最终签字

- Prime / Product Sovereign:
- Chief Architect:
- Governance Owner:
- Operations Owner:
