---
Type: State
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Layer: L1
Summary: Feature maturity matrix tracking supported, beta, and planned SharedBrain B-OS capabilities.
Tags:
- maturity
- stability
- transparency
---

## 0. 形式化摘要 ≝

```logic
Document(FeatureMaturityMatrix) :
    Define(Goal)    : 对外透明展示功能成熟度与使用建议
    Define(Scope)   : CLI 能力、核心域能力、生产 / 测试 / 开发建议
□ (Maturity_Transparent ↔ Users_can_distinguish_stable_beta_and_planned_surfaces)
Constraint: "[!!] Maturity claims must stay aligned with tests, demos, and current docs"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当需要回答“这个功能现在能不能用”时使用本页，但要与 README、tests、demo 交叉验证。
>
> **使用时机**:
> 1. 对外说明功能成熟度时
> 2. 评估稳定 / beta / alpha 边界时
>
> **禁止行为**:
> - 不要把 Planned 或 Alpha 功能描述成生产就绪



# 功能成熟度矩阵 (Feature Maturity Matrix)

> 本文档记录各功能模块的实现成熟度，帮助用户了解哪些功能可以安全使用，哪些功能仍在开发中。

## 成熟度级别说明

| 级别 | 状态 | 含义 | 使用建议 |
|------|------|------|----------|
| ✅ Stable | 生产可用 | 经过充分测试, API 稳定, 生产环境可放心使用 | 可用于生产环境 |
| 🔶 Beta | 测试中 | 基本功能完整, 但可能有 API 变更 | 测试环境可使用, 反馈问题 | 用于测试和预生产环境 |
| 🟡 Alpha | 开发中 | 核心功能可用, 但接口可能大幅变更 | 仅限开发测试 | 仅供参考, 不建议生产使用 |
| 🔵 Planned | 计划中 | 尚未实现, 仅在路线图中 | 不可用 | 用于了解未来规划 |
## CLI 命令成熟度

| 模块 | 成熟度 | 说明 |
|------|--------|------|
| **系统管理** | | |
| `bos init` | ✅ Stable | 工作空间初始化功能完善 |
| `bos status` | ✅ Stable | 系统状态查询稳定 |
| `bos health` | ✅ Stable | 健康检查功能完善 |
| `bos daemon start` | ✅ Stable | 一键启动守护进程 |
| `bos doctor` | ✅ Stable | 系统诊断功能完善 |
| **任务管理** | | |
| `bos task list` | ✅ Stable | 任务列表查询稳定 |
| `bos task submit` | 🔶 Beta | 任务提交功能可用, 参数仍在优化 |
| `bos task status` | ✅ Stable | 任务状态查询稳定 |
| **知识管理** | | |
| `bos memory query` | 🔶 Beta | 知识查询功能可用, 性能待优化 |
| `bos memory tiers` | ✅ Stable | 记忆层级状态查询稳定 |
| **群体监控** | | |
| `bos swarm radar` | ✅ Stable | Worker 监控功能完善 |
| `bos swarm nodes` | 🟡 Alpha | 节点发现功能基础可用 |
| `bos swarm halt` | ✅ Stable | 紧急停止功能完善 |
## 使用建议

### 生产环境推荐
以下功能可在生产环境放心使用:
- ✅ 任务生命周期管理 (D-Execution)
- ✅ 能量经济系统
- ✅ 审计和权限控制
- ✅ MCP Server 基础功能
- ✅ 所有 CLI 知询命令

### 测试环境推荐
以下功能可在测试环境使用:
- 🔶 跨节点联邦功能
- 🔶 讲记忆语义搜索
- 🔶 知识图谱高级功能
- 🔶 Sandbox 资源限制

### 开发中功能
以下功能仅供开发测试, 不建议生产使用:
- 🟡 分布式节点发现
- 🟡 强化学习引擎 (MEMRL)
- 🟡 语义搜索优化
- 🟡 NKS 高级 API

### 计划中功能
以下功能尚未实现:
- 🔵 自主演化决策
- 🔵 跨节点一致性协议
- 🔵 高级威胁检测规则
**维护者**: 产品团队 | **更新频率**: 每个里程碑后
