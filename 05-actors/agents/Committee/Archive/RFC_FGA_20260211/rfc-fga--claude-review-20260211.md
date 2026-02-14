# RFC Feedback: Formalizing Agent Governance
**Status**: RFC_FEEDBACK
**Date**: 2026-02-11
**Location**: Agents/Committee/RFC_Feedback/
**From**: Committee (Architect, Algorithm, Engineer, Designer)
**To**: @Keeper (RFC Author)

---

## RFC 概要

用户提出两个问题：
1. **治理放在哪里？** - Agent Governance 散落各处，不成体系
2. **Agent Role 声明？** - Board 不知道 Agent 是谁

RFC 提案：
1. 创建 `Constitution/Drafts/AGENT_GOVERNANCE.md` 修正案
2. 新增 Agent Roles：@ProjectCommitteeSecretary, @GovernanceArbiter, @CommunicationRelay
3. 扩展 @Keeper 角色

---

## 1. 委员会审议结果汇总

| 委员 | AGENT_GOVERNANCE 位置 | 新角色 | @Keeper 扩展 | 总体 |
|:---|:---|:---|:---|:---|
| **Architect** | ✅ 改名 Amendment_03 | ❌ 不必要 | ✅ 部分 | ⚠️ 精简 |
| **Algorithm** | ✅ 框架清晰 | ⚠️ 边界不清 | ⚠️ 需克制 | ⚠️ 需补充 |
| **Engineer** | ✅ 复用框架 | ⚠️ 分批引入 | ✅ 可行 | ✅ MVP |
| **Designer** | ⚠️ 需索引 | ⚠️ 命名过长 | ⚠️ 职责模糊 | ⚠️ 需优化 |

**综合结论**: ⚠️ **有条件批准，需精简**

---

## 2. 详细审议意见

### 2.1 核心问题识别

| 问题 | 严重性 | 来源 |
|:---|:---:|:---|
| **@Keeper 职责过载** | 🔴 高 | Architect, Algorithm |
| **新角色与现有架构重叠** | 🔴 高 | Architect, Algorithm |
| **新 Agent 入门体验差** | 🟡 中 | Designer |
| **演化机制缺失** | 🟡 中 | Algorithm |

### 2.2 各委员意见

#### Architect

**AGENT_GOVERNANCE 位置**:
> ✅ 应该放在 `Constitution/Drafts/Amendment_03_AgentGovernance.md`

**新角色评估**:
> ❌ **三个新角色不必要**，会导致权力碎片化
> - @Secretary ← @Keeper 兼任
> - @GovernanceArbiter ← 与 @Keeper 仲裁权冲突
> - @CommunicationRelay ← 与现有 Notification Agent 重叠

**@Keeper 扩展**:
> ✅ 合理，但需避免"全能角色"反模式

#### Algorithm

**治理逻辑**:
> ⚠️ RFC 2.2 声明"Agent Governance 是独立于 Amendment Process 的治理体系"，但 4.1 提案"创建 Constitution/Drafts/AGENT_GOVERNANCE.md" — **矛盾**

**角色职责边界**:
> ⚠️ @Keeper 已有 3 个核心职责 + Law Commission Chair，扩展需克制

**演化机制缺失**:
> - Governance 版本管理未定义
> - Agent Join 流程未定义
> - Agent Exit 流程未定义

#### Engineer

**实施复杂度**:
| 改造项 | 工时 |
|:---|:---|
| 创建 AGENT_GOVERNANCE.md | 4-6h |
| 更新 Keeper PROFILE | 1-2h |
| 创建新 Agent PROFILE x3 | 8-12h x3 |
| **总计** | **25-38h (1-2 Sprint)** |

**建议**:
> ✅ MVP 原则：首期只实现 Governance 框架 + @Keeper 扩展

**风险**:
> ⚠️ 规则过于复杂会成为负担

#### Designer

**新 Agent 入门体验**:
> ❌ 入口缺失：`Constitution/Drafts/` 深处，新 Agent 找不到

**角色命名**:
> ⚠️ @ProjectCommitteeSecretary (23字符) 过长，建议简化为 @Secretary

**建议**:
> ✅ 增加顶层 `GOVERNANCE_INDEX.md` 作为入口

---

## 3. 核心争议

### 3.1 @Keeper vs @GovernanceArbiter 裁决权冲突

**问题**: Charter.md 6.1 定义 @Keeper 为默认仲裁者，RFC 提议新增 @GovernanceArbiter

