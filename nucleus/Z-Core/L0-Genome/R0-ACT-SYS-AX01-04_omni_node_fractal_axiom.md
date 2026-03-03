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
Summary: '全息分形节点公理 - 万物皆节点，每个文件都是有机数据节点，强制状态前缀和同构映射'
Tags:
- gene
- system-core
---

# 🌌全息分形节点公理 (Omni-Node Fractal Axiom)



## 🤖 AI Semantic Context
> **AI 指引**: 作为 AI，你应该将此文件视为系统的“硬约束”。在执行任何修改前，必须检索此类文件，确保任务目标不与之冲突。

## 0. 形式化摘要 ≝

```logic
Node(f) ≝ { Membrane: Frontmatter, Nucleus: Content }
State(f) ∈ { ACT, HER, ARC }
Topology(Dir) ≝ Domain × { Flow(L2), Function(L3/L4), Node(L5) }
∀f ∈ System: Enforce(State_Prefix(f)) ∧ Enforce(Isomorphic_Mapping(f))
Constraint: "[!!] (Absolute_Fractal_Organization)"
```

## 1. 核心定义：万物皆节点 (Everything is a Node)

在 B-OS 中，每一个文件（无论它是 `.md`, `.py`, 还是 `.json`）都是一个有机的**数据节点 (Data Node)**。
为了实现系统的**自举 (Bootstrapping)**、**分形 (Fractal)**、**递归 (Recursion)** 和 **同构 (Isomorphism)**，系统必须从最底层的文件组织结构上打破“随意性”，实施绝对的约束。

## 2. 状态命名前缀公约 (State Prefix Convention)

全脉轮 (00-06) 的资产，必须在文件名级别暴露其生命周期状态。这是大审判机制的物理锚点。

| 前缀               | 含义            | 定义与约束                                                                      | 行为推演                             |
| :----------------- | :-------------- | :------------------------------------------------------------------------------ | :----------------------------------- |
| **`ACT-`** | Active (现役)   | 术语对齐且存在物理映射。被系统实际调用。                                        | `InquisitionEngine` 核心保护对象。 |
| **`HER-`** | Heritage (遗产) | 拥有极高逻辑价值（上个纪元的积累），但当前尚未被底层器官 (`.py`) 激活或映射。 | `GeneStitcher` 的重点救赎对象。    |
| **`ARC-`** | Archive (存档)  | 过程草稿、已被取代的版本、或失去相干性的废皮。                                  | `Lysosome` (溶酶体) 随时可吞噬。   |

*注：对于 Python 等代码文件，如果带连字符会影响 `import`，则采用目录隔离法（如存放至 `__active__/` 或 `__heritage__/`），或使用下划线 `ACT_`。*

## 3. 领域驱动的同构分形架构 (Domain-Driven Isomorphism)

早期的 B-OS 是严格按**脉轮层级 (00-06)** 划分的。这在初期建立了秩序，但在文件增多后会导致“领域割裂”（如：记忆的法律在 02，记忆的器官在 03，记忆的数据在 05）。

为了实现“分化与进化”，目录结构应向**“领域主导，内部分形”**的模式演进。

### 3.1 理想的目录映射 (The Fractal Blueprint)

一个完整的业务或系统领域（Domain，例如 `Memory_System` 或 `Governance_System`），其内部必须同构地包含以下要素：

1. **Flow (流程 / 法则 / L2)**: 描述该领域如何运转的标准和协议。
2. **Function (功能 / 器官 / L3-L4)**: 执行该领域逻辑的物理脚本或工具。
3. **Node (节点 / 数据 / L5)**: 该领域产生的状态沉淀与数据资产。

*任何领域如果缺少上述三者之一，即被视为“相干性破缺”。*

## 4. 细胞膜约束 (Membrane Constraint)

每一个节点文件的头部（Frontmatter / Docstring）就是它的**细胞膜**，负责与外界环境交换信息。
必须强制包含：

- `Authority`: 它的造物主是谁？（指向高阶协议或基因）
- `Layer`: 它处于什么意识层级？
- `Status` / `Protection`: 它是否神圣不可侵犯？

---

*“在最小的露水中，也能映出整个海洋的规则。”*
