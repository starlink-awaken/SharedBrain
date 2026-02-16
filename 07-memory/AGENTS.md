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



# 07 MEMORY LAYER (记忆层)


---

## OVERVIEW

07-memory 是 SharedBrain 的记忆中枢，负责系统状态的持久化、知识的沉淀和经验的积累。它是 L-1 Memory System 理论的物理实现。

---

## STRUCTURE (L-1 Derived)

```
07-memory/
├── 01-feedback/     # 任务反馈：PICKUP/PROGRESS/DELIVERY (Episodic)
├── 02-knowledge/    # 知识库：结构化知识 (Semantic)
├── 03-learnings/    # 经验库：复盘总结 (Semantic)
├── 04-state/        # 系统状态：快照、版本 (Working)
├── 05-dialectic/    # 辩证思考：冲突与综合 (Cognition)
└── 06-ideas/        # 灵感池：未成形的想法 (Will)
```

---

## WHERE TO LOOK

| 任务 | 位置 | 说明 |
|:---|:---|:---|
| **查反馈** | 01-feedback/ | 任务执行记录 |
| **查知识** | 02-knowledge/ | 沉淀的知识 |
| **查状态** | 04-state/pre-genesis-state.md | 当前系统状态 |
| **查经验** | 03-learnings/ | 成功/失败教训 |

---

## CONVENTIONS

- **命名规范**: 目录采用 `XX-name`，文件采用 `kebab-case.md`。
- **存储原则**: Markdown 优先，向量索引辅助。
- **生命周期**: Watch → Index → Search → Compact。

---

## NOTES

- 记忆层是 Agent 冷启动的核心依赖。
- 任何重要产出都应归档至此。

---

_— @Worker-Claude, 2026-02-14_
