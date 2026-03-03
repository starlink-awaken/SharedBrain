---
Type: Legacy
Status: ACTIVE
Authority: Z-Spore/dna/R0-ACT-SYS-GN01-02_genesis.md
Layer: L0
Constraint: '[!!]'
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
Upstream: Z-Spore/dna/R0-ACT-SYS-GN01-02_genesis.md
Summary: 关于 R0-ACT-SYS-LG01-01_meta_rules.md 的定义，主要涵盖 ---。
Tags:
- gene
- system-core
---

# ⚖️ 元规则 (META RULES)



## 🤖 AI Semantic Context
> **AI 指引**: 这是定义“如何修改规则”的规则。当你被要求修改本系统的治理逻辑时，必须参考本文件的授权机制。

## 0. 形式化摘要 ≝

```logic
META_RULES : Rule ⊂ Constraint
∀ action ∈ System:
    □ (Metabolism(action) ≤ Available_Energy) ∧
    □ (Priority(action) ≥ Context_Threshold)
□ (Execution ↔ Reflection ↔ Mutation)
Constraint: "[!!] (Axiomatic_Enforcement)"
```

## 1. 核心约束原则

| 标识 | 描述 | 级别 |
| :--- | :--- | :--- |
| **[!!]** | **资源守恒**: 所有的物理行为必须受到能量(EU)与上下文载荷的绝对约束。 | MANDATORY |
| **[!!]** | **物化公理**: 严禁产生任何逻辑空洞（Stubs/Placeholders）。所有存在必须实化。 | MANDATORY |
| **[!!]** | **因果连通**: 严禁产生孤立的知识或代码。所有资产必须具备可追溯的 Authority。 | MANDATORY |

## 2. 天道规则 (The Meta-Laws)

### 2.1 Rule-R: 资源守恒 (Resource Conservation)
一切决策必须在物理资源（算力、Token、上下文）的配额内做出。当资源接近临界点时，系统必须启动自我裁剪（Pruning）或归档。

### 2.2 Rule-V: 价值校验 (Verification of Value)
知识的消化不是搬运，而是升华。任何代谢行为必须产生具备“因果、碰撞、建议”三要素的实质性输出。

### 2.3 Rule-S: 稳态对称 (Symmetry & Stabilization)
系统的单向分化必须伴随逆向的涟漪共振。任何底层变更必须向上层进行逆转录（Retro-transcription）校验。

### 2.4 Rule-E: 经验突变 (Evolution by Reflection)
生命力的维持依赖于对经验的持续提炼。无复盘的操作即是熵增，系统有权拒绝无法闭环的行为。

---
*“公理是不可逾越的边界，也是演化最稳固的支点。”*
