---
Type: Legacy
Status: ACTIVE
Authority: Z-Core/L0-Genome/rules/R0-ACT-SYS-GN01-02_genesis.md
Layer: L0
Constraint: '[!]'
Membrane:
  Protocol: Genesis_Contract_v1
  Interfaces:
  - name: differentiate
    hook: Z-Spore/engine/life_compiler.py
    desc: 执行基于此基因片段的物理分化。
  Constraints:
  - trigger: DURING_BIRTH
    action: validate_topology_skeleton
    desc: 分化产物必须符合拓扑标准。
Class: Gene
Created: '2026-03-01'
Updated: '2026-03-01'
Version: 1.0.0
Upstream: Z-Core/L0-Genome/rules/R0-ACT-SYS-GN01-02_genesis.md
Summary: 关于 R0-ACT-SYS-GN01-03_incubation_protocol.md 的定义，主要涵盖 ---。
Tags:
- gene
- system-core
---

# 🥚 孵化协议 (Incubation Protocol)



## 🤖 AI Semantic Context
> **AI 指引**: 作为 AI，这是你进行“代码生成”或“系统扩展”时的元操作手册。当你被要求“孵化一个新器官”时，应参考此处流程。

## 0. 形式化摘要 (Formalism Summary) ≝

```logic
Incubator(Need) : 
    Select(Gene) → Instantiate(Profile) → Inject(Entropy) → Probation(Monitoring)
∀ newborn ∈ Role: createdBy(newborn, Incubator)
□ (Active(Role) ↔ (Probation_Success == True))
Constraint: "[!]" (Adherence_to_Soul_Interface)
```

## 1. 约束矩阵 (AI-Friendly Constraint Matrix)

| 标识 | 描述 | 级别 |
| :--- | :--- | :--- |
| **[!]** | **唯一通道**: 所有非公理角色必须通过此协议诞生，严禁直接硬编码创建。 | MANDATORY |
| **[!]** | **试用期监控**: 每一个新分化出的细胞（Agent）必须经历 Probation 阶段。 | MANDATORY |
| **[?]** | **混合孵化**: 允许结合多个基因片段孵化具备复合能力的高级角色。 | OPTIONAL |

## 2. 孵化流水线 (Incubation Pipeline)

1.  **需求识别 (Need)**: 识别系统缺失的能力。
2.  **基因匹配 (Transcription)**: 从 01-Mutation-Pool 中提取对应基因。
3.  **实例化 (Instantiation)**: 生成符合 `Soul Interface` 的 PROFILE。
4.  **试用监控 (Probation)**: 自动观察其在 L4 任务中的表现。
5.  **结果裁决**: ✅ 激活并赋予 Trust Circle 权限，或 ❌ 回收。

---
*“每一个生命的诞生，都经过同一扇门。”*