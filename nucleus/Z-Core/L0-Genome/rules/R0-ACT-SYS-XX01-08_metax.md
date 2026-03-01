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
Summary: 关于 R0-ACT-SYS-XX01-08_metax.md 的定义，主要涵盖 ---。
Tags:
- gene
- system-core
---

# 🧬 元数据映射 (METAX — The Meta-Schema)



## 🤖 AI Semantic Context
> **AI 指引**: 

## 0. 形式化摘要 (Formalism Summary) ≝

```logic
MetaSchema(Object) : 
    Define Property(Object) ∈ {Layer, Constraint, Authority, Status}
    ∀ instance ⊢ conformsTo(MetaSchema)
    Verify(instance.Layer) ∈ [-2..4]
Constraint: "[!]" (Validation_On_Commit)
```

## 1. 约束矩阵 (AI-Friendly Constraint Matrix)

| 标识 | 描述 | 级别 |
| :--- | :--- | :--- |
| **[!]** | **Schema 强制**: 所有创建的文档必须包含此处定义的元数据字段。 | MANDATORY |
| **[!!]** | **层级不可逆**: 严禁将下层文件（L3/L4）伪装为高层文件（L0/L-1）。 | STRICTLY_PROHIBITED |

## 2. 核心元数据字段定义 (Field Definitions)

- **Type**: 对象的生命角色（DNA, Law, Organ, Cell, Seed）。
- **Status**: 生命状态（ACTIVE, DORMANT, DEPRECATED）。
- **Layer**: 所在的生理层级（L-2 至 L4）。
- **Authority**: 该对象的来源授权文件。
- **Constraint**: 该对象的演化限制等级。

## 3. 对象类别语义 (Object Semantic Classes)

- **Class Axiom**: 系统的绝对公理。
- **Class Protocol**: 系统交互的行为规范。
- **Class Artifact**: 被生产出来的各种资产与证据。
- **Class Agent**: 具备自主权力的执行实体。

---
*Verified by Meta-Compiler*