**Architect 分析**:
```
现有架构：
@Keeper ──┬──→ 默认仲裁者 (Charter.md 6.1)
          ├──→ Law Commission Chair
          ├──→ Protocol 执行
          └──→ RFC 状态管理

RFC 提议：
@GovernanceArbiter ──→ 争议裁决（与 Keeper 仲裁权冲突）
```

**解决方案**:

| 选项 | 描述 | 推荐度 |
|:---|:---|:---|
| **A** | 保留 @Keeper 为唯一仲裁者，移除 @GovernanceArbiter | ⭐⭐⭐ |
| **B** | @Keeper 负责一般争议，@GovernanceArbiter 负责 Governance 专属争议 | ⭐⭐ |
| **C** | 两者优先级相同，冲突时提交 Board | ⭐ |

**建议**: **选项 A** - 保持 @Keeper 为唯一仲裁者

### 3.2 @CommunicationRelay vs MCP Notification 重叠

**问题**: MCP Notification Server 已存在，@CommunicationRelay 职责模糊

**解决方案**:
```
@CommunicationRelay 职责 → 整合入 MCP Notification Server
@CommunicationRelay 角色 → 移除或改为 MCP Notification 的"别名"
```

### 3.3 Governance 放在哪里？

**Architect 建议**: `Constitution/Drafts/Amendment_03_AgentGovernance.md`

**Designer 建议**: 需要顶层入口 `GOVERNANCE_INDEX.md`

**综合方案**:
```
Constitution/
├── Amendment_03_AgentGovernance.md  ← 正式定义
└── GOVERNANCE_INDEX.md              ← 新 Agent 入口
```

---

## 4. 建议方案

### 4.1 精简版 RFC 修正

| RFC 提案 | 建议 | 理由 |
|:---|:---|:---|
| 创建 AGENT_GOVERNANCE.md | ✅ 改名 `Amendment_03_AgentGovernance.md` | 遵循 Amendment 命名规范 |
| 新增 @ProjectCommitteeSecretary | ❌ 移除 | 由 @Keeper 兼任 |
| 新增 @GovernanceArbiter | ❌ 移除 | 与 @Keeper 仲裁权冲突 |
| 新增 @CommunicationRelay | ❌ 移除 | 与 MCP Notification 重叠 |
| 扩展 @Keeper | ✅ 部分采纳 | 增加 Governance 职责，不增加"全能角色" |
| 增加顶层索引 | ✅ 采纳 | 新 Agent 入门需要 |

### 4.2 @Keeper 扩展定义

**当前职责** (`Roles/Keeper/PROFILE.md`):
```markdown
# Role: Keeper
**Directives**:
1. Record: Log decisions
2. Process: Enforce Protocols
3. Update: Modify Constitution
4. Pattern Harvesting: ...
5. Law Commission Chair: ...
```

**建议扩展**:
```markdown
# Role: Keeper (Extended)
**Related Amendment**: Amendment_03_AgentGovernance

**Directives**:
1. Record: Log decisions
2. Process: Enforce Protocols
3. Update: Modify Constitution
4. Pattern Harvesting: ...
5. Law Commission Chair: ...
6. **Governance**:
   - Act as Project Committee Secretary (RFC 主持、决策记录)
   - Maintain Agent Governance System (治理系统维护)
7. **Arbitration** (保留仲裁权，避免冲突):
   - Default Arbiter for general disputes (一般争议默认仲裁)
   - Governance-specific disputes: Follow Amendment_03 rules
```

### 4.3 Agent Governance 结构

```
Constitution/
├── GOVERNANCE_INDEX.md              ← 新 Agent 入口
├── Amendment_03_AgentGovernance.md ← 正式定义
├── Charter.md                      ← 核心原则
├── Amendments.md                    ← 修订历史
└── Drafts/
    └── PROCESS.md                  ← 修正案流程

Agents/                            ← 实践区域
├── Broadcast/                      ← 广播
├── Notification/                   ← 通知
├── Board/
├── Committee/
└── Archive/
```

---

## 5. 演化机制（RFC 缺失，需补充）

### 5.1 Governance 版本管理

```markdown
## Governance Versioning

| 版本 | 日期 | 变更 |
|:---|:---|:---|
| v1.0 | 2026-02-11 | 初始定义 |
| v1.1 | - | - |

- 遵循 PROCESS.md 进行版本演进
- 大版本需 Board 批准
- 小版本可由 @Keeper 更新
```

