---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 00-origin/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L-2
Constraint: GENESIS-LOCKED
---

---


# 00 ORIGIN LAYER (起源层)


---

## 0. 形式化摘要 ≝

```
OriginLayer ≝ {MetaVision, MetaArch, Manifesto, Identity, Blueprint, Values, Legacy}
∀doc ∈ OriginLayer: derives(doc, L-1) ∧ anchors(doc, L0)
```

---

## OVERVIEW

00-origin 是 SharedBrain 的起点，定义了系统的“为什么”。它包含元愿景框架、核心宣言、身份定义以及长期发展的蓝图。

---

## STRUCTURE (L-2 Derived)

```
00-origin/
├── 01-meta-vision/  # 元愿景：愿景的愿景，演化机制 (MV-1~MV-6)
├── 02-meta-arch/    # 元架构：形式化框架，五元基元，生成算子
├── 03-manifesto/    # 愿景宣言：数字物种的核心承诺 (V1-V6)
├── 04-identity/     # 身份定义：系统人格与边界 (I1-I6)
├── 05-blueprint/    # 发展蓝图：北极星指标、目标体系 (B1-B6, G1-G6)
├── 06-values/       # 价值锚：核心价值观
└── 07-legacy/       # 传承机制：遗产与延续
```

---

## WHERE TO LOOK

| 任务         | 位置                               | 说明                     |
| :----------- | :--------------------------------- | :----------------------- |
| **查元愿景** | 01-meta-vision/meta-vision.md      | 愿景的元规则 (MV-1~MV-6) |
| **查元架构** | 02-meta-arch/INDEX.md              | 五元基元、生成算子       |
| **查宣言**   | 03-manifesto/vision-manifesto.md   | 核心使命 (V1-V6)         |
| **查身份**   | 04-identity/identity-definition.md | 我是谁 (I1-I6)           |
| **查方向**   | 05-blueprint/                      | 北极星与阶段目标         |
| **查价值**   | 06-values/value-anchors.md         | 行为准则                 |
| **查传承**   | 07-legacy/                         | 遗产与延续               |

---

## CONVENTIONS

- **命名规范**: 目录采用 `XX-name`，文件采用 `kebab-case.md`。
- **演化规则**: 遵循 Meta-Vision (MV-1) 进化原则。
- **验证标准**: 所有愿景目标必须可验证 (MV-2)。

---

## NOTES

- 00-origin 是 L-1 和 L0 的推导源头。
- 愿景的重大变更需由 @Prime 亲自批准。

---

_— @Worker-Claude, 2026-02-14_
