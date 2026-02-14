---
title: L-1 Philosophy 总索引
status: ACTIVE
version: 4.0
created: 2026-02-14
modified: 2026-02-14
layer: L-1 Philosophy
authority: L-2 Framework Standards
constraint: 🔴 MANDATORY
---

# 🌌 L-1 Philosophy — 哲学元元层 (Philosophy Meta-Meta Layer)

**Status**: ACTIVE
**Version**: 4.0
**Created**: 2026-02-14
**Updated**: 2026-02-14
**Layer**: L-1 天外天 — 哲学根基
**Authority**: L-2 MetaMetaMeta Framework → 形式化推演
**Derivation**: `verification/_l2-derivation.md` — L-2 五步生成法推演证明
**Structure**: 三元目录 = dimensions/ + infrastructure/ + verification/ (映射 L-2)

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

详见: `_CONSTITUTION.md`

---

## 2. 目录结构 (L-2 三元映射)

```
01-philosophy/
├── INDEX.md               # 🔴 总索引 (本文件)
├── README.md              # 入口说明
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
│   ├── 02-cognition/      # 认知支柱
│   ├── 03-constraint/     # 约束支柱
│   └── 04-dynamics/       # 演化支柱
│
└── 03-theory/             # 应用 · 理论与验证
    ├── memory-system.md   # ⚠️ 记忆系统理论
    ├── obr-modeling.md    # 🟠 OBR 建模方法
    ├── agent-patterns.md  # 🟠 Agent 设计模式
    ├── relation-network.md # 🟠 维度关系网络
    └── derivation-logic.md # 🟠 L-2 推演逻辑
```

L-1_Philosophy/
├── _index.md              # 🔴 总索引 (本文件)
├── _CONSTITUTION.md       # 🔴 总纲 (根本大法)
├── README.md              # 入口说明
│
├── dimensions/             # 核心 · 12维度 (← L-2.core/)
│   ├── _primitives.md     # 🔴 核心原语符号系统
│   ├── _hierarchy.md      # 🔴 MOF四层架构映射
│   ├── being/              # 存在支柱 (← L-2.EXISTENCE)
│   │   ├── ontology.md    # 🔴 本体论
│   │   ├── dynamics.md    # 🔴 演化论
│   │   └── _index.md
│   ├── cognition/          # 认知支柱 (← L-2.COGNITION)
│   │   ├── perception.md  # 🔴 认知论 (原 cognition.md)
│   │   ├── mnemosyne.md   # ⚠️ 记忆论
│   │   ├── semiosis.md    # ⚠️ 语言论
│   │   ├── chronotope.md  # ⚠️ 时空论
│   │   └── _index.md
│   ├── constraint/         # 约束支柱 (← L-2.CONSTRAINT)
│   │   ├── boundary.md    # 🔴 约束论 (原 constraint.md)
│   │   ├── ethics.md      # 🟠 伦理论
│   │   ├── will.md        # 🟠 意志论
│   │   ├── fabrication.md # 🟠 构建论
│   │   ├── extensions.md  # 🟠 约束扩展
│   │   └── _index.md
│   └── evolution/          # 演化维度 (← L-2.EXISTENCE + CYCLE)
│       ├── genesis.md     # 🔴 生成论
│       ├── samsara.md     # 🟠 轮回论
│       └── _index.md
│
├── infrastructure/         # 工具 · 关系+格式+命名 (← L-2.generation/)
│   ├── _relations.md      # 🟠 维度关系网络
│   ├── _relation-mechanism.md  # 🟠 关系扩散机制
│   ├── _relation-analysis.md   # 🟠 关系机制分析
│   ├── _uml-relation-mapping.md # 🟠 UML关系映射
│   ├── _naming-convention.md    # 🔴 命名规范
│   ├── _format-standard.md      # 🔴 格式标准
│   ├── _catalog.md              # 🟠 文件清单
│   └── _charter.md              # 🟠 法理总纲
│
└── verification/           # 验证 · 推演+测试+局限 (← L-2.verification/)
    ├── _l2-derivation.md  # 🟠 L-2 推演记录
    ├── _self-derivation.md # 🟠 自我推演
    ├── _test-suite.md     # 🟠 测试套件
    └── _limitations.md    # ⚠️ 基本局限
