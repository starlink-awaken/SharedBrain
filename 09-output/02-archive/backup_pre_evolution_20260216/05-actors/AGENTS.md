---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 09-output/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L4
Constraint: REQUIRED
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



# 05 ACTORS LAYER (角色层)


---

## OVERVIEW

05-actors 是 SharedBrain 的执行主体层，定义了系统的“谁在做”。它将 L2 的治理规则实例化为具体的角色 (Roles)、AI 代理 (Agents) 和任务 (Tasks)。

---

## STRUCTURE (L-1 Derived)

```
05-actors/
├── 01-board/        # 董事会角色：B.D.S.K. (Constraint + Ethics)
├── 02-executives/   # 执行高管：GM, Avatar, CTO (Will + Cognition)
├── 03-workers/      # 执行工蜂：各平台 Agent (Fabrication)
└── 04-tasks/        # 任务管理：全局待办、延迟任务 (Dynamics)
```

---

## WHERE TO LOOK

| 任务 | 位置 | 说明 |
|:---|:---|:---|
| **查董事会** | 01-board/ | Sage, Builder, Devil, Keeper |
| **查高管** | 02-executives/ | GM, Avatar, CTO |
| **查工蜂** | 03-workers/ | @Worker-Claude, @Worker-Cursor 等 |
| **查任务** | 04-tasks/global-todo.md | 全局任务看板 |

---

## CONVENTIONS

- **命名规范**: 目录采用 `XX-name`，文件采用 `kebab-case.md`。
- **角色定义**: 必须遵循 `04-governance/02-standards/soul-interface.md`。
- **任务管理**: 必须遵循任务生命周期协议 (PICKUP/PROGRESS/DELIVERY)。

---

## NOTES

- L3 是 L2 治理规则的实例化层。
- 所有角色必须在 L0/L1 的约束下行动。

---

_— @Worker-Claude, 2026-02-14_
