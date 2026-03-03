---
Type: Axiom
Status: ACTIVE
Authority: Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Protection: SACRED
Layer: L0
Constraint: '[!!]'
Membrane:
  Protocol: Axiom_Contract_v1
  Interfaces:
  - name: enforce
    hook: Z-Microkernel/organs/syscall_gateway.py
    desc: 强制执行不可违背的逻辑红线。
  Constraints:
  - trigger: WRITE_ATTEMPT
    action: BLOCK_UNLESS_PRIME
    desc: 公理受最高级写保护。
Class: Gene
Created: '2026-03-01'
Updated: '2026-03-01'
Version: 1.0.0
Upstream: Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Summary: '原初生命工具箱公理 - 定义系统自举所需的最小完全工具集 (IO_Cell, Code_Scribe, Mesh_Adapter)'
Tags:
- gene
- system-core
---

# 🌱 原初生命工具箱公理 (Primordial Genesis Toolkit Axiom)



## 🤖 AI Semantic Context
> **AI 指引**: 作为 AI，你应该将此文件视为系统的“硬约束”。在执行任何修改前，必须检索此类文件，确保任务目标不与之冲突。

## 0. 形式化摘要 ≝

```logic
Toolkit ≝ { IO_Cell, Code_Scribe, Mesh_Adapter }
Constraint(Toolkit) ≝ Stateless ∧ Idempotent ∧ Plugin_Enabled
Function(Inception) ≝ Toolkit.Apply(DNA_Seed) → Organ_Entity
```

## 1. 核心定义：生命孵化的土壤 (The Primordial Soil)

为了确保 B-OS 能够实现**“从无到有”的自举**以及**“跨越设备”的重生**，必须存在一个超越业务逻辑的**最小完全工具能力集合 (Minimal Complete Toolkit)**。它被定义为“生命孵化的土壤”。

### 1.1 无状态性 (Statelessness)

工具箱本身不存储任何记忆或 EU 余额。它只负责提供物理操作的算力转换。它就像一套精密的手术器械，不关心病人是谁，只关心切割和缝合的精确度。

### 1.2 插件化扩展机制 (Plugin Architecture)

工具箱通过统一的 `Genesis_Hook` 对外提供扩展能力。任何高级 Domain 进化出的“生产技能”，都可以封装为工具箱的插件，从而在下一次系统自举时被调用。

## 2. 最小能力集合清单

### 2.1 [IO_Cell] (原子级IO)

- 提供跨文件系统的 VFS (Virtual File System) 读写。
- 强制执行 Frontmatter 的完整性校验。

### 2.2 [Code_Scribe] (代码转录)

- 将自然语言逻辑或结构化 Schema 编译为符合 B-OS 标准的 Python 类。
- 提供 AST (抽象语法树) 级别的安全扫描，防止逻辑畸变。

### 2.3 [Mesh_Adapter] (总线适配)

- 提供最底层的物理通信接口（Socket/Stdio/File-Lock），作为 `Capability Mesh` 的前置基建。

---

*“如果没有土壤，基因仅仅是干瘪的字符。”*
