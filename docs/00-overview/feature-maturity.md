---
Authority: docs/AGENTS.md
---

---
Version: 1.0.0
---

---
Status: ACTIVE
---

---
Type: Unknown
---

---
Owner: '@Unassigned'
---

---
Version: 1.0.0
---

---
Type: Document
Status: ACTIVE
Layer: L4
Summary: Feature maturity matrix - track implementation status and usage recommendations
Tags:
- maturity
- stability
- transparency
Authority: docs/AGENTS.md
---

## 0. 形式化摘要 ≝

```logic
Document(Name) :
    Define(Goal)    : [待补充 - 一句话描述文档目标]
    Define(Scope)   : [待补充 - 适用范围]
□ (Success_Criteria)
Constraint: "[!!]" (关键约束)
```

## 🤖 AI Semantic Context

> **AI 指引**: [待补充 - AI 应如何理解和使用此文档]
>
> **使用时机**:
> 1. [场景 1 - 待补充]
> 2. [场景 2 - 待补充]
>
> **禁止行为**:
> - [禁止事项 1 - 待补充]



# 功能成熟度矩阵 (Feature Maturity Matrix)

> 本文档记录各功能模块的实现成熟度，帮助用户了解哪些功能可以安全使用，哪些功能仍在开发中。

## 成熟度级别说明

| 级别 | 状态 | 含义 | 使用建议 |
|------|------|------|----------|
| ✅ Stable | 生产可用 | 经过充分测试, API 稳定, 生产环境可放心使用 | 可用于生产环境 |
| 🔶 Beta | 测试中 | 基本功能完整, 但可能有 API 变更 | 测试环境可使用, 反馈问题 | 用于测试和预生产环境 |
| 🟡 Alpha | 开发中 | 核心功能可用, 但接口可能大幅变更 | 仅限开发测试 | 仅供参考, 不建议生产使用 |
| 🔵 Planned | 计划中 | 尚未实现, 仅在路线图中 | 不可用 | 用于了解未来规划 |

---

## D-Domain 成熟度矩阵

| 模块 | 成熟度 | 说明 |
|------|--------|------|
| **D-Execution** | | |
| 任务生命周期管理 | ✅ Stable | 完整的任务创建、提交、取消、状态查询 |
| URI Router | 🔶 Beta | 基本路由功能可用, IURIRouter 接口有 NotImplementedError 待实现 |
| Worker Pool | ✅ Stable | 动态工作进程池管理完善 |
| LLM Provider | ✅ Stable | 多模型支持 (Anthropic/OpenAI/Gemini/Ollama) |
| Symphony Protocol | 🔶 Beta | 4 阶段协同框架完成, 细节仍在优化 |
| KiroAdapter | 🟡 Alpha | A2A 适配器核心方法 (deliver_task/poll_response) 未实现 |
| **D-Memory** | | |
| HoloMemory API | ✅ Stable | 工作记忆和长期记忆 API 稳定 |
| FactGraph | ✅ Stable | 结构化事实图谱功能完善 |
| 语义搜索 | 🟡 Alpha | 基本功能可用, 性能优化中 |
| NKS (Neural Knowledge Store) | 🔶 Beta | AST 提取和图谱功能可用, 性能待优化 |
| **D-Economy** | | |
| EU Ledger | ✅ Stable | 能量单位追踪完整 |
| Nectar Market | ✅ Stable | 奖励分配机制完善 |
| Utility Scorer | ✅ Stable | 效用评分功能完善 |
| **D-Immunity** | | |
| RBAC | ✅ Stable | 角色权限控制完善 |
| Audit Ledger | ✅ Stable | 审计日志功能稳定 |
| 威胁检测 | 🟡 Alpha | 基本检测功能可用, 规则仍在丰富 |
| Plugin Sandbox | 🔶 Beta | 沙盒隔离功能可用, 资源限制仍在完善 |
| **D-Gateway** | | |
| MCP Server | ✅ Stable | MCP 协议实现完整 |
| P2P Discovery | 🟡 Alpha | 基本发现功能可用, 验证机制仍在开发 |
| Federation Router | 🟡 Alpha | 跨节点路由功能基础可用, 稳定性待验证 |
| **D-Genesis** | | |
| Organ Incubator | ✅ Stable | 器官孵化功能完善 |
| Evolution Scheduler | 🟡 Alpha | 基本调度功能可用, 学习算法仍在开发 |
| MEMRL Engine | 🟡 Alpha | Q-Learning 框架完成, 算法仍在优化 |

---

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

---

## API 端点成熟度

| 模块 | 成熟度 | 说明 |
|------|--------|------|
| **核心 API** | | |
| `/health` | ✅ Stable | 健康检查端点稳定 |
| `/task/*` | ✅ Stable | 任务相关 API 稳定 |
| `/memory/*` | 🔶 Beta | 记忆 API 基本稳定, 性能待优化 |
| `/economy/*` | ✅ Stable | 经济 API 稳定 |
| **MCP 工具** | | |
| `call_bos_uri` | ✅ Stable | BOS-URI 调用工具稳定 |
| `query_memory` | 🔶 Beta | 记忆查询工具可用 |
| `store_memory` | 🔶 Beta | 记忆存储工具可用 |
| `nks_*` | 🟡 Alpha | NKS 相关工具仍在开发 |

---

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

---

## 贡献指南

如果您发现某个功能的实际成熟度与本文档不符, 请通过以下方式更新:
1. 在 GitHub Issues 中报告
2. 提交 PR 更新本文档
3. 在代码中添加成熟度注解

---

**维护者**: 产品团队 | **更新频率**: 每个里程碑后
