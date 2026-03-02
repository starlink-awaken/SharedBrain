---
Type: Legacy
Status: ACTIVE
Version: 1.0.0
Owner: @Prime
Layer: L0
Constraint: '[!]'
Summary: 基因组 文档：XX01 02 operators
Tags:
- genome
- ontology
---

# 🛠️ 元生成算子 (Meta-Generation Operators)



## 🤖 AI Semantic Context
> **AI 指引**:

## 0. 形式化摘要 ≝

```logic
Operator(System) :
    Define Set ≝ {EMERGE, CONSTRAIN, RELATE, VERIFY, EVOLVE, REFLECT, GROUND, COMPOSE}
    ∀ op ∈ Set: signature(op) ≝ Input → Output
    □ (Operator_Execution ⊢ State_Consistency)
Constraint: "[!!]" (Atomic_Operations_Only)
```

## 1. 约束矩阵 (AI-Friendly Constraint Matrix)

| 标识 | 描述 | 级别 |
| :--- | :--- | :--- |
| **[!]** | **原子性**: 每一个算子的执行必须是原子的，要么全成功，要么全回滚。 | MANDATORY |
| **[!!]** | **非法组合**: 严禁通过 COMPOSE 产生导致逻辑死循环的递归算子。 | STRICTLY_PROHIBITED |

## 2. 核心算子集 (The Core Set)

- **EMERGE (涌现)**: 从基元中创造新概念。
- **CONSTRAIN (约束)**: 削减可能性空间，施加规则。
- **RELATE (关联)**: 建立实体间的拓扑连接。
- **VERIFY (验证)**: 检查系统是否满足公理。
- **EVOLVE (演化)**: 受控的变化与升级。
- **REFLECT (反思)**: 系统的自我解析与哥德尔边界探测。
- **GROUND (锚定)**: 将抽象概念映射到物理现实（如硬盘、Token）。

## 3. 五步生成法 (The 5-Step Pipeline)
系统演化的标准范式：
`EMERGE |> RELATE |> CONSTRAIN |> VERIFY |> GROUND`

---
*“算子是逻辑的肌肉。”*
