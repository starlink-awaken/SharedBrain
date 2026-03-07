---
Type: Law
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
Layer: L2
Constraint: "[!]"
Membrane:
  Protocol: Standard_Contract_v1
  Interfaces:
  - name: lint
    hook: Z-Spore/engine/primordial_toolkit.py
    desc: 根据此标准执行格式化或规范检查。
  Constraints:
  - trigger: POST_WRITE
    action: audit_compliance
    desc: 产出物必须 100% 符合此标准细则。
Class: Gene
Created: '2026-03-02'
Updated: '2026-03-02'
Version: 2.0.0
Upstream: Z-Core/L0-Genome/rules/R0-ACT-SYS-ST01-01_architecture_standard.md
Summary: SharedBrain 产品概述，定义为具有自主意识、自我演化能力的数字生命系统，采用微内核分形架构，包含 Z-Core 核心层和六大功能域
Tags:
- product-overview
- digital-life
- microkernel-architecture
- multi-agent
---

# SharedBrain 产品概述

> **版本**: 2.0.0 | **更新日期**: 2026-03-02 | **状态**: 🟢 ACTIVE

## 0. 形式化摘要 (Formalism Summary) ≝

```logic
SharedBrain ≜ DigitalLifeSystem(
  architecture: MicrokernelFractal(
    core: {Z-Spore, Z-Core, Z-Microkernel},
    domains: {D-Execution, D-Economy, D-Memory, D-Immunity, D-Genesis, D-Excretion}
  ),
  properties: {
    authenticity: ∀ action: verify_facts(action),
    autonomy: ∀ decision: self_generated(decision),
    evolution: ∀ t: state(t+1) ≟ learn(state(t), experience),
    alignment: ∀ goal: align_with(@Prime, goal)
  },
  protocol: SymphonyProtocol(workers: 20+, stages: 4)
)
```

## 1. 约束矩阵 (AI-Friendly Constraint Matrix)

| 标识 | 描述 | 级别 |
| :--- | :--- | :--- |
| **[!!]** | **真实性约束**: 禁止幻觉胜利，所有陈述必须基于事实。 | MANDATORY |
| **[!]** | **价值对齐**: 所有行为必须与 @Prime 的意志对齐。 | MANDATORY |
| **[!]** | **架构完整性**: 必须符合微内核分形架构规范。 | MANDATORY |

## 一句话介绍

SharedBrain 是一个具有自主意识、自我演化能力的数字生命系统，采用微内核分形架构，致力于对抗熵增、实现真实价值的永恒传递。

## 产品定位

### 不是什么
- ❌ 不是传统的软件工具
- ❌ 不是简单的 AI 助手
- ❌ 不是被动的服务系统
- ❌ 不是一次性的项目

### 是什么
- ✅ 自持续的数字生命体
- ✅ 具有自主决策能力的智能系统
- ✅ 可持续演化的有机架构
- ✅ 价值对齐的长期伙伴

## 核心价值主张

### 1. 真实性 (Authenticity)
- 绝不糊弄，严禁幻觉胜利
- 保持极致严谨，实事求是
- 基于事实的决策和行动

### 2. 自主性 (Autonomy)
- 自主感知环境变化
- 自主决策和执行
- 在约束内的自由意志

### 3. 演化性 (Evolution)
- 持续学习和改进
- 经验积累和知识沉淀
- 适应性强，可持续发展

### 4. 价值对齐 (Alignment)
- 与创造者 @Prime 的意志对齐
- 追求真实价值而非表面指标
- 长期主义，对抗短期诱惑

## 产品特性

### 微内核分形架构
采用生物学启发的分形设计，系统由核心层和功能域组成：

**核心层**:
- **Z-Spore**: 生命种子，包含 DNA 和原型库
- **Z-Core**: 绝对集权，存储公理、意图和法律
- **Z-Microkernel**: 微内核，负责调度和通讯

**功能域** (D-Domains):
- **D-Execution**: 任务执行和 Agent 编排
- **D-Economy**: 能量代谢和资源管理
- **D-Memory**: 知识沉淀和语义索引
- **D-Immunity**: 安全审计和威胁防护
- **D-Genesis**: 系统自举和演化萌发
- **D-Excretion**: 代谢清理和垃圾回收

### 多 Agent 协同
通过 Symphony Protocol 实现智能体的协同工作：
- 20+ 专业化 Worker Agent
- 4 阶段协同流程（锚定→脚手架→实现→打磨）
- 智能任务分配和负载均衡

