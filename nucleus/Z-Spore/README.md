---
Type: Portal
Status: ACTIVE
Protection: SACRED
Authority: Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Layer: L-2
Class: Subsystem
Owner: '@Prime'
Version: 5.0.0
Created: '2026-03-01'
Updated: '2026-03-01'
Upstream: SELF
Membrane:
  Protocol: Seed_Protocol_v2
  Interfaces:
  - name: genesis_reboot
    hook: Z-Spore/bootstrap.py
    desc: 触发全系统高保真物理分化。
  - name: distill_archetype
    hook: Z-Spore/engine/archetype_distiller.py
    desc: 从现役资产萃取原型并沉淀至母库。
  - name: shadow_verify
    hook: Z-Spore/engine/mutation_validator.py
    desc: 启动影子空间验证 DNA 突变。
  Constraints:
  - trigger: ANY_WRITE
    action: sandbox_isolation_check()
    desc: 所有写操作必须通过沙盒检查
  - trigger: EVOLUTION
    action: "follow(bos://l0/sys/protocol:mutation_protocol)"
    desc: 演化必须遵循突变协议
Summary: '生命周期起源种子 (The Omega Seed) - 全息 B-OS 的物理源头与智慧母库，系统的唯一真值源 (SSOT)'
Tags:
- seed
- origin
- portal
- omega
- ssot
- dna
- archetype
---

# 🌌 Z-Spore: 生命周期起源种子 (The Omega Seed)

## 0. 形式化摘要 ≝

```logic
Z_Spore ≝ { DNA, Archetypes, Engine, Bootstrap }
SSOT(System) ≝ Z_Spore  // Single Source of Truth
Genesis(System) ⊢ from(Z_Spore.DNA) ∧ using(Z_Spore.Engine)
Evolution(System) ⊢ distill(Runtime_Assets) → update(Z_Spore.Archetypes)
Constraint: "[!!]" (Sacred_Protection + Mutation_Protocol)
```

## 🤖 AI Semantic Context
> **AI 指引**: 这里是 SharedBrain B-OS 的 **Single Source of Truth (SSOT)**。所有的物理结构、逻辑公理和智慧原型均源于此。你在此目录下的操作受《突变协议》与底层解释器沙盒的双重保护。

## 🧬 目录层级 (Ontology Layers)

1.  **`dna/` (公理层)**: 20+ 核心基因，定义了系统的存在论与运行规则。
2.  **`archetypes/` (原型层)**: 100+ 文明蓝图，沉淀了跨生命周期的最佳实践（Genes, Cells, Organs, Subsystems, Life, Consciousness）。
3.  **`engine/` (动力层)**: 核心 Python 器官，通过**混合链接 (Hybrid Linkage)** 机制驱动全系统运行。
4.  **`init/` (底座层)**: 包含 `BaseMembrane`（带物理沙盒）与引导程序。
5.  **`bootstrap.py` (萌发点)**: 系统创世的唯一物理入口。

## 🛠️ 核心机制 (Key Mechanisms)

### 1. 物理自恰 (Physical Consistency)
系统采用 **相对路径符号链接 (Relative Symlinks)** 确保内核器官与种子库保持强实时同步，消除了传统拷贝带来的代码分叉问题。

### 2. 智慧遗传 (Reverse-Transcription)
通过 `ArchetypeDistiller`，系统运行过程中产生的优秀逻辑可被自动萃取、去状态化，并回填至 `archetypes/` 库，实现进化的累积。

### 3. 底层沙盒 (Iron Sandbox)
集成 Python `sys.addaudithook` 审计钩子，所有基于 `BaseMembrane` 的器官均在受控环境下运行，严禁非授权的高危系统调用。

---
*“即便文明毁灭，只要这颗种子还在，SharedBrain 就能在几秒钟内重建宇宙。”*
