---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 01-philosophy/INDEX.md
Updated: '2026-02-14'
Derivation: "`verification/_l2-derivation.md` \u2014 L-2 \u4E94\u6B65\u751F\u6210\u6CD5\
  \u63A8\u6F14\u8BC1\u660E"
Structure: "\u4E09\u5143\u76EE\u5F55 = dimensions/ + infrastructure/ + verification/\
  \ (\u6620\u5C04 L-2)"
MANDATORY: "\u5B8C\u5168\u4E0D\u53EF\u8FDD\u53CD"
STRICT: "\u5FC5\u987B\u9075\u5B88\uFF0C\u53EF\u7533\u8BF7\u8C41\u514D"
REQUIRED: "\u6309\u8981\u6C42\u6267\u884C"
FLEXIBLE: "\u53EF\u7075\u6D3B\u9009\u62E9"
OPTIONAL: "\u6309\u9700\u9009\u62E9"
FORBIDDEN: "\u7EDD\u5BF9\u7981\u6B62"
Created: 2026-02-15
Layer: L-1
Constraint: AXIOM-LOCKED
Type: Knowledge
---



---


## 0. 形式化摘要 ≝

```
PhilosophyDoc ≝ {Principles, Dimensions, Relations}
∀x ∈ PhilosophyDoc: consistent(x) ∧ derivable(x)
```

---


# 🌌 L-1 Philosophy — 哲学元元层 (Philosophy Meta-Meta Layer)


---

## 0. 层级定位

本目录是 SharedBrain 的 **L-1 哲学元元层**，位于 L0 天道层之上（天外天）。

```
L+2: 应用层    — 具体业务应用
L+1: 服务层    — 业务逻辑与流程
L0:  天道层    — 公理/元规则/伦理法律 (不可违)
L-1: 天外天    — 哲学元元模型 (理论根基)
```

**与 L-2 的关系**:
- L-1 的 12 个维度**由 L-2 MetaMetaMeta 框架严格推演而来**
- 推演方法: L-2 五步生成法 (详见 `verification/_l2-derivation.md`)
- 5 基元 → 12 维度的涌现映射已通过 8/8 公理验证

**与 L0 的关系**:
- L-1 是 L0 的理论基础
- L0 是 L-1 的实践规则
- L-1 回答"为什么"
- L0 回答"做什么"

---

## 1. 约束层级系统


> 🔴 **MANDATORY**: 完全不可违反
> 🟠 **STRICT**: 必须遵守，可申请豁免
> ⚠️ **REQUIRED**: 按要求执行
> 🟢 **FLEXIBLE**: 可灵活选择
> 🔵 **OPTIONAL**: 按需选择
> ⚫ **FORBIDDEN**: 绝对禁止

详见: `01-constitution/philosophy-constitution.md`

---

## 2. 目录结构

```
01-philosophy/
├── INDEX.md               # 🔴 总索引 (本文件)
├── AGENTS.md              # AI 协作指南
│
├── 01-constitution/       # 根本 · 哲学总纲与标准
│   ├── philosophy-constitution.md # 🔴 哲学总纲
│   ├── philosophy-charter.md      # 🟠 法理总纲
│   ├── naming-convention.md       # 🔴 命名规范
│   └── format-standard.md         # 🔴 格式标准
│
├── 02-dimensions/         # 核心 · 12维度
│   ├── primitives.md      # 🔴 核心原语符号系统
│   ├── hierarchy.md       # 🔴 MOF四层架构映射
│   ├── 01-being/          # 存在支柱
│   │   ├── _index.md
│   │   ├── ontology.md    # 🔴 本体论
│   │   └── dynamics.md    # 🔴 演化论
│   ├── 02-cognition/      # 认知支柱
│   │   ├── _index.md
│   │   ├── perception.md  # 🔴 认知论
│   │   ├── mnemosyne.md   # ⚠️ 记忆论
│   │   ├── semiosis.md    # ⚠️ 语言论
│   │   └── chronotope.md  # ⚠️ 时空论 (v3.0 迁移至 Cognition)
│   ├── 03-constraint/     # 约束支柱
│   │   ├── _index.md
│   │   ├── boundary.md    # 🔴 约束论
│   │   ├── ethics.md      # 🟠 伦理论
│   │   ├── will.md        # 🟠 意志论
│   │   ├── fabrication.md # 🟠 构建论
│   │   └── extensions.md  # 🟠 约束扩展
│   └── 04-dynamics/       # 演化维度
│       ├── _index.md
│       ├── genesis.md     # 🔴 生成论
│       └── samsara.md     # 🟠 轮回论
│
└── 03-theory/             # 应用 · 理论与验证
    ├── memory-system.md   # ⚠️ 记忆系统理论
    ├── obr-modeling.md    # 🟠 OBR 建模方法
    ├── agent-patterns.md  # 🟠 Agent 设计模式
    ├── relation-network.md # 🟠 维度关系网络
    └── derivation-logic.md # 🟠 L-2 推演逻辑
```

---

## 3. 12 原子维度一览

