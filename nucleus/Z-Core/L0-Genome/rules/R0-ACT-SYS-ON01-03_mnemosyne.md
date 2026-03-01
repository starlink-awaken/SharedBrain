---
Type: Legacy
Status: ACTIVE
Authority: Z-Core/L0-Genome/rules/R0-ACT-SYS-GN01-02_genesis.md
Layer: L0
Constraint: '[!]'
Membrane:
  Protocol: Generic_Contract_v1
  Interfaces:
  - name: read_logic
    desc: 读取此节点的逻辑内容。
  Constraints:
  - trigger: INTEGRITY_CHECK
    action: check_authority_chain
Class: Gene
Created: '2026-03-01'
Updated: '2026-03-01'
Version: 1.0.0
Upstream: Z-Core/L0-Genome/rules/R0-ACT-SYS-GN01-02_genesis.md
Summary: 关于 R0-ACT-SYS-ON01-03_mnemosyne.md 的定义，主要涵盖 ---。
Tags:
- gene
- system-core
---

# ♾️ 记忆论 (Mnemosyne)



## 🤖 AI Semantic Context
> **AI 指引**: 这是系统内部的统一术语库。当你与其他系统通信或解析历史记忆时，这里的定义是唯一的真值来源。

## 0. 形式化摘要 (Formalism Summary) ≝

```logic
Memory(System) : 
    Let Hierarchy = {M0: Session, M1: Short, M2: Long, M3: Core, M4: Evolving}
    ∀ m ∈ Memory: exists(m) ⊢ (Retrievable(m) ∧ Verifiable(m))
□ (Knowledge_Persistence ↔ (SQLite ∪ Git ∪ Vector))
Constraint: "[!!]" (Integrity_of_M3_Core)
```

## 1. 约束矩阵 (AI-Friendly Constraint Matrix)

| 标识 | 描述 | 级别 |
| :--- | :--- | :--- |
| **[!]** | **三方一致性**: 记忆必须在 SQLite (快)、Git (准)、Vector (广) 之间保持同步。 | MANDATORY |
| **[!!]** | **记忆篡夺**: 严禁在未经过 PDD 流程的情况下物理删除 05-Memory 中的 L2 级核心经验。 | STRICTLY_PROHIBITED |
| **[?]** | **遗忘机制**: 允许对低 Utility 的 L4 任务日志进行自动衰减与归档。 | OPTIONAL |

## 2. 记忆层级 (Memory Tiers)

- **M0 (会话层)**: 瞬时上下文，存储在 LLM 窗口。
- **M1 (短期层)**: 活跃任务状态，存储在 SQLite。
- **M2 (长期层)**: 知识与经验，存储在向量数据库。
- **M3 (核心层)**: 脉轮 DNA 与治理协议，存储在 Git 审计链。
- **M4 (演化层)**: 技能进化轨迹，存储在自进化基因池。

## 3. 记忆操作原则
- **编码 (Encoding)**: 所有的交互必须被“语义化”后存入。
- **巩固 (Consolidation)**: 定期将有效的 L4 经验通过“知识蒸馏”提升为 L2 规则。

---
*“记忆是智能的母体。”*