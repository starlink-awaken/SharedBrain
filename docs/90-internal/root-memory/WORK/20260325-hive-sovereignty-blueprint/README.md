---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# 20260325 Hive Sovereignty Blueprint Recovery

## 1. 这份文件是干什么的

这是 SharedBrain “蜂巢数字生命协议”工作的恢复记忆文件。  
当更换电脑、切换会话、或重新启动 Codex/Agent 后，应先阅读本文件，再阅读完整蓝图：

- `/Volumes/Work/Workspace/SharedBrain/docs/plans/2026-03-25-hive-sovereignty-blueprint-design.md`

## 2. 本次工作已经确认的结论

### 核心判断

SharedBrain 不应该另起炉灶，而应在现有 B-OS 架构之上，增加一层上位的“蜂巢数字生命组织协议”。

### 双轨方案

- 兼容轨：最大化兼容现有 `docs/archive/root_cleanup_20260428/SOUL.md`、`nucleus/`、`organs/D-*`、`role/worker/swarm/eventbus`
- 终局轨：定义未来标准对象模型，包括 `HiveNode`、`SovereigntyTree`、`AssemblyTemplate`、`MountSet`、`RunModeBinding`

### 三种运行模式

- 附身模式：外部 AgentCLI 成为意识宿主
- 自身模式：项目自己运行，内置/外接 LLM
- 群体模式：项目调度 CLI/MCP/A2A/worker/synapse 协作

### 驾驶舱模式

Prime 通过附身模式进入系统，并以高权限视角操控群体模式。

## 3. 当前项目复评结论

项目已经有真实骨架，不是纯概念：

- `docs/archive/root_cleanup_20260428/SOUL.md` 已支持主权和数字生命叙事
- PRD 已明确附身模式、蜂群任务模式、MCP、角色、记忆、能量、审计
- `PossessionManager / WorkerContext / Hatcher / EventBus / DomainCapabilityCatalog / MemoryExcretionBridge` 已构成基础运行链

但当前仍缺：

- 统一对象模型
- 主权链与运行时身份统一协议
- 正式挂载协议
- 三模式统一运行协议
- 企业级持续迭代机制

## 4. 终局对象模型

未来核心对象：

- `HiveNode`
- `SovereigntyLink`
- `AssemblyTemplate`
- `MountSet`
- `RunModeBinding`
- `LineageRecord`
- `GovernanceEnvelope`

## 5. 四类挂载

- 记忆挂载
- 设定挂载
- 技能挂载
- 工具挂载

原则：

- 节点最小化
- 权威源单一
- 能力可替换
- 默认最低必要加载

## 6. 主权树

第一版主权树建议：

- Prime 根主权
  - 数字分身
  - 数字管家
  - 工作域子树
  - 家庭域子树
  - 蜂后体系

家庭扩展采用“家庭中枢 + 多成员子蜂巢”模式。

## 7. 6 条分化规则

1. 只有主权节点和蜂后体系能分化新节点
2. 每个新节点必须有明确父节点
3. 继承的是授权视图不是全量原始记忆
4. 横向协作不改变主权归属
5. 高风险节点必须可冻结、降级、回收
6. 任何分化都必须保留谱系记录

## 8. 实施 Program

- Program A：Identity & Sovereignty
- Program B：Mount & Memory
- Program C：Collective Runtime
- Program D：Evolution & Governance

## 9. 固定工作机制

以后相关迭代必须遵守：

- 四层文档治理：Constitution / Strategy / Blueprint / Implementation
- 三类变更入口：RFC / ADR / Track Plan
- 五道阶段门禁：Blueprint / Architecture Review / Implementation Readiness / Verification / Operations Readiness
- 固定职责矩阵：Prime / Chief Architect / Track Owner / Domain Owner / Governance Owner / Operations Owner / Documentation Steward

## 10. 下次继续时应该先做什么

优先阅读：

1. 本恢复记忆文件
2. 蓝图文档
3. 实施计划：
   - `/Volumes/Work/Workspace/SharedBrain/docs/plans/2026-03-25-hive-sovereignty-implementation-plan.md`

然后按顺序继续：

1. 补 `Node Identity Contract`
2. 补 `Sovereignty & Possession Contract`
3. 补 `Memory Mount Contract`
4. 补 `Role / Skill / Tool Assembly Contract`
5. 补 `Collective Runtime Contract`

## 11. 重要提醒

这项工作第一阶段不是直接造很多数字分身，而是先建立稳定的：

- 主权树
- 对象模型
- 三模式协议
- 挂载协议
- 治理机制
- 文档与实施闭环

没有这套底层约束，蜂巢规模一上来就会失控。
