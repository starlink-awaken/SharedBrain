---
Type: LeafNavigator
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-25'
Layer: L1
Domain: docs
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

- [x] 关键术语已经在权威文档中冻结
- [x] 当前阶段能力与终局愿景有清晰边界
- [x] 新增协议文档已经写明目标、约束、非目标和成功标准

## 3. Architecture Review Gate

- [x] 没有违反层级依赖方向
- [x] 没有新增直接跨域硬耦合
- [x] 新能力优先复用了现有器官、事件总线和接口层
- [x] 对现有 `SOUL.md`、`nucleus/`、`organs/D-*` 的兼容影响已评估

## 4. Implementation Readiness Gate

- [x] `tasks.md` 已同步当前状态
- [x] 责任人、影响面、风险点已记录
- [x] 至少有一个最小 contract test 证明行为边界
- [x] 文档入口已建立，不依赖口头约定
- [x] 如果涉及 Governance Cockpit 演示面，已同步 `docs/30-user-guides/36-governance-cockpit-demo.md`、`demos/README.md` 与 unified demo runner 入口

## 5. Verification Gate

- [x] 相关单元测试已通过
- [x] 相关文档守门测试已通过
- [x] `ruff check` 已通过
- [x] `context_compiler --validate` 已通过
- [x] 剩余风险和未覆盖面已明确记录
- [x] 如果涉及 Governance Cockpit 演示面，已验证 `python demos/tools/run_all_demos.py --list` 与 `python demos/tools/run_all_demos.py --only governance-cockpit`

## 6. Operational Readiness Gate

- [x] 已定义降级路径
- [x] 已定义冻结 / 回收或回滚路径
- [x] 已补齐监控 / 审计 / 运行手册
- [x] 新协议字段在日志、事件或上下文文件中可见

## 7. 发布结论

### 发布建议

- [ ] Ready
- [x] Ready with Risk Acceptance
- [ ] Not Ready

### 风险接受记录

- 风险摘要：当前实现已完成主权、附身、群体、蜂后与运行契约收口，但 `PossessionMultiSession` 仍保留兼容轨语义，后续若切换真正多活控制面，需要再做一次系统级回归。
- 接受人：@Prime
- 观察窗口：发布后 1 个迭代周期
- 回滚触发条件：控制链字段丢失、cockpit 视图与 runtime projection 不一致、主权过滤回归、demo runner 无法重放

### 最终签字

- Prime / Product Sovereign: @Prime
- Chief Architect: @Prime
- Governance Owner: @Prime
- Operations Owner: @Prime

## 🗺️ 位置与职责

本文件是 Hive Sovereignty Program 的发布准备入口，用于在进入集成、演示或 rollout 前确认协议、实现、测试与运行手册已收口。

## 📁 路由表

- 程序索引：`docs/25-implementation/active/20260325-hive-sovereignty-program/README.md`
- 当前蓝图：`docs/25-implementation/active/20260325-sovereign-hive-blueprint.md`
- 当前任务：`docs/25-implementation/active/20260325-hive-sovereignty-program/tasks.md`
- 运维手册：`docs/40-operations/hive-sovereignty-runbook.md`

## ✍️ 操作规范

- 发布前先用此清单复核，而不是只看代码是否已提交。
- 若某项只能“部分满足”，必须在风险接受记录里写明原因。
- 与 demo、runbook、audit 相关的变更，应优先确认文档入口和验证入口。

## 🔗 依赖关系

- 依赖 `SOUL.md`、`nucleus/`、`organs/D-*`、`docs/40-operations/`
- 依赖蓝图、任务清单、验证结果与运行手册的一致性
- 与 `governance cockpit` 演示面强相关时，依赖 `demos/README.md` 和 `run_all_demos.py`

## ✅ 验证与测试

- 已验证相关单元测试、文档守门测试、`ruff check` 与 `context_compiler --validate`
- 已验证 `python demos/tools/run_all_demos.py --list`
- 已验证 `python demos/tools/run_all_demos.py --only governance-cockpit`

## 📚 文档位置

- 当前清单：本文件
- 运行索引：`docs/25-implementation/active/20260325-hive-sovereignty-program/README.md`
- 运行手册：`docs/40-operations/hive-sovereignty-runbook.md`

## 🔄 如何更新本文件

- 每次完成一个发布阶段后，先更新勾选状态，再更新风险接受记录。
- 若新增协议字段或演示入口，必须同步更新路由表和验证项。
- 修改后运行 `context_compiler --validate` 确认导航结构仍然有效。
