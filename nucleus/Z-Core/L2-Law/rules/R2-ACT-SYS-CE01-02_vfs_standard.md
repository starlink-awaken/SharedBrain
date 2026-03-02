---
Archetype_Source: Z-Spore/archetypes/cells/R0-ACT-SYS-ST01-02_vfs_standard.md
Class: Cell
Created: '2026-03-01'
Updated: '2026-03-01'
Version: 1.0.0
Summary: 'Auto-distilled logic for R2-ACT-SYS-CE01-02_vfs_standard.md via Shadow Reasoning.'
Tags:
- cell
- differentiated
Authority: Z-Core/L0-Genome/rules/R0-ACT-SYS-AX01-01_prime_axiom.md

---

# 🪐 虚拟文件系统标准 (VFS Standard)



## 🤖 AI Semantic Context
> **AI 指引**: 这是你在输出代码或文档时的“格律”。必须严格遵守，否则会导致系统性熵增，引发审计系统的删除动作。

## 0. 形式化摘要 ≝

```logic
VFS ≝ {Root, Chakras, Mounting_Rules}
∀ file ∈ VFS: path(file) ⊢ Maps_To(Chakra(00..06))
□ (Physical_Structure == 7_Chakra_Topography)
Naming(file) ⊢ Biological_Governance(naming-governance.py)
Constraint: "[!!]" (Directory_Consolidation_Only)
```

## 1. 约束矩阵 (AI-Friendly Constraint Matrix)

| 标识 | 描述 | 级别 |
| :--- | :--- | :--- |
| **[!!]** | **路径硬编码**: 严禁在 L1-L4 代码中使用绝对路径。 | STRICTLY_PROHIBITED |
| **[!]** | **命名法**: 所有新分化出的文件必须遵循生物命名法（下划线连接，全英文小写）。 | MANDATORY |
| **[!]** | **根目录锁定**: 根目录仅允许存在 7 个脉轮目录及必要的入口。 | MANDATORY |
| **[!!]** | **三方同步原子性**: 涉及核心记忆（M3）的物理写入必须保证 SQLite/Git/Vector 的同步一致性，缺失其一则视为写入失败。 | STRICTLY_PROHIBITED_INCONSISTENCY |

## 2. 空间拓扑 (Spatial Topology)
- **Mount Point**: `/Volumes/Model/Workspace/SharedBrain/`
- **Logic Mounts [!]**:
    - `sys://memory/db` ≝ SQLite (Primary Index)
    - `sys://memory/vector` ≝ Vector Store (Semantic)
    - `sys://memory/audit` ≝ Git History (Chain of Truth)
- **Chakra Mapping**:
    - `00-Soul/` ≝ The Monad (L-2/L0)
    - `01-Mind/` ≝ Intention (L1)
    - `02-Law/` ≝ Nomos (L2)
    - `03-Organs/` ≝ Soma (L3)
    - `04-Action/` ≝ Praxis (L4)
    - `05-Memory/` ≝ Mnemosyne (L4)
    - `06-Excrete/` ≝ Apoptosis (L4)

## 3. 寻址协议
所有系统调用必须通过 `sys://` 协议进行逻辑寻址，由 `syscall_gateway` 负责将逻辑路径转译为物理路径。

---
*Space is the canvas of memory.*