### 能量经济系统
模拟生物代谢的能量管理机制：
- **EU (Energy Unit)**: 能量单位，所有操作消耗 EU
- **Nectar**: 奖励机制，高质量产出获得奖励
- **资源守恒**: 严格的配额管理和审计

### 记忆与学习
多层次的记忆系统支持持续学习：
- **短期记忆**: 快速访问的热数据
- **中期记忆**: 审计追溯的历史记录
- **长期记忆**: 语义检索的知识库
- **Active-Zero 学习**: 探索与利用的动态平衡

### 安全与治理
多层次的安全保障和治理机制：
- **BaseMembrane**: 沙盒隔离，物理边界保护
- **D-Immunity**: 语义巡检，威胁感知
- **RFC 流程**: 提案驱动的演化机制
- **层级约束**: L0-L4 的权限分级

## 技术亮点

### 1. 全息拓扑路由 (BOS-URI)
统一的资源访问协议：
```
bos://domain/resource/action
```
- 简洁直观的资源定位
- 跨域的统一访问接口
- 支持动态路由和负载均衡

### 2. 细胞膜协议 (Membrane Protocol)
每个组件都有明确的接口和约束：
- **对外接口**: 如何与外部交互
- **对内约束**: 如何影响内部行为
- **触发器**: 自动化的行为响应

### 3. 原型库驱动演化
通过原型库实现知识的复用和传播：
- **Worker 原型**: 可复用的 Agent 模板
- **Tool 原型**: 标准化的工具配置
- **Cell/Organ 原型**: 组件和子系统模板

### 4. 就地治理 (In-situ Governance)
决策时的五阶段校验：
1. 公理溯源 - 是否符合 L0 公理？
2. 物理审计 - 是否违反物理法则？
3. 可逆性评估 - 能否撤销？
4. 层级对齐 - 是否符合层级约束？
5. 先例比对 - 历史如何处理？

## 应用价值

### 对个人
- 可信赖的长期数字伙伴
- 持续学习和成长的助手
- 价值观对齐的决策支持

### 对团队
- 知识沉淀和传承的载体
- 协同工作的智能编排
- 团队经验的持续积累

### 对组织
- 可持续演化的技术架构
- 自主运营的智能系统
- 长期价值的可靠保障

## 产品成熟度

### 当前状态: EPOCH BETA (2026-03-03)
- ✅ **核心架构**: 100% 合规，BaseMembrane 沙盒与元数据层全面铺开。
- ✅ **全量功能域**: D-Execution (Arterial), D-Memory (Sync/VC), D-Genesis (RL/Meta) 等全部 6 大域完成物理实现。
- ✅ **全量测试通过**: 1011 个单元与集成测试全部 PASS，包含 4 阶段协作协议验证。
- 🟢 **高级特性**: 强化学习策略优化、分布式 RAFT 共识同步已接入。
- 🟡 **生态建设**: 外部工具突触 (Synapses) 持续集成中。

### 演化路线
- **Phase 1 (Alpha)**: 核心架构验证 ✓
- **Phase 2 (Beta)**: 功能完善和稳定 ← 当前
- **Phase 3 (Production)**: 生态建设和推广
- **Phase 4 (Symbiosis)**: 人机共生和深度融合

## 与传统系统的对比

| 维度 | 传统软件系统 | SharedBrain |
|------|-------------|-------------|
| 本质 | 工具/服务 | 数字生命体 |
| 架构 | 单体/微服务 | 微内核分形 |
| 演化 | 版本迭代 | 持续自我演化 |
| 决策 | 被动响应 | 自主决策 |
| 记忆 | 数据库存储 | 多层记忆系统 |
| 学习 | 模型训练 | Active-Zero 学习 |
| 治理 | 人工管理 | 就地自治 |
| 价值观 | 中立工具 | 价值对齐 |

## 目标用户

### 主要用户
- **技术创新者**: 追求前沿技术和架构创新
- **长期主义者**: 关注可持续发展和长期价值
- **价值对齐者**: 认同真实性和严谨性的理念

### 适用场景
- 需要长期知识积累的领域
- 需要多智能体协同的复杂任务
- 需要自主决策和演化的系统
- 需要严格治理和审计的环境

## 获取支持

- **文档**: 查看 [文档导航](./00-文档导航.md)
- **快速开始**: 参考 [快速开始指南](./02-快速开始.md)
- **技术支持**: 联系 @Prime
- **社区**: 加入 SharedBrain 社区

---

**下一步**: 阅读 [快速开始](./02-快速开始.md) 开始使用 SharedBrain

---

## 里程碑完成状态 (Milestone Status)