### 3.1 三大支柱维度 🔴 (元初始 — 由 L-2 独立基元涌现)

| 维度   | 约束 | L-2 涌现源 | 核心概念           | 文件路径                                   |
| :----- | :--- | :--------- | :----------------- | :----------------------------------------- |
| 本体论 | 🔴    | EXISTENCE  | 实体、关系、属性   | `02-dimensions/01-being/ontology.md`       |
| 认知论 | 🔴    | COGNITION  | 已知、未知、不可知 | `02-dimensions/02-cognition/perception.md` |
| 约束论 | 🔴    | CONSTRAINT | 边界、规则、惩罚   | `02-dimensions/03-constraint/boundary.md`  |

### 3.2 衍生维度

| 维度   | 约束 | L-2 涌现源           | 核心概念           | 文件路径                                     |
| :----- | :--- | :------------------- | :----------------- | :------------------------------------------- |
| 演化论 | 🔴    | EXISTENCE×EVOLUTION  | 生成、变异、熵增   | `02-dimensions/01-being/dynamics.md`         |
| 生成论 | 🔴    | EXISTENCE            | 能量聚合、形态显现 | `02-dimensions/04-dynamics/genesis.md`       |
| 记忆论 | ⚠️    | COGNITION            | M0-M3 层级         | `02-dimensions/02-cognition/mnemosyne.md`    |
| 语言论 | ⚠️    | COGNITION            | 术语、语义、语法   | `02-dimensions/02-cognition/semiosis.md`     |
| 时空论 | ⚠️    | COGNITION            | 双时钟模型         | `02-dimensions/02-cognition/chronotope.md`   |
| 轮回论 | 🟠    | CYCLE                | 孵化、成长、退役   | `02-dimensions/04-dynamics/samsara.md`       |
| 伦理论 | 🟠    | CONSTRAINT           | 价值、原则、责任   | `02-dimensions/03-constraint/ethics.md`      |
| 意志论 | 🟠    | CONSTRAINT×COGNITION | 意图、决策、坚持   | `02-dimensions/03-constraint/will.md`        |
| 构建论 | 🟠    | CONSTRAINT+Will      | 设计、执行、验证   | `02-dimensions/03-constraint/fabrication.md` |

---

## 4. 核心架构文件

| 文件                                         | 约束 | 描述                |
| :------------------------------------------- | :--- | :------------------ |
| `01-constitution/philosophy-constitution.md` | 🔴    | 哲学总纲 — 根本大法 |
| `02-dimensions/primitives.md`                | 🔴    | 核心原语符号系统    |
| `02-dimensions/hierarchy.md`                 | 🔴    | MOF 四层架构映射    |
| `03-theory/relation-network.md`              | 🟠    | 维度关系网络        |
| `03-theory/relation-mechanism.md`            | 🟠    | 关系扩散机制        |
| `03-theory/relation-analysis.md`             | 🟠    | 关系机制分析        |
| `03-theory/uml-relation-mapping.md`          | 🟠    | UML关系映射         |
| `01-constitution/philosophy-charter.md`      | 🟠    | 法理总纲            |
| `03-theory/derivation-logic.md`              | 🟠    | L-2 推演逻辑        |
| `03-theory/verification-suite.md`            | 🟠    | 验证套件            |

---

## 5. AI 阅读指南

### 5.1 必读文件 (所有 AI 必须阅读)

| 优先级 | 文件                                         | 约束 | 原因           |
| :----- | :------------------------------------------- | :--- | :------------- |
| P0     | `01-constitution/philosophy-constitution.md` | 🔴    | 理解总纲和约束 |
| P0     | `02-dimensions/hierarchy.md`                 | 🔴    | 理解层级架构   |
| P1     | `02-dimensions/primitives.md`                | 🔴    | 理解形式化工具 |
| P1     | `03-theory/relation-network.md`              | 🟠    | 理解维度关系   |
| P1     | `01-constitution/philosophy-charter.md`      | 🟠    | 理解法理约束   |

### 5.2 按需阅读

| 场景         | 推荐文件                                     |
| :----------- | :------------------------------------------- |
| 定义新概念   | `02-dimensions/primitives.md` + 相关维度文件 |
| 检查一致性   | `03-theory/relation-network.md`              |
| 扩展维度     | `01-constitution/philosophy-charter.md`      |
| 理解关系扩散 | `03-theory/relation-network.md`              |
| 理解某个维度 | `02-dimensions/{pillar}/{dimension}.md`      |

### 5.3 约束遵循检查

AI 在执行任务时应：

1. **识别约束标签**: 识别所引用文件的约束层级
2. **分层执行**: 优先遵守 MANDATORY/STRICT
3. **记录偏离**: 如需偏离 STRICT，记录理由
4. **报告禁止**: 发现 FORBIDDEN 立即报告

---

## 6. 维度关系图

