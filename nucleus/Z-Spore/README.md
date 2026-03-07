---
Type: Portal
Status: ACTIVE
Protection: SACRED
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Layer: L-2
Class: Subsystem
Owner: '@Prime'
Version: 5.1.0
Created: '2026-03-01'
Updated: '2026-03-07'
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
3.  **`engine/` (动力层)**: 34 个核心 Python 模块，通过**混合链接 (Hybrid Linkage)** 机制驱动全系统运行。
4.  **`init/` (底座层)**: 包含 `BaseMembrane`（带物理沙盒）、`Bootloader` 与系统创世脚本 `genesis.py`。
5.  **`membrane/` (膜层)**: 膜协议实现（`MembraneValidator`, `TriggerEngine`, `AuditLogger`）。
6.  **`bootstrap.py` (萌发点)**: 系统创世的唯一物理入口。
7.  **`gene_stitcher.py` (基因缝合器)**: MEMRL Q 策略 → RFC 自治进化管道桥接器。

## 🗂️ Engine 模块分类 (Engine Module Classification)

`engine/` 目录下 34 个模块按职责分为 6 类（子目录为架构标注，文件当前在 `engine/` 根层以保持导入兼容性）：

| 子目录 | 职责 | 模块 |
|--------|------|------|
| `core/` | 核心基础设施 | `agent_daemon_base`, `cognitive_bus`, `cognitive_gateway`, `membrane_gateway` |
| `workers/` | 具体工作节点 | `universal_worker`, `copilot_worker`, `gemini_worker`, `opencode_worker`, `kiro_adapter` |
| `adapters/` | 外部系统适配器 | `llm_adapter`, `synapse_hub`, `bos_agent_router_bridge`, `a2a_protocol` |
| `telemetry/` | 可观测性 | `health_check`, `metrics`, `resource_telemetry`, `performance_benchmark`, `leviathan_dashboard` |
| `services/` | 业务逻辑服务 | `task_manager`, `ils_engine`, `uri_router`, `capability_registry`, `archetype_distiller`, `causality_resonance_engine`, `primordial_toolkit`, `refinement_daemon` |
| `utils/` | 工具函数 | `rwlock`, `env_resolver`, `context_compressor`, `compute_harvester`, `vector_indexer`, `sync_usage_to_eu`, `worker_profile`, `mutation_validator` |

## 🛠️ 核心机制 (Key Mechanisms)

### 1. 物理自恰 (Physical Consistency)
系统采用 **相对路径符号链接 (Relative Symlinks)** 确保内核器官与种子库保持强实时同步，消除了传统拷贝带来的代码分叉问题。

### 2. 智慧遗传 (Reverse-Transcription)
通过 `ArchetypeDistiller`，系统运行过程中产生的优秀逻辑可被自动萃取、去状态化，并回填至 `archetypes/` 库，实现进化的累积。

### 3. 底层沙盒 (Iron Sandbox)
集成 Python `sys.addaudithook` 审计钩子，所有基于 `BaseMembrane` 的器官均在受控环境下运行，严禁非授权的高危系统调用。

---
*“即便文明毁灭，只要这颗种子还在，SharedBrain 就能在几秒钟内重建宇宙。”*
