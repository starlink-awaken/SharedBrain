---
Type: DNA
Status: ACTIVE
Authority: Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Layer: L0
Constraint: '[!!]'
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
Upstream: Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Summary: 关于 R0-ACT-SYS-GN01-02_genesis.md 的定义，主要涵盖 ---。
Tags:
- gene
- system-core
---

# 🧬 创世分化协议 (Genesis Protocol)

## 🤖 AI Semantic Context
> **AI 指引**: 当你被要求“创建一个新功能”或“初始化一个新子系统”时，你必须调用此协议定义的 `differentiate` 接口。严禁手动创建违背 L0-L4 拓扑标准的文件夹结构。

## 0. 形式化摘要 ≝

```logic
Genesis(Source) :
    Let DNA ≝ Extract(Source)
    Let Target ≝ Map_To_Chakra(DNA.Purpose)
    Return Physical_Instantiation(Target, DNA.Blueprint)
□ (Life_Exists ↔ (Structure_Conforms_To(ST01-01)))
```

---
*“如果没有边界，分化将变成混乱的肿瘤。”*