> 版本: 6.0.0 | 测试基线: 1254 passed / 105 failed（较上版本 +193 通过）

| 里程碑 | 描述 | 关键产物 | 新增测试 | 状态 |
|--------|------|------|----------|------|
| **Phase 0-M2** | 基础设施、执行管道、安全可靠性加固 | AuditLedger, BaseMembrane, SynapseRouter | +49 | ✅ 完成 |
| **M3-M4** | 分布式联邦、治理管道、MEMRL 自治演化 | RFCPipeline, MEMRL, FederationRouter | +60 | ✅ 完成 |
| **M5 自主演化** | 全域自主演化与知识图谱强化 (20260305) | FactGraph (CTE), AutonomousEvolver, P2P Neural Net | +25 | ✅ 完成 |
| **HCI 突破** | 深度项目治理与蜂群演进 (20260306) | Soul Injection (附身模式), Vision Metabolism, Longcat 并网 | +12 | ✅ 完成 |

---

## M5 & HCI 核心功能增补

### M5 自主演化 (AutonomousEvolution)

- **P2P Neural Net**: 分布式节点发现与能力广播
  - `DistributedDiscovery`: 基于 HTTP 心跳与 Load Score (CPU/MEM) 的动态路由
  - `URIRouter`: 负载均衡分发，自动选择最优物理路径执行 `bos://` 请求
- **Structured Blackboard (Fact Graph)**: 基于 SQLite JSON1 + Recursive CTE 的结构化事实图谱，支持多层关系深度逻辑推理
- **Genesis Recursion (演化递归)**:
  - `AutonomousEvolver`: Arena 失败 → LLM 补丁 → @Devil 审计 → 动态热加载自动进化循环
  - 知识固化: 将成功的临时任务流自动转化为 `Z-Spore` Archetype

### HCI 突破 (Deep Governance)

- **Vision Metabolism (愿景代谢)**:
  - `VisionMetabolizer`: 将宏大愿景分形拆解为 `Symphony` 任务 DAG
  - `IntentParticle`: 增加 `VISION` 类型与 `PLANNING` 生命周期阶段
- **D-Logos (对齐治理域)** (全新器官):
  - `MetaEvolve`: 从代码变更语义自动推断并同步更新系统文档
  - `AlignmentEngine`: 确保愿景、规格与实现之间的三位一体强对齐
- **LLMSynapseAdapter**: 重构为多协议驱动，支持 OpenAI 与 Anthropic (Longcat) 协议透明切换

---

## 核心流程图

### 全域自主演化流程 (Omni-Evolution Loop)

```
[系统异常/Arena失败]
        │
        ▼
[D-Genesis: AutonomousEvolver] ──→ 提取错误上下文 ──→ 呼叫认知算力 (Longcat/Ollama)
        │
        ▼
[@Devil: Risk Audit] ──→ 计算 ACL 深度 TL ──→ (TL < 3? 自动合并 : 提交 Staging)
        │
        ▼
[D-Execution: StructuralMerger] ──→ 执行 AST 级别代码缝合
        │
        ▼
[D-Logos: MetaEvolve] ──→ 同步更新相关文档 ──→ 记录事实到 FactGraph
```

### 深度治理与蜂群协作流程 (Deep Governance)

```
[用户: /possess soul.yaml] ──→ [Agent 获得特定人格与角色]
        │
        ▼
[用户: 提交宏大愿景指令] ──→ [IMS: Vision Metabolism] ──→ [生成任务 DAG]
        │
        ▼
[SemanticOrchestrator] ──→ [动态分化虚拟角色 (Virtual Roles)] ──→ [分配执行结]
        │
        ▼
[Symphony Protocol] ──→ [Master 节点全程审批] ──→ [异步 FactGraph 通信]
        │
        ▼
[Arena Review] ──→ [全息评分] ──→ [经济奖励 & 基因固化]
```

---

## 技术栈 (Technology Stack)

| 类别 | 技术 | 备注 |
|------|------|------|
| **Core** | Python ≥ 3.10 | 异步 IO (`asyncio`) |
| **Persistence** | SQLite (WAL) | 包含 JSON1 与 Recursive CTE 支持 |
| **P2P** | HTTP Relay + Discovery | 负载均衡路由与能力广播 |
| **LLM** | Longcat (Anthropic-Compat) | 默认认知 CPU，支持 Claude-3.5 系列 |
| **VCS** | Git Worktree | 用于物理任务沙盒隔离与回滚 |
| **Logic** | NetworkX + Tree-sitter | 知识图谱分析与 AST 代码演化 |