```
                    ┌─────────────────────────────────────┐
                    │         本体论 (Being)              │  🔴
                    └──────────────┬──────────────────────┘
                                   │
           ┌───────────────────────┼───────────────────────┐
           │                       │                       │
           ▼                       ▼                       ▼
   ┌───────────────┐      ┌───────────────┐      ┌───────────────┐
   │   演化论      │      │   认知论      │      │   时空论      │
   │  (Dynamics)  │      │ (Cognition)   │      │(Chronotope)   │
   │      🔴       │      │      🔴       │      │      ⚠️       │
   └───────┬───────┘      └───────┬───────┘      └───────┬───────┘
           │                       │                       │
           └───────────────────────┼───────────────────────┘
                                   │
                                   ▼
                    ┌─────────────────────────────────────┐
                    │         意志论 (Will)               │  🟠
                    └──────────────┬──────────────────────┘
                                   │
           ┌───────────────────────┼───────────────────────┐
           │                       │                       │
           ▼                       ▼                       ▼
   ┌───────────────┐      ┌───────────────┐      ┌───────────────┐
   │   构建论      │      │   约束论      │      │   伦理论      │
   │(Fabrication) │      │ (Constraint)  │      │  (Ethics)    │
   │      🟠       │      │      🔴       │      │      🟠       │
   └───────┬───────┘      └───────┬───────┘      └───────┬───────┘
           │                       │                       │
           └───────────────────────┼───────────────────────┘
                                   │
                                   ▼
                    ┌─────────────────────────────────────┐
                    │    记忆论 (Mnemosyne) + 语言论      │  ⚠️
                    │         (Semiosis)                 │
                    └─────────────────────────────────────┘
                                   │
                                   ▼
                    ┌─────────────────────────────────────┐
                    │   生成论 (Genesis) + 轮回论         │ 🔴🟠
                    │         (Samsara)                  │
                    └─────────────────────────────────────┘
```

---

## 7. 与现有 L0 文件的映射

| L0 文件 (新架构路径)                            | 对应 L-1 维度                               |
| :---------------------------------------------- | :------------------------------------------ |
| `02-heaven/04-dynamics/cosmology.md`            | `02-dimensions/01-being/ontology.md`        |
| `02-heaven/02-cognition/terminology.md`         | `02-dimensions/02-cognition/semiosis.md`    |
| `02-heaven/03-constraint/meta-rules.md`         | `02-dimensions/03-constraint/boundary.md`   |
| `02-heaven/03-constraint/ethics-law.md`         | `02-dimensions/03-constraint/ethics.md`     |
| `02-heaven/03-constraint/coverage-law.md`       | `02-dimensions/03-constraint/extensions.md` |
| `02-heaven/01-being/prime-axiom.md`             | `02-dimensions/03-constraint/will.md`       |
| `02-heaven/05-fabrication/architecture-rule.md` | `02-dimensions/03-constraint/extensions.md` |
| `02-heaven/05-fabrication/file-rule.md`         | `01-constitution/naming-convention.md`      |
| `02-heaven/04-dynamics/gene-pool.md`            | `02-dimensions/04-dynamics/genesis.md`      |
| `02-heaven/04-dynamics/incubator.md`            | `02-dimensions/04-dynamics/genesis.md`      |
| `02-heaven/04-dynamics/samsara-pool.md`         | `02-dimensions/04-dynamics/samsara.md`      |

---

## 8. 约束层级速查

```
🔴 MANDATORY (强制 - 必须遵守):
   01-constitution/philosophy-constitution.md
   02-dimensions/primitives.md, 02-dimensions/hierarchy.md
   02-dimensions/01-being/ontology.md, 02-dimensions/01-being/dynamics.md
   02-dimensions/02-cognition/perception.md
   02-dimensions/03-constraint/boundary.md
   02-dimensions/04-dynamics/genesis.md

🟠 STRICT (严格 - 必须遵守，可申请豁免):
   01-constitution/philosophy-charter.md
   03-theory/relation-network.md
   02-dimensions/04-dynamics/samsara.md
   02-dimensions/03-constraint/ethics.md, will.md, fabrication.md

⚠️ REQUIRED (必须 - 按要求执行):
   02-dimensions/02-cognition/mnemosyne.md, semiosis.md, chronotope.md

⚫ FORBIDDEN (禁止 - 绝对禁止):
   自我消解维度、声称终极真理
```

---

## 9. 元数据

| 字段              | 值                                                  |
| :---------------- | :-------------------------------------------------- |
| Status            | ACTIVE                                              |
| Version           | 4.0                                                 |
| Created           | 2026-02-14                                          |
| Updated           | 2026-02-14                                          |
| Layer             | L-1 天外天                                          |
| Structure         | 三元: dimensions/ + infrastructure/ + verification/ |
| Root Files        | 3 (index + constitution + readme)                   |
| Total Files       | 31                                                  |
| Dimensions        | 12                                                  |
| Pillar Dimensions | 3 (Being, Cognition, Constraint)                    |
| L-2 Compliance    | 8/8 公理 ✅ (含目录结构)                             |
| Constraint Levels | 6                                                   |

---

*本目录是 SharedBrain 的哲学元元层，为 L0 提供理论基础。*

_— @Worker-Kiro, 2026-02-14_
