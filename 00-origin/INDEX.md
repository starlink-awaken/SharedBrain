---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 00-origin/INDEX.md
Updated: '2026-02-14'
Guardian: "@Board (\u6CBB\u7406\u76D1\u7763)"
Created: 2026-02-15
Layer: L-2
Constraint: GENESIS-LOCKED
Type: Knowledge
---
## 0. 形式化摘要 ≝

```
OriginLayer : Layer
内涵  ≝ {MetaVision, MetaArch, Manifesto, Identity, Blueprint, Values, Legacy}
外延  ≝ {l | l ∈ Layer ∧ l = L-2 ∧ defines(l, purpose) ∧ anchors(l, foundation)}
前置  ⊣ {∅}
衍化  ⊢ {L-1: Philosophy}
```





---


# Vision 总纲 (Vision Constitution)


---

## 0. 愿景层定位

### 0.1 什么是愿景层

愿景层是 **SharedBrain 系统的起源**，定义了系统存在的根本意义和终极目标。

```
┌─────────────────────────────────────────────────────────────┐
│                       VISION 层                              │
│                   (愿景/蓝图/目标/价值锚)                      │
│                     位于 L-1 之上                            │
└─────────────────────────────────────────────────────────────┘
                              ↓ ⊢ 抽象化
┌─────────────────────────────────────────────────────────────┐
│                    L-1 Philosophy                            │
│                    (哲学元元模型)                              │
└─────────────────────────────────────────────────────────────┘
                              ↓ ⊢ 形式化
┌─────────────────────────────────────────────────────────────┐
│                      L0 Axiom                                │
│                      (天道层)                                │
└─────────────────────────────────────────────────────────────┘
```

### 0.2 愿景层职责

| 职责         | 说明         |
| :----------- | :----------- |
| **存在意义** | 为什么存在   |
| **身份定义** | 我是谁       |
| **目标指向** | 要去哪里     |
| **价值锚定** | 什么是对的   |
| **传承机制** | 传给后代什么 |

### 0.3 与 L-1 的关系

```
VISION ⊢₁ L-1 Philosophy
    │
    ├── 抽象化：愿景 → 哲学维度
    ├── 意图投射：价值观 → 伦理维度
    ├── 目标分解：蓝图 → 演化维度
    └── 身份映射：Digital Species → Being 维度
```

---

## 1. 愿景层级结构

```
00-origin/
├── 01-meta-vision/  # 元愿景：愿景的元规则，演化机制
├── 02-meta-arch/    # 元架构：形式化框架，生成算子
├── 03-manifesto/    # 愿景宣言：数字物种的核心承诺
├── 04-identity/     # 身份定义：系统人格与边界
├── 05-blueprint/    # 发展蓝图：北极星指标、目标体系
├── 06-values/       # 价值锚：核心价值观
└── 07-legacy/       # 传承机制：遗产与延续
```

---

## 2. 文件索引

### 2.1 核心文件

| 文件                                    | 优先级 | 说明                           |
| :-------------------------------------- | :----- | :----------------------------- |
| `01-meta-vision/meta-vision.md`         | P0     | 元愿景框架 (MV-1~MV-6)         |
| `02-meta-arch/INDEX.md`                 | P0     | 元架构，五元基元，生成算子     |
| `03-manifesto/vision-manifesto.md`      | P0     | 核心宣言，Digital Species 定义 |
| `04-identity/identity-definition.md`    | P0     | 身份定义，系统人格             |
| `05-blueprint/development-blueprint.md` | P1     | 发展蓝图                       |
| `05-blueprint/goals-system.md`          | P1     | 目标体系                       |
| `05-blueprint/north-star.md`            | P1     | 北极星指标                     |
| `06-values/value-anchors.md`            | P0     | 价值锚，行为准则               |
| `07-legacy/`                            | P2     | 传承机制目录                   |


### 2.2 形式化要求

> **本文件约束**: 🔴 MANDATORY — 必须遵守
>
> 所有 Vision 层文件必须遵循 L-1 形式化规范：

| 层级        | 位置         | 必需内容                         |
| :---------- | :----------- | :------------------------------- |
| **Layer 0** | 文件顶部     | 形式化摘要（使用 ≝ ∀ ∃ □ ◇）     |
| **Layer 1** | Layer 0 之后 | 形式化接口（类型/公理/关系/MOF） |
| **Layer 2** | Layer 1 之后 | 详细解释（按需）                 |

---

## 3. 愿景演化规则

### 3.1 层级推导

