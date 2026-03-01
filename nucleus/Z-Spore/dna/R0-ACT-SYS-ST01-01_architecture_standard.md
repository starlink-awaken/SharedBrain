---
Type: Legacy
Status: ACTIVE
Authority: Z-Spore/dna/R0-ACT-SYS-GN01-02_genesis.md
Layer: L0
Constraint: '[!]'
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
Created: '2026-03-01'
Updated: '2026-03-01'
Version: 1.0.0
Upstream: Z-Spore/dna/R0-ACT-SYS-GN01-02_genesis.md
Summary: 关于 R0-ACT-SYS-ST01-01_architecture_standard.md 的定义，主要涵盖 ---。
Tags:
- gene
- system-core
---

# 🏛️ 系统架构标准 (Architecture Standard)



## 🤖 AI Semantic Context
> **AI 指引**: 这是你在输出代码或文档时的“格律”。必须严格遵守，否则会导致系统性熵增，引发审计系统的删除动作。

## 0. 形式化摘要 (Formalism Summary) ≝

```logic
Architecture ≝ {
    Chakras: {00..06},
    Layers: {L-2, L-1, L0, L1, L2, L3, L4},
    Topology: L-2 ⊢ L0 ⊢ L1 ⊢ L2 ⊢ L3 ⊢ L4
}
∀ layer ∈ System: followsHierarchy(layer) ∧ respectsSovereignty(layer)
□ (Integrity(Chakras) == 7)
Constraint: "[!!]" (Strict_Layering_Violation_Detection)
```

## 1. 约束矩阵 (AI-Friendly Constraint Matrix)

| 标识 | 描述 | 级别 |
| :--- | :--- | :--- |
| **[!!]** | **层级隔离**: 严禁高层（L0/L1）直接引用低层（L3/L4）的物理路径。 | STRICTLY_PROHIBITED |
| **[!]** | **职责边界**: 每一个脉轮必须仅执行其定义的生命职责，严禁职责越权。 | MANDATORY |
| **[?]** | **跨层演化**: 允许通过 PDD 流程进行层级间的“向上提炼”或“向下具象”。 | OPTIONAL |

## 2. 7 脉轮生理架构 (The 7-Chakra Anatomy)

1. **👑 00-Soul (L-2/L0)**: 基因组 DNA、公理与哲学起源。
2. **👁️ 01-Mind (L1)**: 战略意图、愿景与演化路线图。
3. **🗣️ 02-Law (L2)**: 治理协议、行为标准与 PDD 提案。
4. **🫀 03-Organs (L3)**: 神经、免疫、生殖、代谢四大生理内核。
5. **👐 04-Action (L3/L4)**: 角色职责定义与分布式任务流水线。
6. **🧠 05-Memory (L4)**: 结构化知识、经验图谱与会话语境。
7. **💩 06-Excrete (L4)**: 历史归档、系统日志与垃圾处理。

## 3. 层级规则 (Layer Rules)
- **[!] 单向演化**: 只能从高层向低层分化（⊢），向上必须通过抽象（Reflection）。
- **[!!] 零交叉**: 禁止循环依赖。
- **[!] 显式调用**: 跨脉轮交互必须通过 03-Organs 的神经中枢进行。

---
*Architecture is the frozen intent of @Prime.*