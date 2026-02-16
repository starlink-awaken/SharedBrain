---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 01-philosophy/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L-1
Constraint: AXIOM-LOCKED
---

---


## 0. 形式化摘要 ≝

```
PhilosophyDoc ≝ {Principles, Dimensions, Relations}
∀x ∈ PhilosophyDoc: consistent(x) ∧ derivable(x)
```

---


# 01 PHILOSOPHY LAYER (哲学层)


---

## OVERVIEW

01-philosophy 是 SharedBrain 的方法论层，定义了系统的“怎么做”。它包含 12 维度哲学框架、哲学总纲以及派生出的各种应用理论。

---

## STRUCTURE (L-2 Derived)

```
01-philosophy/
├── 01-constitution/ # 哲学总纲：元元模型的根本大法
├── 02-dimensions/   # 12维度：本体、认知、约束、演化等
└── 03-theory/       # 应用理论：记忆系统、建模方法、模式
```

---

## WHERE TO LOOK

| 任务           | 位置                                       | 说明             |
| :------------- | :----------------------------------------- | :--------------- |
| **查总纲**     | 01-constitution/philosophy-constitution.md | 哲学核心原则     |
| **查维度**     | 02-dimensions/                             | 12维度定义       |
| **查记忆理论** | 03-theory/memory-system.md                 | 记忆系统设计原则 |
| **查建模方法** | 03-theory/obr-modeling.md                  | OBR 建模理论     |
| **查模式**     | 03-theory/agent-patterns.md                | Agent 设计模式   |

---

## CONVENTIONS

- **命名规范**: 目录采用 `XX-name`，文件采用 `kebab-case.md`。
- **推导规则**: 理论必须从 12 维度中推导而来。
- **自洽性**: 维度之间不得存在根本矛盾 (P-2)。

---

## NOTES

- 01-philosophy 指导 L0 的形式化。
- 理论必须可转化为行动 (P-3)。

---

_— @Worker-Claude, 2026-02-14_