```

---

## 3. 12 原子维度一览

### 3.1 三大支柱维度 🔴 (元初始 — 由 L-2 独立基元涌现)

| 维度 | 约束 | L-2 涌现源 | 核心概念 | 文件路径 |
|:---|:---|:---|:---|:---|
| 本体论 | 🔴 | EXISTENCE | 实体、关系、属性 | `02-dimensions/01-being/ontology.md` |
| 认知论 | 🔴 | COGNITION | 已知、未知、不可知 | `02-dimensions/02-cognition/perception.md` |
| 约束论 | 🔴 | CONSTRAINT | 边界、规则、惩罚 | `02-dimensions/03-constraint/boundary.md` |

### 3.2 衍生维度

| 维度 | 约束 | L-2 涌现源 | 核心概念 | 文件路径 |
|:---|:---|:---|:---|:---|
| 演化论 | 🔴 | EXISTENCE×EVOLUTION | 生成、变异、熵增 | `02-dimensions/01-being/dynamics.md` |
| 生成论 | 🔴 | EXISTENCE | 能量聚合、形态显现 | `02-dimensions/04-dynamics/genesis.md` |
| 记忆论 | ⚠️ | COGNITION | M0-M3 层级 | `02-dimensions/02-cognition/mnemosyne.md` |
| 语言论 | ⚠️ | COGNITION | 术语、语义、语法 | `02-dimensions/02-cognition/semiosis.md` |
| 时空论 | ⚠️ | COGNITION | 双时钟模型 | `02-dimensions/02-cognition/chronotope.md` |
| 轮回论 | 🟠 | CYCLE | 孵化、成长、退役 | `02-dimensions/04-dynamics/samsara.md` |
| 伦理论 | 🟠 | CONSTRAINT | 价值、原则、责任 | `02-dimensions/03-constraint/ethics.md` |
| 意志论 | 🟠 | CONSTRAINT×COGNITION | 意图、决策、坚持 | `02-dimensions/03-constraint/will.md` |
| 构建论 | 🟠 | CONSTRAINT+Will | 设计、执行、验证 | `02-dimensions/03-constraint/fabrication.md` |

---

## 4. 核心架构文件

| 文件 | 约束 | 描述 |
|:---|:---|:---|
| `01-constitution/philosophy-constitution.md` | 🔴 | 哲学总纲 — 根本大法 |
| `02-dimensions/primitives.md` | 🔴 | 核心原语符号系统 |
| `02-dimensions/hierarchy.md` | 🔴 | MOF 四层架构映射 |
| `03-theory/relation-network.md` | 🟠 | 维度关系网络 |
| `03-theory/relation-mechanism.md` | 🟠 | 关系扩散机制 |
| `03-theory/relation-analysis.md` | 🟠 | 关系机制分析 |
| `03-theory/uml-relation-mapping.md` | 🟠 | UML关系映射 |
| `01-constitution/philosophy-charter.md` | 🟠 | 法理总纲 |
| `03-theory/derivation-logic.md` | 🟠 | L-2 推演逻辑 |
| `03-theory/verification-suite.md` | 🟠 | 验证套件 |

---

## 5. AI 阅读指南

### 5.1 必读文件 (所有 AI 必须阅读)

| 优先级 | 文件 | 约束 | 原因 |
|:---|:---|:---|:---|
| P0 | `01-constitution/philosophy-constitution.md` | 🔴 | 理解总纲和约束 |
| P0 | `02-dimensions/hierarchy.md` | 🔴 | 理解层级架构 |
| P1 | `02-dimensions/primitives.md` | 🔴 | 理解形式化工具 |
| P1 | `03-theory/relation-network.md` | 🟠 | 理解维度关系 |
| P1 | `01-constitution/philosophy-charter.md` | 🟠 | 理解法理约束 |

### 5.2 按需阅读

| 场景 | 推荐文件 |
|:---|:---|
| 定义新概念 | `dimensions/_primitives.md` + 相关维度文件 |
| 检查一致性 | `infrastructure/_relations.md` |
| 扩展维度 | `infrastructure/_charter.md` |
| 理解关系扩散 | `infrastructure/_relation-mechanism.md` |
| UML关系建模 | `infrastructure/_uml-relation-mapping.md` |
| 理解L-2推演 | `verification/_l2-derivation.md` |
| 理解某个维度 | `dimensions/{pillar}/{dimension}.md` |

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

| L0 文件 | 对应 L-1 维度 |
|:---|:---|
| L0/Cosmology.md | `dimensions/being/ontology.md` |
| L0/Terminology.md | `dimensions/cognition/semiosis.md` |
| L0/META_RULES.md | `dimensions/constraint/boundary.md` |
| L0/EthicsLaw.md | `dimensions/constraint/ethics.md` |
| L0/PRIME_AXIOM.md | `dimensions/constraint/will.md` |
| L0/GenePool.md | `dimensions/evolution/genesis.md` |
| L0/Incubator.md | `dimensions/evolution/genesis.md` |
| L0/SamsaraPool.md | `dimensions/evolution/samsara.md` |

---

## 8. 约束层级速查

```
🔴 MANDATORY (强制 - 必须遵守):
   _CONSTITUTION.md
   dimensions/_primitives.md, dimensions/_hierarchy.md
   dimensions/being/ontology.md, dimensions/being/dynamics.md
   dimensions/cognition/perception.md
   dimensions/constraint/boundary.md
   dimensions/evolution/genesis.md

🟠 STRICT (严格 - 必须遵守，可申请豁免):
   infrastructure/_relations.md, infrastructure/_charter.md
   infrastructure/_relation-mechanism.md
   dimensions/evolution/samsara.md
   dimensions/constraint/ethics.md, will.md, fabrication.md
   verification/_l2-derivation.md, _self-derivation.md

⚠️ REQUIRED (必须 - 按要求执行):
   dimensions/cognition/mnemosyne.md, semiosis.md, chronotope.md
   verification/_limitations.md

⚫ FORBIDDEN (禁止 - 绝对禁止):
   自我消解维度、声称终极真理
```

---

## 9. 元数据

| 字段 | 值 |
|:---|:---|
| Status | ACTIVE |
| Version | 4.0 |
| Created | 2026-02-14 |
| Updated | 2026-02-14 |
| Layer | L-1 天外天 |
| Structure | 三元: dimensions/ + infrastructure/ + verification/ |
| Root Files | 3 (index + constitution + readme) |
| Total Files | 31 |
| Dimensions | 12 |
| Pillar Dimensions | 3 (Being, Cognition, Constraint) |
| L-2 Compliance | 8/8 公理 ✅ (含目录结构) |
| Constraint Levels | 6 |

---

*本目录是 SharedBrain 的哲学元元层，为 L0 提供理论基础。*

_— @Worker-Kiro, 2026-02-14_
