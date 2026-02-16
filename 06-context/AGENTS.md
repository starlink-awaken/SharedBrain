---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 06-context/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L3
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



# 06 CONTEXT LAYER (上下文层)


---

## OVERVIEW

06-context 是 SharedBrain 的上下文层，定义了系统的“正在做什么”。它包含活跃的 RFC 提案、进行中的项目以及会话记录。

---

## STRUCTURE (L-1 Derived)

```
06-context/
├── 01-rfc/          # 提案维度：活跃、归档、模板 (Dynamics + Will)
├── 02-projects/     # 项目维度：当前项目、里程碑 (Fabrication)
└── 03-sessions/     # 会话维度：会话记录、上下文快照 (Cognition + Mnemosyne)
```

---

## WHERE TO LOOK

| 任务 | 位置 | 说明 |
|:---|:---|:---|
| **查提案** | 01-rfc/active/ | 正在审议的 RFC |
| **查项目** | 02-projects/active/ | 正在进行的项目 |
| **查会话** | 03-sessions/current/ | 当前会话上下文 |

---

## CONVENTIONS

- **命名规范**: 目录采用 `XX-name`，文件采用 `kebab-case.md`。
- **RFC 流程**: 必须遵循 `04-governance/03-protocols/rfc.md`。
- **项目管理**: 必须遵循任务生命周期协议。

---

## NOTES

- L3 是 L2 治理规则的实例化层。
- 上下文是 Agent 冷启动的重要依据。

---

_— @Worker-Claude, 2026-02-14_
