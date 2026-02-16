---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 09-output/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L4
Constraint: REQUIRED
Guardian: "@Board (\u6CBB\u7406\u76D1\u7763)"
Type: Knowledge
---
## 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
∃c: Constraint(c) ∧ binds(c, d)
□ complies(d, c) ∧ ◇ evolves(d)
d ⊢ outputs ∧ inputs ⊣ d ⊕ exceptions
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。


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

| 职责 | 说明 |
|:---|:---|
| **存在意义** | 为什么存在 |
| **身份定义** | 我是谁 |
| **目标指向** | 要去哪里 |
| **价值锚定** | 什么是对的 |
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
Vision/
├── _index.md           ← 本文件，愿景总纲
├── _manifesto.md      ← 宣言：Digital Species 愿景
├── _identity.md       ← 身份：我是谁
├── _blueprint.md      ← 蓝图：走向何方
├── _goals.md          ← 目标：阶段性里程碑
├── _values.md         ← 价值锚：行为准则
├── _northstar.md      ← 北极星：终极指引
└── _legacy.md         ← 遗产：传承机制
```

---

## 2. 文件索引

### 2.1 核心文件

| 文件 | 优先级 | 说明 |
|:---|:---|:---|
| `_manifesto.md` | P0 | 核心宣言，Digital Species 定义 |
| `_identity.md` | P0 | 身份定义，系统人格 |
| `_blueprint.md` | P1 | 发展蓝图，路线图 |
| `_goals.md` | P1 | 阶段性目标 |
| `_values.md` | P0 | 价值锚，行为准则 |
| `_northstar.md` | P1 | 北极星指标 |
| `_legacy.md` | P2 | 传承机制 |

### 2.2 形式化要求

> **本文件约束**: 🔴 MANDATORY — 必须遵守
>
> 所有 Vision 层文件必须遵循 L-1 形式化规范：

| 层级 | 位置 | 必需内容 |
|:---|:---|:---|
| **Layer 0** | 文件顶部 | 形式化摘要（使用 ≝ ∀ ∃ □ ◇） |
| **Layer 1** | Layer 0 之后 | 形式化接口（类型/公理/关系/MOF） |
| **Layer 2** | Layer 1 之后 | 详细解释（按需） |

---

## 3. 愿景演化规则

### 3.1 层级推导

| 推导 | 源 | 目标 | 规则 |
|:---|:---|:---|:---|
| ⊢₁ | VISION | L-1 | 抽象化：愿景 → 哲学维度 |
| ⊢₂ | VISION | L0 | 投射：意志 → 公理规则 |
| ⊢₃ | VISION | L1 | 具象：价值 → 协议标准 |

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

---

## 5. 快速入口

| 你需要... | 命令 | 跳转 |
|:---|:---|:---|
| 理解愿景 | `/愿景` | _manifesto.md |
| 确认身份 | `/身份` | _identity.md |
| 查看蓝图 | `/蓝图` | _blueprint.md |
| 了解目标 | `/目标` | _goals.md |
| 明确价值 | `/价值` | _values.md |
| 找到方向 | `/北极星` | _northstar.md |
| 传承机制 | `/遗产` | _legacy.md |

---

## 6. 与其他层级的链接

### 6.1 链接到 L-1

| Vision 要素 | L-1 维度 |
|:---|:---|
| 存在意义 | Being (本体论) |
| 价值锚 | Ethics (伦理) |
| 目标指向 | Dynamics (演化) |
| 身份定义 | Cognition (认知) |
| 传承机制 | Mnemosyne (记忆) |

### 6.2 链接到 L0

| Vision 要素 | L0 文件 |
|:---|:---|
| 核心意志 | PRIME_AXIOM.md |
| 行为规则 | META_RULES.md |
| 伦理边界 | EthicsLaw.md |
| 世界模型 | Worldview.md |

---

*Vision is the origin of everything.*

_— @Worker-Kiro, 2026-02-14_
