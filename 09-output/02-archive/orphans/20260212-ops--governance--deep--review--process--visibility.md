---
Status: 'ACTIVE'
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: '09-output/INDEX.md'
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: 'L4'
Constraint: 'REQUIRED'
Author: '@Worker-Kiro (Session 9)'
Date: '2026-02-12'
Type: '深度分析报告 (Deep Review)'
---
## 0. 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。



# 🔍 治理深度回顾 — 流程可见性与治理缺口分析


---



**Requested by**: @Prime

---

## 0. 背景

@Prime 在 Session 9 中提出"举一反三"的要求：RFC 流程对 Agent 不可见只是冰山一角，是否还有类似的场景？能否找到更通用、更优雅的解决方案？治理工作是否有遗漏？

本报告对 SharedBrain 全部协议/标准/流程进行系统性审查，识别"流程可见性缺口"，并提出通用解决方案。

---

## 1. 问题定义

### 1.1 根因

SharedBrain 的 AI Agent 是无状态的 — 每次会话都是冷启动。冷启动路径决定了 Agent 能"看到"什么：

```
冷启动路径: SOUL.md → Worker PROFILE → pre_genesis_state.md → DISPATCH.md → Bulletin → Inbox
```

问题在于：**协议和标准定义了"系统应该怎么运行"，但冷启动路径没有把这些操作规程暴露给 Agent。**

Agent 知道"SharedBrain 是什么"（SOUL.md Part I），知道"我是谁"（PROFILE），知道"当前状态"（STATE），但不知道"遇到具体场景该怎么操作"。

### 1.2 证据

| 事件 | 根因 | 后果 |
|:---|:---|:---|
| @Worker-Copilot 将 RFC 审议反馈放在 `Memories/Feedback/` | 不知道 RFC 反馈的唯一存储位置是 `Agents/Committee/RFC_Feedback/` | 反馈散落，流程不可追踪 |
| 部分 Worker 不产出 DELIVERY 反馈文件 | 不知道 SI §10 任务生命周期协议的具体要求 | 知识无法沉淀 |
| 文档命名不一致 | 不知道 `Standards/DocumentStandard.md` 的命名规范 | 文件检索困难 |

---

## 2. 全面审查：流程可见性矩阵

对 SharedBrain 全部 12 个核心流程/协议/标准进行冷启动可见性评估：

| # | 流程/标准 | 定义位置 | 冷启动可见？ | Agent 知道 HOW？ | 影响等级 | 失败证据 |
|:---|:---|:---|:---|:---|:---|:---|
| 1 | RFC 审议流程 | C-Hive §5 | ❌ 不可见 | ❌ | 🔴 HIGH | Copilot 反馈放错位置 |
| 2 | 任务生命周期 (PICKUP/DELIVERY) | SI §10 | ⚠️ 部分 | ⚠️ | 🟡 MEDIUM | 部分 Worker 不产出 DELIVERY |
| 3 | Hive 消息写入 | C-Hive §2-§3 | ❌ 不可见 | ❌ | 🟡 MEDIUM | 无 Worker 主动发布 Bulletin |
| 4 | Hive 消息读取 | SI §3 Phase 3 | ✅ 可见 | ✅ | 🟢 LOW | — |
| 5 | 文档标准 (命名/元数据) | DocumentStandard.md | ❌ 不可见 | ❌ | 🟡 MEDIUM | 命名不一致 |
| 6 | 记忆管理 (存储位置) | MemoryManagement.md | ❌ 不可见 | ❌ | 🟡 MEDIUM | 记忆放错目录 |
| 7 | 治理运营化 (7 项清单) | GovernanceOps.md | ❌ 不可见 | ❌ | 🟢 LOW | 仅影响标准创建 |
| 8 | 会话连续性 | SessionContinuity.md | ⚠️ 部分 | ⚠️ | 🟢 LOW | SI §3 覆盖基础 |
| 9 | 资产注册 | SI §7.1 + AssetRegistry | ⚠️ 部分 | ❌ | 🟢 LOW-MED | 注册表可能滞后 |
| 10 | 调度/任务分配 | DISPATCH.md | ✅ 可见 | ✅ | 🟢 LOW | — |
| 11 | 违规处理 | GovernanceOps §2 | ❌ 不可见 | ❌ | 🟢 LOW | Pre-Genesis 少见 |
| 12 | 影响传播 | C-Hive §4 | ❌ 不可见 | ❌ | 🟡 MEDIUM | 变更不传播 |

**统计**: 12 个流程中，仅 2 个完全可见 (17%)，3 个部分可见 (25%)，7 个完全不可见 (58%)。

---

## 3. 治理缺口分析

除流程可见性外，以下治理机制尚未定义：

