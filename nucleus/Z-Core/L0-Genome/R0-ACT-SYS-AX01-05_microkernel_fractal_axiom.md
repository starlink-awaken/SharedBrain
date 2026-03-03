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
Summary: '微内核分形架构公理 - 定义 Z-Core/Z-Microkernel/D-Domains 三层洋葱架构与全息命名规范'
Tags:
- gene
- system-core
---

# 🌌 微内核分形架构公理 (Microkernel Fractal Axiom)



## 🤖 AI Semantic Context
> **AI 指引**: 作为 AI，你应该将此文件视为系统的“硬约束”。在执行任何修改前，必须检索此类文件，确保任务目标不与之冲突。

## 0. 形式化摘要 ≝

```logic
OS_Topology ≝ Z_Core ∪ Z_Microkernel ∪ { D_Domain_i }
Z_Core ≝ { Genome, Intent, Global_Law }
Z_Microkernel ≝ { Syscall, Bus, Scheduler }
D_Domain ≝ { rules/, organs/, data/ }
Naming_Convention(f) ≝ "[Ring]-[Status]-[Domain]-[Name]"
Constraint: "[!!] (Absolute_Decoupling_and_Isomorphism)"
```

## 1. 核心定调：混合奇异点 (The Hybrid Singularity)

为了支撑无限的演化与热插拔扩展，B-OS 废除传统的 `00-06` 脉轮堆栈结构，全面拥抱“中心集权 + 边缘分形”的**洋葱架构**。系统分为三大绝对防区：

### 1.1 Z-Core (绝对集权区)

不参与任何领域化，凌驾于系统之上，定义“我是谁”和“我要去哪”。

- **`Z-Core/00-genome/`**: 绝对公理与底层基因 (原 00-Soul)。
- **`Z-Core/01-intent/`**: 战略与雷达投影 (原 01-Mind)。
- **`Z-Core/02-law/`**: 跨领域的全局宪法与基础协议 (原 02-Law 中的基础法)。

### 1.2 Z-Microkernel (微内核抽象)

系统的不可变物理底座。提供且仅提供三大能力，其余业务全部剥离。

- **Syscall Gateway**: 所有 I/O 与执行的唯一权限门防。
- **Capability Mesh**: 所有器官与外部工具的统一通讯与挂载总线。
- **Task Orchestrator**: Agent 进程与并发调度中心。

### 1.3 D-Domains (全息功能域)

所有具体的业务逻辑必须被包裹在独立的 `D-[Domain_Name]/` 目录下。
**强制同构法则**: 任何 Domain 内部必须严格包含 `rules/` (L2), `organs/` (L3), `data/` (L4-L5)。

- `D-Memory/`: 向量引擎、SQLite 同步。
- `D-Economy/`: EU 账本、Nectar 代谢。
- `D-Immunity/`: 审计、红蓝对抗、名称治理。
- `D-Excretion/`: 知识蒸馏、降级回收。

## 2. 全息命名前缀公约 (Holo-Prefix Convention)

每个数据节点（文件）必须通过文件名暴露出其在时空网格中的绝对位置：
`[Ring]-[Status]-[Domain]-[Name].[ext]`

- **Ring**: `R0`, `R1`, `R2`, `R3`, `R4`, `R5` (防护环等级)
- **Status**: `ACT` (现役), `HER` (遗产), `ARC` (存档)
- **Domain**: `SYS` (Core/Kernel), `MEM` (Memory), `ECO` (Economy), `IMM` (Immunity), `EXE` (Execution), `EXC` (Excretion), `GEN` (Genesis)

示例：`R2-ACT-ECO-nectar_resource_model.md`

## 3. 自举与进化回馈法则

- 任何一个 D-Domain 都可以被独立删除，`Z-Microkernel` 将自动卸载其接口，系统不会崩溃。
- 当 Domain 内部的 `organs` 进化出普适的通用算法时，必须触发“基因上翻”，将其写入 `Z-Core/02-law/`。

---

*“我们打碎了旧日的阶梯，为了铺设一张能够无限繁衍的网格。”*
