---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# ADR-002: 三层 Nucleus 架构 (Z-Spore / Z-Microkernel / Z-Core)

**Status:** Accepted

**Date:** 2026-03-25

**Deciders:** Phase 5 Team

**参考文档：** `docs/20-architecture/40-vnext-layer-model.md`

---

## Context

SharedBrain B-OS 的核心挑战之一是：**如何在多 Agent、多器官（organ）系统中建立统一的治理、运行和演化机制？**

系统包含多个 D-organs（如 D-Immunity、D-Memory、D-Genesis 等），每个 organ 都是独立的 Agent 功能模块。系统面临的架构问题包括：

- **治理权威缺失**：谁有权定义系统规则？谁来批准架构变更？
- **运行时耦合**：各器官之间通过何种机制通信？如何避免直接依赖导致的耦合？
- **演化机制缺失**：系统如何积累最佳实践并自我进化？archetype 和 gene 如何管理？
- **物理安全边界**：如何确保器官在受控环境中运行？

传统方案是采用中心化的管理器或微内核，但这些方案在 AI Agent 系统中面临独特挑战：Agent 的意图是动态的、工具是异构的、演化是持续性的。

---

## Decision

采用 **三层 Nucleus 架构**，将系统分为 Z-Spore（种子层）、Z-Microkernel（运行时内核）、Z-Core（治理层）：

```
┌─────────────────────────────────────────────┐
│                 Z-Spore (Seed/SSOT)         │  ← 系统引导 + archetype 注册表
│  bootstrap.py → gene_stitcher → archetypes  │
└────────────────────┬────────────────────────┘
                     │ read DNA / archetype definitions
┌────────────────────▼────────────────────────┐
│             Z-Microkernel (Runtime)           │  ← EventBus、RPC、编排
│  EventBus.publish() / ExecutionCoordinator   │
└────────────────────┬────────────────────────┘
                     │ enforces Z-Core laws
┌────────────────────▼────────────────────────┐
│               Z-Core (Governance)             │  ← 公理、意图、RFC 流程
│  L0-Genome / L1-Intent / L2-Law             │
└─────────────────────────────────────────────┘
```

### Z-Spore — 生命周期种子与单一事实来源

**路径：** `nucleus/Z-Spore/`

作为系统的 Single Source of Truth (SSOT)，包含：

- `dna/` — 20+ 核心基因，定义系统本体论和物理规则
- `archetypes/` — 100+ 蓝图，跨生命周期的最佳实践
- `engine/` — 34 个 Python 模块，提供 bootstrap、distiller、validators、workers
- `init/base_membrane.py` — BaseMembrane + 物理沙箱（`sys.addaudithook`）
- `gene_stitcher.py` — MEMRL Q-strategy → RFC 自主演化管道桥接

**关键机制：**
- **物理自洽性**：相对符号链接保持内核器官与种子的实时同步
- **反向转录**：ArchetypeDistiller 自动提取良好的运行时逻辑并回填 `archetypes/`
- **铁沙箱**：`sys.addaudithook` 审计——所有 BaseMembrane 器官在受控环境中运行

### Z-Microkernel — 运行时内核

**路径：** `nucleus/Z-Microkernel/`

运行时编排引擎，提供异步事件总线、器官注册表、工作器编排、RPC 路由和基础设施服务：

- `organs/` — 内核-器官桥接实现（event_bus、event_router 等）
- `orchestrator/` — 任务和工作器编排（CopilotWorker、GeminiWorker 等）
- `infrastructure/` — fs_watcher、storage
- `mesh/` — 节点网格/分布式协调
- `engine/` — 核心执行引擎

**关键机制：**
- `EventBus.publish()` 实现器官间的异步发布-订阅，实现松耦合
- 所有 D-organs 依赖 EventBus，但不直接依赖彼此

### Z-Core — 治理层

**路径：** `nucleus/Z-Core/`

绝对权威层，位于所有 D-organs 之上，不涉及业务逻辑：

- `L0-Genome/` — 基因组层——不可变公理和物理规则
- `L1-Intent/` — 意图层——策略、路线图、长期方向
- `L2-Law/` — 法律层——跨域宪法、治理协议、RFC 机制

**访问控制：**
- 读：所有 Agent
- 写：仅 `@Prime`
- 演化：通过 RFC 流程，需 `@Prime` 批准

---

## Consequences

### 正面

- **治理权威明确**：Z-Core 提供了系统级别的规则制定和演化机制，所有器官必须遵守 L2-Law 规则
- **运行时松耦合**：通过 EventBus 的发布-订阅模式，各器官之间无需直接依赖，事件总线成为唯一的事实通信渠道
- **演化机制内置**：GeneStitcher 将 MEMRL 的强化学习成果通过 RFC 管道转化为 archetype 更新提案，确保演化是受控的
- **物理安全隔离**：BaseMembrane 通过 `sys.addaudithook` 实现沙箱审计，Z-Spore 提供受控的 bootstrap 环境
- **单一事实来源**：Z-Spore 作为 SSOT，所有内核器官通过相对符号链接保持同步，避免配置漂移

### 负面

- **复杂性增加**：三层架构引入了额外的抽象层，理解和调试需要跨越多个目录
- **性能开销**：EventBus 的异步发布-订阅模式相比直接函数调用有额外开销
- **治理僵化风险**：RFC 流程虽然是受控演化的保障，但可能减缓快速迭代
- **三层职责边界模糊**：某些逻辑可能同时属于两层（如 Z-Microkernel 的 organ registry 同时服务运行时和治理需求）

### 权衡

三层架构的核心权衡是**短期复杂度 vs 长期可演化性**：

- 短期内，引入 Z-Spore/Z-Microkernel/Z-Core 的额外抽象层增加了理解和开发成本
- 长期内，Z-Core 的 RFC 治理机制和 Z-Spore 的 archetype 演化机制使得系统可以在不破坏现有功能的前提下持续进化

这一权衡对于 SharedBrain B-OS 的目标（自治进化的多 Agent 系统）是合理的——系统的复杂性本身就要求分层的治理和运行时机制，而非扁平的模块集合。
