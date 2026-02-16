---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 03-vision/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L1
Constraint: STRICT
---

---


# 03 VISION LAYER (愿景层)


---

## 0. 形式化摘要 ≝

```
VisionLayer ≝ {Mission, Strategy, Roadmap}
∀v ∈ VisionLayer: aligned(v, L0) ∧ actionable(v)
```

---

## OVERVIEW

03-vision 是 SharedBrain 的战略层，定义了系统的“去哪里”。它将 L0 的天道规则转化为具体的使命、战略和执行路线图。

---

## STRUCTURE (L-1 Derived)

```
03-vision/
├── 01-mission/      # 使命维度：使命、愿景、方向 (Being + Will)
├── 02-strategy/     # 战略维度：核心战略、竞争策略 (Cognition + Dynamics)
└── 03-roadmap/      # 执行维度：路线图、里程碑 (Fabrication + Time)
```

---

## WHERE TO LOOK

| 任务       | 位置                              | 说明         |
| :--------- | :-------------------------------- | :----------- |
| **查使命** | 01-mission/mission-statement.md   | 核心存在意义 |
| **查愿景** | 01-mission/vision-statement.md    | 终极目标     |
| **查方向** | 01-mission/strategic-direction.md | 发展指引     |
| **查战略** | 02-strategy/core-strategy.md      | 实现路径     |
| **查路线** | 03-roadmap/master-roadmap.md      | 时间规划     |

---

## CONVENTIONS

- **命名规范**: 目录采用 `XX-name`，文件采用 `kebab-case.md`。
- **推导规则**: L1 必须从 L0 派生，不得违背元规则。
- **验证标准**: 所有战略目标必须可量化 (NorthStar)。

---

## NOTES

- L1 指导 L2 (Governance) 和 L3 (Context)。
- 战略调整需经过 Board 审议。

---

_— @Worker-Claude, 2026-02-14_
