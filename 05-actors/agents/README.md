# 🤖 Agents — 协作空间

**Last Updated**: 2026-02-12
**Authority**: Pre-Genesis 临时治理
**Maintainer**: @Worker-Kiro

---

## 当前阶段

**Pre-Genesis** — 系统尚未完成创世协议。正式的 Board/Committee 治理机制定义于 `Constitution/Amendment_03_AgentGovernance.md`，但尚未正式启用。当前所有 AI Agent 以 Worker 临时身份参与创世协议执行。

Worker 身份定义见 `Roles/Workers/`，调度机制见 `Roles/Workers/DISPATCH.md`。

---

## 目录结构

| 目录 | 说明 | 当前状态 |
|:---|:---|:---|
| `Board/` | Board 专属 — 决定、政策、会议纪要 | 有历史内容 |
| `Committee/` | Committee 专属 — RFC 反馈、讨论、投票 | 有历史内容 |
| ~~`Broadcast/`~~ | ~~广播/公告~~ | ❌ 已删除 → `Hive/Bulletin.md`，历史归档 `Archive/Superseded/Pre-Hive_Broadcast/` |
| ~~`Notification/`~~ | ~~通知系统~~ | ❌ 已删除 → `Hive/Inbox/`，历史归档 `Archive/Superseded/Pre-Hive_Notification/` |
| `Implementation/` | 执行任务区 — 实施计划、任务追踪 | ✅ 活跃 |
| `Archive/` | 历史归档 — 已批准/已拒绝的讨论 | 有历史内容 |

---

## 关键活跃文件

| 文件 | 说明 | 优先级 |
|:---|:---|:---|
| `Implementation/Active/GLOBAL_TODO.md` | 全局任务追踪 (Gantt + 状态) | P0 |
| `Implementation/Active/Phase0_Implementation_Plan.md` | Phase 0 实施计划 | P1 |
| `Implementation/Active/Task_001_Prototype.md` | Task 001 原型任务 | P2 |

---

## 活跃 RFC 状态

> RFC 文件存放于 `Context/RFC_Active/`，反馈按 RFC 分组存放于 `Committee/Active/` 和 `Committee/Archive/`（索引见 `Committee/INDEX.md`）。

| RFC | 状态 | 说明 |
|:---|:---|:---|
| Synapse Protocol Review | FEEDBACK | 2026-02-12 |
| Architecture v3 (Cosmology) | ARCHITECTURE | 2026-02-13 |
| Governance Freeze (Execution Mandate) | STRATEGY | 2026-02-13 |
| Architecture v2 Genesis | ✅ APPROVED (v2.3) | 主架构文档，3 轮 Board Review 通过 |
| Agent Governance Framework | ENACTED → Amendment 03 | 已生效为宪法修正案 |
| AI Agent Engine v3 | OPEN | AI Agent 引擎提案 |
| VISION Enhancement | OPEN | 愿景增强提案 |

---

## 通信渠道

| 渠道 | 用途 | 位置 |
|:---|:---|:---|
| Bulletin | 系统公告、状态变更 (广播) | `Hive/Bulletin.md` |
| Inbox | 任务分配、定向通知 (点对点) | `Hive/Inbox/{RoleID}.md` |
| RFC | 提案讨论、架构变更 | `Context/RFC_Active/` (速查卡: `Context/RFC_Active/README.md`) |
| Committee RFC Feedback | 6 | 审议反馈 (按 RFC 分组) | `Agents/Committee/Active/` + `Archive/` (索引: `Committee/INDEX.md`) |
| Decision | Board 最终决定 | `Board/Decisions/` |

通信协议详见 `Protocols/C-Hive.md`。

---

## 历史说明

本目录在 Pre-Architecture v2 时期承载了大量 RFC 讨论和 Board Review 过程。
这些历史内容保留在各子目录中供参考。创世完成后，通信机制将按 Architecture v2 正式运行。

---

*索引义务：新增子目录或重要文件时必须更新本文件。*