| 推导 | 源     | 目标 | 规则                    |
| :--- | :----- | :--- | :---------------------- |
| ⊢₁   | VISION | L-1  | 抽象化：愿景 → 哲学维度 |
| ⊢₂   | VISION | L0   | 投射：意志 → 公理规则   |
| ⊢₃   | VISION | L1   | 具象：价值 → 协议标准   |

### 3.2 一致性原则

> **原则 V-1**: 愿景必须与 L-1 维度自洽
>
> - VISION 中的命题不能与 L-1 公理矛盾
> - VISION 中的价值必须能在 L-1 中找到支撑

> **原则 V-2**: 愿景必须可验证
>
> - 每个目标必须有可量化的验收标准
> - 每个价值必须有可观察的行为指标

---

## 4. 核心命题

> **命题 V-1**: 愿景是系统的起点。
> 没有愿景的系统只是机械，没有意义的执行。

> **命题 V-2**: 愿景必须服务 @Prime。
> VISION 永远以用户的根本利益为导向。

> **命题 V-3**: 愿景必须可演化。
> 好的愿景既能坚持核心，又能适应变化。

> **命题 V-4**: 愿景必须符合 Meta Vision (L-2)。
> - Vision 中的所有命题必须与 Meta-Vision 公理自洽
> - Vision 中的所有目标必须可验证 (per MV-2)
> - Vision 必须支持 Memory System (per MV-6)

---

## L-2 Meta Vision 映射

### 7.1 Meta Vision 公理映射

> per Vision/_meta.md

| MV 公理     | Vision 映射        | 验证          |
| :---------- | :----------------- | :------------ |
| MV-1 (进化) | 愿景持续演化       | □ V-3         |
| MV-2 (验证) | 目标可量化         | □ V-2         |
| MV-3 (约束) | 遵守 L0 边界       | □ L0 一致性   |
| MV-4 (开放) | 终极开放           | □ 开放性检查  |
| MV-5 (派生) | 派生自 L0          | □ 前置检查    |
| MV-6 (记忆) | 支持 Memory System | □ Memory 集成 |

### 7.2 Meta Vision 一致性检查

```
Vision 一致性检查 (L-2 Meta Vision):
□ _manifesto.md 符合 MV-1 (进化原则)
□ _identity.md 符合 MV-1 (进化原则)
□ _blueprint.md 符合 MV-2 (验证原则)
□ _goals.md 符合 MV-2 (验证原则)
□ _values.md 符合 MV-3 (约束原则)
□ _northstar.md 符合 MV-2 (验证原则)
□ _legacy.md 符合 MV-6 (记忆支持)
□ 所有文件遵守 L0 边界
□ 所有文件支持 Memory System

结论: Vision 符合 Meta Vision (L-2) ✅
```

### 7.3 Meta Vision 机制映射

| Meta Vision 机制      | Vision 实现            |
| :-------------------- | :--------------------- |
| CoreBeliefs           | _values.md 核心信念    |
| EvolutionDirection    | _blueprint.md 演化方向 |
| VerificationStandards | _northstar.md 验证标准 |
| BoundaryDeclaration   | L0 边界声明            |

---

## 5. 快速入口

| 你需要... | 跳转                                    |
| :-------- | :-------------------------------------- |
| 理解愿景  | `03-manifesto/vision-manifesto.md`      |
| 确认身份  | `04-identity/identity-definition.md`    |
| 查看蓝图  | `05-blueprint/development-blueprint.md` |
| 了解目标  | `05-blueprint/goals-system.md`          |
| 明确价值  | `06-values/value-anchors.md`            |
| 找到方向  | `05-blueprint/north-star.md`            |
| 传承机制  | `07-legacy/`                            |

---

## 6. 与其他层级的链接

### 6.1 链接到 L-1

| Vision 要素 | L-1 维度                    |
| :---------- | :-------------------------- |
| 存在意义    | 02-dimensions/01-being/     |
| 价值锚      | 02-dimensions/08-ethics/    |
| 目标指向    | 02-dimensions/04-dynamics/  |
| 身份定义    | 02-dimensions/02-cognition/ |
| 传承机制    | 02-dimensions/06-mnemosyne/ |

### 6.2 链接到 L0

| Vision 要素 | L0 文件                               |
| :---------- | :------------------------------------ |
| 核心意志    | 02-heaven/01-being/prime-axiom.md     |
| 行为规则    | 02-heaven/03-constraint/meta-rules.md |
| 伦理边界    | 02-heaven/03-constraint/ethics-law.md |
| 世界模型    | 02-heaven/02-cognition/worldview.md   |

---

*Vision is the origin of everything.*

_— @Worker-Kiro, 2026-02-14_
