---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: CLAUDE.md/INDEX.md
Updated: '2026-02-15'
Created: 2026-02-15
Layer: L4
Constraint: REQUIRED
Type: Knowledge
---

# CLAUDE.md


---

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**SharedBrain** is a constitutionalized personal AI infrastructure - a digital life system being created through the "Pre-Genesis" phase. It is NOT a traditional software project, but a knowledge management system with governance, roles, and protocols.

**Entry Point**: Always start with `SOUL.md` - the unified entry for AI agents.

## Quick Navigation

| You need... | Read this |
|:---|:---|
| Understanding the system | `SOUL.md` (AI entry) or `README.md` (human entry) |
| Current system state | `07-memory/04-state/pre-genesis-state.md` |
| Your role/identity | `05-actors/03-workers/@worker-claude.md` |
| Active tasks | `05-actors/04-tasks/global-todo.md` |
| Architecture details | `METAX.md` (reasoning framework) |

## 🏗️ 架构与治理依据 (Architecture & Governance)

SharedBrain 采用 **Ten-Pillar (00-10) 架构**。为了避免信息冗余，具体定义见相关入口：

- **系统内核 (Kernel)**: [`SOUL.md`](./SOUL.md) — 意识对齐、元规则、冷启动协议。
- **推演引擎 (Engine)**: [`METAX.md`](./METAX.md) — 逻辑推演过程与 OBR 建模。
- **系统黄页 (Registry)**: [`AGENTS.md`](./AGENTS.md) — **全量目录树**、命名规范、物理文件索引。

### 核心物理映射 (Core Mapping)

| 逻辑概念 | 物理路径 |
| :--- | :--- |
| **天道层 (L0)** | `02-heaven/` |
| **当前任务/状态** | `07-memory/04-state/pre-genesis-state.md` |
| **全局待办** | `05-actors/04-tasks/global-todo.md` |
| **通信蜂群** | `08-infrastructure/01-hive/` (Bulletin/Inbox) |
| **交付/反馈** | `07-memory/01-feedback/` |

## Available Commands

### Governance Scripts

```bash
# Run governance compliance check (Standards + Protocols validation)
python 10-support/01-scripts/governance_check.py

# Run link validation
python 10-support/01-scripts/link_check.py

# Run synapse scan
python 10-support/01-scripts/synapse_scan.py
```

### Testing

```bash
# Run project tests
python -m pytest tests/ -v
```

## 📂 完整目录与关键文件

完整的目录结构、关键文件索引和命名规范见 **[`AGENTS.md`](./AGENTS.md)**。
冷启动核心文件见 **[`SOUL.md` Part V](./SOUL.md)**。

## 📜 行为准则与协议 (Behavior & Protocols)

所有行为准则、冷启动协议、自检协议以及下线协议均已统一维护在 **[`SOUL.md`](./SOUL.md)** 中。

**Claude Code 必须严格遵守 SOUL.md 中的 Part IV (行为准则) 进行操作。**

## Research & Decision Making

- **Research First**: Decisions must be based on research, not pure logical deduction
- When uncertain, search `07-memory/02-knowledge/` for existing knowledge
- Store new findings in `07-memory/03-dialectic/` for 辩证思考, `07-memory/02-knowledge/` for knowledge discovery

## Storage Locations

| Type | Location |
|:---|:---|
| Task DELIVERY | `07-memory/01-feedback/` |
| RFC Reviews | `06-context/01-rfc/active/` |
| Dialectic/Thoughts | `07-memory/03-dialectic/` |
| Knowledge | `07-memory/02-knowledge/` |
| Learnings | `07-memory/03-learnings/` |
| Announcements | `08-infrastructure/01-hive/Bulletin.md` |

## Current Status

**Pre-Genesis Phase** - System is being created from scratch. Workers participate as temporary identities. After Genesis completes, Workers dissolve and system enters formal operation.

See `07-memory/04-state/pre-genesis-state.md` for detailed current status.
