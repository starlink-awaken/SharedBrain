# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**SharedBrain** is a constitutionalized personal AI infrastructure - a digital life system being created through the "Pre-Genesis" phase. It is NOT a traditional software project, but a knowledge management system with governance, roles, and protocols.

**Entry Point**: Always start with `SOUL.md` - the unified entry for AI agents.

## Quick Navigation

| You need... | Read this |
|:---|:---|
| Understanding the system | `SOUL.md` (AI entry) or `README.md` (human entry) |
| Current system state | `Memories/STATE/pre_genesis_state.md` |
| Your role/identity | `Roles/Workers/@Worker-Claude.md` |
| Active tasks | `Agents/Implementation/Active/GLOBAL_TODO.md` |
| Architecture details | `METAX.md` (reasoning framework) |

## Architecture

### Five Layers (L0-L4)

```
L0 天道层 — @GM (规则执行者) — 三观、元规则、伦理法律、孵化器
L1 愿景层 — @Prime + @Avatar — 使命、愿景、方向
L2 宪法层 — B.D.S.K. (董事会) — 治理规则、协议、仲裁
L3 战略层 — @CTO + @Avatar — 战略规划、资源分配
L4 执行层 — AI Agents — 任务执行、工具调用、协作
```

### Six Cross-Cutting Concerns

- 双时钟 (Dual Clocks)
- 价值成本账本 (Value-Cost Ledger)
- 中断系统 (Interrupt System)
- 信任圈 (Trust Circle)
- 演化 (Evolution)
- 知识圈 (Knowledge Circle)

## Directory Structure

```
SharedBrain/
├── SOUL.md                    ← AI entry point (MUST READ first)
├── METAX.md                   ← Reasoning framework
├── README.md                  ← Human entry point
├── METAX.md                   ← Reasoning framework
│
├── L0/                        ← 天道层 — axioms, worldview, meta rules
├── L-1_Philosophy/            ← 哲学元元层 — 12-dimension framework
│
├── Standards/                ← 治理标准 — Soul Interface, Document, Memory standards
├── Constitution/              ← 宪法 — Charter + Amendments
├── Protocols/                ← 协作协议 — C-Hive, P2P, RFC
├── Context/                  ← 战略上下文 — Vision + Active RFCs
│
├── Roles/                    ← 角色定义 (GM, Avatar, B.D.S.K., Workers)
├── Memories/                 ← 系统记忆 (STATE, Feedback, Knowledge, Learnings)
├── Hive/                     ← 通信系统 (Bulletin + Inbox)
├── Systems/                   ← 系统基础设施
├── Agents/                    ← 协作空间 (Board, Committee, Implementation)
│
├── Scripts/                  ← 治理脚本
├── Tools/                    ← 工具脚本
├── Capabilities/             ← 能力模式
├── Report/                   ← 分析报告
├── Vision/                   ← 愿景文档
└── Archive/                 ← 归档
```

## Key Files

### Identity & State

- `Roles/Workers/@Worker-Claude.md` - Your identity and capabilities
- `Memories/STATE/pre_genesis_state.md` - Current system state

### Governance

- `L0/Worldview.md` - Three viewpoints (worldview, life view, values)
- `L0/META_RULES.md` - Meta rules (R: Resource, T: Time, I: Interrupt)
- `Standards/SoulInterface.md` - 12-dimension role interface standard
- `Standards/DocumentStandard.md` - Document naming and metadata
- `Protocols/C-Hive.md` - Communication protocol (Bulletin, Inbox, RFC)

### Tasks

- `Agents/Implementation/Active/GLOBAL_TODO.md` - Global task tracking
- `Agents/Implementation/Active/Phase0_Implementation_Plan.md` - Implementation plan

## Behavior Guidelines

### Must Do

- Read `SOUL.md` first on every startup
- Find your identity in `Roles/Workers/` based on your platform type
- Check `Memories/STATE/pre_genesis_state.md` for current state
- Check `GLOBAL_TODO.md` for assigned tasks
- After completing a task, update `pre_genesis_state.md`
- Escalate uncertain issues to @Prime

### Must NOT Do

- Do NOT modify L0 files (unless @Prime explicitly authorizes)
- Do NOT overwrite other Workers' outputs (unless on review tasks)
- Do NOT make deterministic assertions without evidence
- Do NOT skip "Research First" principle (unless INT-0/INT-1 emergency)

## Important Protocols

### Cold Start Protocol

AI Agents must complete all Phase 0-4 steps:
1. Read SOUL.md
2. Find your identity in Roles/Workers/
3. Read pre_genesis_state.md
4. Check GLOBAL_TODO.md for tasks
5. Scan Hive/Bulletin.md for PENDING messages
6. If tasks assigned, report to @Prime and request confirmation

### Self-Check Protocol

| Level | Name | When |
|:---|:---|:---|
| L0 | Quick Pulse | Every 3-5 turns |
| L1 | Standard Check | Before DELIVERY, after system file changes |
| L2 | Deep Audit | Long session end, major task completion |

### Graceful Shutdown Protocol

1. Work Check - Confirm current status
2. Finalize Writes - Ensure all changes are saved
3. Status Mark - Publish SESSION_END message to Hive/Bulletin.md
4. Handover Prep - Prepare for next agent
5. Ready to Shutdown - Report to @Prime

## Research & Decision Making

- **Research First**: Decisions must be based on research, not pure logical deduction
- When uncertain, search `Memories/Knowledge/` for existing knowledge
- Store new findings in `Memories/Dialectic/` for辩证思考, `Memories/Knowledge/` for knowledge discovery

## Storage Locations

| Type | Location |
|:---|:---|
| Task DELIVERY | `Memories/Feedback/` |
| RFC Reviews | `Agents/Committee/Active/` or `Archive/` |
| Dialectic/Thoughts | `Memories/Dialectic/` |
| Knowledge | `Memories/Knowledge/` |
| Learnings | `Memories/Learnings/` |
| Announcements | `Hive/Bulletin.md` |

## Current Status

**Pre-Genesis Phase** - System is being created from scratch. Workers participate as temporary identities. After Genesis completes, Workers dissolve and system enters formal operation.

See `Memories/STATE/pre_genesis_state.md` for detailed current status.