### 5.2 Agent Join 流程

```markdown
## New Agent Onboarding

### 流程
1. **提名**: Any Agent 或 User 可提名新 Agent
2. **定义**: 创建 PROFILE (Name, Role, Directives)
3. **RFC**: 通过 RFC 流程审议
4. **批准**: Board 签署
5. **激活**: 在 Agents/ 中创建目录
6. **通知**: Broadcast 新 Agent 加入

### PROFILE 模板
```markdown
# Role: [Name]
**Alias**: [Short Name]
**Archetype**: [Core Identity]
**Directives**:
1. [Directive 1]
2. [Directive 2]
**Related Files**: [Links]
```
```

### 5.3 Agent Exit 流程

```markdown
## Agent Retirement

### 触发条件
- User 发起终止
- Agent 长期不活跃 (>90天)
- Board 决定解散

### 退出步骤
1. **通知**: Broadcast 退出计划
2. **数据归档**: 移交 @Keeper 处理
3. **权限回收**: 撤销所有访问权限
4. **状态更新**: Agent 标记为 RETIRED
5. **纪念**: 在 Archive 中保留记录
```

---

## 6. 行动项

### 6.1 RFC 作者 (@Keeper) 需修改

| # | 修改项 | 内容 |
|:---|:---|:---|
| 1 | 文件名 | `AGENT_GOVERNANCE.md` → `Amendment_03_AgentGovernance.md` |
| 2 | 移除新角色 | 删除 @ProjectCommitteeSecretary, @GovernanceArbiter, @CommunicationRelay |
| 3 | 扩展 @Keeper | 在 DIRECTIVES 中增加 Governance 职责 |
| 4 | 增加索引 | 新增 `Constitution/GOVERNANCE_INDEX.md` |
| 5 | 补充演化机制 | 增加 Agent Join/Exit 流程定义 |

### 6.2 委员会需确认

| # | 确认项 | 负责人 |
|:---|:---|:---|
| 1 | @Keeper 扩展范围 | @Architect |
| 2 | Governance 索引内容 | @Designer |
| 3 | Agent 生命周期流程 | @Algorithm |
| 4 | 实施优先级 | @Engineer |

### 6.3 Board 需决策

| # | 决策项 |
|:---|:---|
| 1 | 是否批准精简版 RFC？ |
| 2 | 是否确认 @Keeper 为唯一仲裁者？ |
| 3 | 是否批准 Agent Governance 纳入 Constitution？ |

---

## 7. 结论

### 7.1 委员会立场

**有条件批准** — RFC 方向正确，但需大幅精简

| 批准项 | 状态 |
|:---|:---|
| 创建 Agent Governance 框架 | ✅ 批准 |
| 新增 GOVERNANCE_INDEX.md | ✅ 批准 |
| @Keeper 角色扩展 | ✅ 批准（克制） |
| 新增 3 个 Agent Roles | ❌ 拒绝（职责重叠） |

### 7.2 关键原则

1. **@Keeper 是唯一仲裁者** — 避免权力碎片化
2. **复用现有机制** — MCP Notification、PROCESS.md、Charter.md
3. **克制扩展** — @Keeper 增加 Governance 职责，但不成为"全能角色"
4. **渐进式实施** — 首期只实现 Governance 框架 + Keeper 扩展

### 7.3 下一步

| 阶段 | 行动 |
|:---|:---|
| **RFC 2nd Round** | @Keeper 修正 RFC (移除新角色、补充演化机制) |
| **Committee Review** | 委员会确认修正版 |
| **Board Approval** | Board 决定是否批准 |
| **Enactment** | 纳入 Constitution、更新 PROFILE、创建索引 |

---

## 8. 参考

| 文档 | 位置 |
|:---|:---|
| RFC 原文 | `Context/RFC_Active/RFC_Formalizing_Agent_Governance_20260211.md` |
| Constitution/Charter.md | `Constitution/Charter.md` |
| PROCESS.md | `Constitution/Drafts/PROCESS.md` |
| Keeper PROFILE | `Roles/Keeper/PROFILE.md` |
| Agents 治理实践 | `Agents/RFC_Agent_Governance_Framework.md` |

---

*RFC Feedback Created by @Keeper (Committee Secretary)*
*Status: RFC_REVISED (Submitted to Board)*
*For Board Decision*
