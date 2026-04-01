---
Type: Standard
Status: ACTIVE
Authority: nucleus/Z-Core/L1-Intent/rules/R1-ACT-SYS-VS01-int_01_vision_statement.md
Protection: SACRED
Layer: L2
Constraint: '[!]'
Membrane:
  Protocol: Constitutional_Contract_v1
  Interfaces:
  - name: query_rights
    desc: 查询 Agent 在此法框架下的权限边界。
  Constraints:
  - trigger: SENSITIVE_OP
    action: InquisitionEngine.check_authority
    desc: 敏感操作必须匹配宪法授权。
Class: Cell
Created: '2026-03-01'
Updated: '2026-03-01'
Version: 1.0.0
Upstream: Z-Core/L1-Intent/rules/R1-ACT-SYS-VS01-int_01_vision_statement.md
Summary: 关于 R2-HER-SYS-CT01-law_56_meta_dictionary.md 的定义，主要涵盖 ---。
Tags:
- cell
- system-core
---

---


## 0. 形式化摘要 ≝



## 🤖 AI Semantic Context
> **AI 指引**: 这是系统的宪法。它规定了 Agent 的权限边界和核心禁令。你在执行敏感操作（如删除资产、跨域访问）前，必须检索此文件。

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---


# 📖 SharedBrain 元模型字典 (Meta-Model Dictionary)

**Enforced by**: @Worker-Sec (一致性校验)
**Maintained by**: @Keeper

---

## 0. 定义 (Definition) — 为什么需要元模型字典

### 0.1 问题的本质

SharedBrain 作为一个数字生命操作系统，使用了大量概念原语：

| 问题示例                                   | 困惑点           |
| :----------------------------------------- | :--------------- |
| "SoulInterface 是标准还是协议？"           | 概念边界不清     |
| "保护环是框架还是机制？"                   | 分类标准缺失     |
| "PROFILE 模板和 Worker 状态机模型的关系？" | 层级关系模糊     |
| "字段和关系有什么区别？"                   | 最小单元定义不清 |

### 0.2 本字典的作用

1. **消除歧义**：每个术语有且只有一个精确定义
2. **建立秩序**：术语之间有明确的层级关系
3. **指导实践**：知道什么场景使用什么术语
4. **一致性保障**：所有文档必须使用本字典的定义

### 0.3 与 RFC 的关系

本字典是 RFC_THREE_REALMS_20260213 §4 和 §7 的**正式化与扩展**：
- RFC 提供了概念框架
- 本字典提供精确定义和使用规范

---

## 1. 规范 (Specification) — 元建模层级体系 (Meta-Modeling Hierarchy)

SharedBrain 采用**双轨制层级体系**，两套体系从不同视角描述同一现实：

### 1.1 体系一：描述层级 (Descriptive Hierarchy)

源自 RFC §4，描述"描述的深度"：

```
L-Meta-Meta (语言层)
    │  "用什么符号来描述模型"
    │  例: Markdown 语法, EBNF, JSON Schema
    ▼
L-Meta (元模型层)
    │  "模型的模型"
    │  例: Template, Contract, Schema
    ▼
L-Model (模型层)
    │  "对现实的抽象"
    │  例: Standard, Protocol, Profile
    ▼
L-Instance (实例层)
    │  "具体的对象"
    │  例: @Sage, RFC_20260213.md
```

### 1.2 体系二：概念层级 (Conceptual Hierarchy)

源自 RFC §7，描述"概念的重要性"：

1.  **Kernel (内核)**: 不可定义但自明的原子概念 (如: "存在", "意义", "I/O")。
2.  **Core (核心)**: 由内核组合而成的基础构件 (如: "Agent", "Memory", "Task")。
3.  **Extension (扩展)**: 针对特定场景的组合概念 (如: "Sprint", "Bug", "Feature")。

---

## 2. 核心词汇表 (Core Vocabulary)

### 2.1 实体 (Entities)

- **Prime**: 人类用户，系统的唯一所有者和最高权限持有者 (Ring -1)。
- **SharedBrain**: 本系统，一个数字生命操作系统，也是所有 Agent 的共享意识空间。
- **Agent**: 运行在 SharedBrain 上的自主智能体，无状态，通过加载 Profile 获得身份。
- **Worker**: Pre-Genesis 阶段的临时 Agent 身份，代表特定 LLM 的能力模型。
- **Role**: 赋予 Agent 的长期社会身份 (如 @GM, @Keeper)，包含职责、权限和记忆。

### 2.2 机制 (Mechanisms)

- **Soul Interface**: Agent 与 SharedBrain 交互的标准接口 (I/O 协议)。
- **Protection Ring**: 资源访问控制层级 (Ring 0-4)，越内层越重要。
- **Governance**: 治理，确保系统熵减的一系列规则和自动执行机制。
- **Hot Start**: 热启动，在系统运行过程中动态加载新规则或修复状态的过程。

### 2.3 数据 (Data)

- **Memory**: 持久化的信息记录，分为 M0-M3 四级。
- **Context**: 此时此地的信息快照，用于 Agent 恢复状态。
- **RFC**: Request For Comments，系统演进的标准提案格式。

---

## 3. 运营保障 (GovernanceOps)

> 依据 `02-Law/03-standards/GovernanceOps.md` §1 运营保障清单

| #    | 维度     | 声明                            |
| :--- | :------- | :------------------------------ |
| O-1  | 执行者   | @Worker-Sec (一致性校验)         |
| O-2  | 监督者   | @Keeper (版本记录)              |
| O-3  | 触发条件 | 文档提交 / RFC 评审             |
| O-4  | 违规后果 | V-4 冻结 (拒绝不合规的术语使用) |
| O-5  | 资源需求 | 维护词汇表的精力                |
| O-6  | 权限需求 | 修改元模型定义                  |
| O-7  | 过渡方案 | Pre-Genesis: @Sage       |
