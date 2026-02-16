---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 07-memory/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L4
Constraint: REQUIRED
Maintainer: '@Keeper (Post-Genesis) / @Worker-Kiro (Pre-Genesis)'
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



# 🧠 07-memory — 系统记忆存储

**Last Updated**: 2026-02-15

---

## 目录结构

| 目录 | 说明 | 写入者 |
|:---|:---|:---|
| `01-feedback/` | 任务生命周期反馈 (PICKUP/DELIVERY) | 执行任务的 Agent |
| `02-knowledge/` | 结构化知识沉淀 | @Sage / Protocol D |
| `03-learnings/` | 经验教训和模式 | @Keeper / Protocol C |
| `04-state/` | 系统实时状态快照 | 所有 Agent（完成任务后更新） |
| `05-dialectic/` | 辩证思考记录 | @Sage |
| `06-ideas/` | 创意和灵感捕获 | 任何 Agent |

## 关键文件

| 文件 | 说明 | 优先级 |
|:---|:---|:---|
| `04-state/pre-genesis-state.md` | Pre-Genesis 阶段系统状态 | P0 |
| `01-feedback/` | 任务反馈文件 (`04-governance/02-standards/soul-interface.md` §10) | P1 |
| `02-knowledge/` | 调研报告和知识沉淀 | P3 |

## 写入规则

> 详细规范见 `04-governance/02-standards/memory-management.md`

1. 所有 Agent 完成任务后必须更新 `04-state/pre-genesis-state.md`
2. 任务反馈文件命名: `{task-id}--{agent-id}--{type}.md` (kebab-case，见 Soul Interface §10.3)
3. 知识文件命名: `{主题}.md` 或描述性名称
4. 不要在 `07-memory/` 根目录放散文件，归入对应子目录

---

*索引义务：新增子目录时必须更新本文件。*
