---
Type: Gene
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L0
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for README.md'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-GN01-01_differentiation_protocol.md
---

# 🏛️ Z-Spore Archetype Library
## 0. 形式化摘要 ≝

```logic
Archetype ≡ Template + Parameters + Instantiation
Interface ≡ Input + Output + State
Authority ≡ Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
```



## 1. 目的
本目录是 B-OS 的“唯一真值原型库”。所有的器官（Organs）、智能体（Workers）与物理驱动（Synapses）的定义与源代码均存储于此。

## 2. 结构
- `dna/`: 原生公理与规则。
- `organs/`: 物理实装的 Python 核心组件。
- `workers/`: 智能体人格与能力集定义。
- `synapses/`: 物理 CLI 工具的 YAML 映射。