| # | 缺口 | 描述 | 优先级 | 建议 |
|:---|:---|:---|:---|:---|
| G-1 | 任务交接协议 | Worker A 将工作传递给 Worker B 时，缺乏结构化的上下文转移机制 | P1 | 定义交接清单，纳入 DISPATCH 或独立协议 |
| G-2 | 废弃协议 | 文件/目录/机制废弃时缺乏标准流程（当前靠临时决策） | P2 | 定义废弃清单 (归档/重定向/通知/索引更新) |
| G-3 | 交叉引用完整性 | 文档间引用无人校验，可能存在死链 | P2 | 纳入 @GM Patrol 或 Sprint Review |
| G-4 | Pre-Genesis 应急恢复 | 关键文件损坏/误操作时缺乏恢复流程 | P2 | 依赖 Git + @Prime God Mode，但应文档化 |
| G-5 | 知识收割触发器 | SI §10.7 定义了路径但未定义触发时机 | P3 | 绑定 Sprint 结束事件 |
| G-6 | Sprint 生命周期 | Pre-Genesis 的 Sprint 边界和审查触发未标准化 | P3 | 当前由 @Prime 有机驱动，Phase 1 再标准化 |

---

## 4. 通用解决方案：操作速查机制

### 4.1 设计哲学

问题的本质是：**协议/标准是"参考手册"（Reference Manual），但 Agent 需要的是"操作速查"（Quick Reference Card）。**

类比：
- 参考手册 = C-Hive.md 546 行 → 完整但不适合冷启动时阅读
- 操作速查 = 一张卡片，告诉你"遇到 X 场景，去读 Y 文件的 Z 章节"

### 4.2 方案：扩展 SOUL.md Part IV

在 SOUL.md Part IV（行为准则）中新增"操作速查"小节。理由：

1. SOUL.md 是冷启动的**保证入口** — 所有 Agent 必读
2. Part IV 是"行为准则" — 操作规程天然属于行为准则
3. 轻量级 — 只需 ~30 行，不会显著增加 SOUL.md 的长度
4. 可扩展 — 新协议/标准发布时，只需在速查表中加一行

### 4.3 速查表设计

按"场景 → 操作 → 参考"三列组织：

| 当你需要... | 操作要点 | 详细参考 |
|:---|:---|:---|
| 审议 RFC | 反馈文件存入 `Agents/Committee/RFC_Feedback/`，命名 `{RFC_ID}_{你的ID}.md` | `C-Hive §5` |
| 完成任务 | 产出 DELIVERY 文件至 `Memories/Feedback/`，更新 GLOBAL_TODO | `SI §10` |
| 发布公告 | 追加消息至 `Hive/Bulletin.md`，格式见 C-Hive §2 | `C-Hive §2-§3` |
| 创建文档 | 遵循命名规范和元数据头 | `DocumentStandard.md` |
| 存储记忆 | Dialectic/Knowledge/Learnings 分类存放 | `MemoryManagement.md` |
| 创建新标准 | 必须包含运营保障 7 项清单 | `GovernanceOps.md §1` |
| 创建新资产 | 登记至自己的资产管辖表 + 通知 AssetRegistry 更新 | `SI §7.1` |

### 4.4 补充：RFC 操作速查卡

鉴于 RFC 是最高频的治理流程，在 `Context/RFC_Active/README.md` 中创建独立的 RFC 操作速查卡，包含：
- RFC 状态机（一图看懂）
- 审议者操作步骤（5 步）
- 反馈文件模板
- 存储位置（唯一）

---

## 5. 建议的实施优先级

| 优先级 | 行动 | 预估工期 | 依赖 |
|:---|:---|:---|:---|
| P0 | SOUL.md Part IV 扩展（操作速查） | 本 Session | 无 |
| P0 | RFC 操作速查卡 (`Context/RFC_Active/README.md`) | 本 Session | 无 |
| P1 | 治理缺口 G-1 (任务交接协议) | Phase 0-B | DISPATCH v2.0 |
| P2 | 治理缺口 G-2 (废弃协议) | Phase 0-B | GovernanceOps |
| P2 | 治理缺口 G-3 (交叉引用完整性) | Phase 1 | @GM Patrol |
| P3 | 治理缺口 G-4~G-6 | Phase 1+ | 正式角色就位 |

---

## 6. 结论

SharedBrain 的治理框架在"定义"层面已经相当完整（6 个标准 + 4 个协议），但在"可发现性"层面存在系统性缺口 — 58% 的流程对冷启动 Agent 完全不可见。

根本原因不是标准不够，而是缺少一个**轻量级的操作发现机制**。通过在 SOUL.md Part IV 增加"操作速查"，可以用最小的成本解决这个系统性问题。

治理缺口方面，6 个已识别的缺口中，G-1（任务交接）优先级最高，建议在 Phase 0-B 中定义。其余可在正式角色就位后逐步补全。

---

*"好的治理不是写更多的规则，而是让现有的规则被看见、被执行。"*
*"Good governance isn't about writing more rules — it's about making existing rules visible and enforceable."*
