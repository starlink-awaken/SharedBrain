---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 09-output/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L4
Constraint: REQUIRED
FLEXIBLE: "\u53EF\u7075\u6D3B\u9009\u62E9"
FORBIDDEN: "\u7EDD\u5BF9\u7981\u6B62"
MANDATORY: "\u5B8C\u5168\u4E0D\u53EF\u8FDD\u53CD"
OPTIONAL: "\u6309\u9700\u9009\u62E9"
REQUIRED: "\u6309\u8981\u6C42\u6267\u884C"
STRICT: "\u5FC5\u987B\u9075\u5B88\uFF0C\u53EF\u7533\u8BF7\u8C41\u514D"
Type: Knowledge
---
## 0. 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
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

## 2. 目录结构

```
L-1_Philosophy/
├── _CONSTITUTION.md     # 🔴 总纲 (根本大法)
├── README.md            # 本索引
├── _primitives.md       # 🔴 核心原语符号系统 (v2.2 新增UML映射)
├── _hierarchy.md       # 🔴 MOF四层架构映射
├── _relations.md       # 🟠 维度关系网络 (v2.1 新增UML映射)
├── _relation_mechanism.md # 🟠 关系扩散机制 (v1.0 新增)
├── _relation_analysis.md # 🟠 关系机制深度分析 (v0.2 新增)
├── _uml_relation_mapping.md # 🟠 UML关系模式映射 (v0.2 新增)
├── _charter.md         # 🟠 元元模型法理总纲
│
├── Being/               # 本体论 + 演化论
│   ├── ontology.md     # 🔴 本体论
│   ├── dynamics.md     # 🔴 演化论
│   └── _index.md
│
├── Cognition/           # 认知论 + 记忆论 + 语言论 + 时空论
│   ├── cognition.md    # 🔴 认知论
│   ├── mnemosyne.md   # ⚠️ 记忆论
│   ├── semiosis.md     # ⚠️ 语言论
│   ├── chronotope.md   # ⚠️ 时空论
│   └── _index.md
│
├── Evolution/           # 生成论 + 轮回论
│   ├── genesis.md      # 🔴 生成论
│   ├── samsara.md      # 🟠 轮回论
│   └── _index.md
│
└── Constraint/         # 约束论 + 伦理论 + 意志论 + 构建论
    ├── constraint.md    # 🔴 约束论
    ├── ethics.md        # 🟠 伦理论
    ├── will.md          # 🟠 意志论
    ├── fabrication.md   # 🟠 构建论
    └── _index.md
```

---

## 3. 12 原子维度一览

### 3.1 基础维度 🔴 (不可撤销)

| 维度 | 约束 | 核心概念 | 目录 |
|:---|:---|:---|:---|
| 本体论 | 🔴 | 实体、关系、属性 | Being/ |
| 认知论 | 🔴 | 已知、未知、不可知 | Cognition/ |

### 3.2 衍生维度

| 维度 | 约束 | 核心概念 | 目录 |
|:---|:---|:---|:---|
| 演化论 | 🔴 | 生成、变异、熵增 | Being/ |
| 生成论 | 🔴 | 能量聚合、形态显现 | Evolution/ |
| 约束论 | 🔴 | 边界、规则、惩罚 | Constraint/ |
| 记忆论 | ⚠️ | M0-M3 层级 | Cognition/ |
| 语言论 | ⚠️ | 术语、语义、语法 | Cognition/ |
| 时空论 | ⚠️ | 双时钟模型 | Cognition/ |
| 轮回论 | 🟠 | 孵化、成长、退役 | Evolution/ |
| 伦理论 | 🟠 | 价值、原则，责任 | Constraint/ |
| 意志论 | 🟠 | 意图、决策、坚持 | Constraint/ |
| 构建论 | 🟠 | 设计，执行、验证 | Constraint/ |

---

## 4. 核心架构文件

| 文件 | 约束 | 描述 |
|:---|:---|:---|
| `_CONSTITUTION.md` | 🔴 | 总纲 — 根本大法 |
| `_primitives.md` | 🔴 | 核心原语符号系统 (v2.2 新增UML映射) |
| `_hierarchy.md` | 🔴 | MOF 四层架构映射 |
| `_relations.md` | 🟠 | 维度关系网络 (v2.1 UML扩展) |
| `_relation_mechanism.md` | 🟠 | 关系扩散机制 (v1.0 新增) |
| `_relation_analysis.md` | 🟠 | 关系机制深度分析 (v0.2 新增) |
| `_uml_relation_mapping.md` | 🟠 | UML关系模式映射 (v0.2 新增) |
| `_charter.md` | 🟠 | 元元模型法理总纲 |

---

## 5. AI 阅读指南

### 5.1 必读文件 (所有 AI 必须阅读)

| 优先级 | 文件 | 约束 | 原因 |
|:---|:---|:---|:---|
| P0 | `_CONSTITUTION.md` | 🔴 | 理解总纲和约束 |
| P0 | `_hierarchy.md` | 🔴 | 理解层级架构 |
| P1 | `_primitives.md` | 🔴 | 理解形式化工具 |
| P1 | `_relations.md` | 🟠 | 理解维度关系 |
| P1 | `_relation_mechanism.md` | 🟠 | 理解关系扩散机制 |
| P1 | `_charter.md` | 🟠 | 理解法理约束 |

### 5.2 按需阅读

| 场景 | 推荐文件 |
|:---|:---|
| 定义新概念 | `_primitives.md` + 相关维度文件 |
| 检查一致性 | `_relations.md` + `_relation_mechanism.md` |
| 扩展维度 | `_charter.md` |
| 理解关系扩散 | `_relation_mechanism.md` |
| 理解关系机制 | `_relation_analysis.md` |
| UML关系建模 | `_uml_relation_mapping.md` |
| 理解某个维度 | 对应维度文件 |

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
| L0/Cosmology.md | Being/ontology.md |
| L0/Terminology.md | Cognition/semiosis.md |
| L0/META_RULES.md | Constraint/constraint.md |
| L0/EthicsLaw.md | Constraint/ethics.md |
| L0/PRIME_AXIOM.md | Constraint/will.md |
| L0/GenePool.md | Evolution/genesis.md |
| L0/Incubator.md | Evolution/genesis.md |
| L0/SamsaraPool.md | Evolution/samsara.md |

---

## 8. 约束层级速查

```
🔴 MANDATORY (强制 - 必须遵守):
   _CONSTITUTION.md, _primitives.md, _hierarchy.md
   ontology.md, dynamics.md, cognition.md
   genesis.md, constraint.md

🟠 STRICT (严格 - 必须遵守，可申请豁免):
   _relations.md, _relation_mechanism.md, _charter.md
   _relation_analysis.md, _uml_relation_mapping.md
   samsara.md, ethics.md, will.md, fabrication.md

⚠️ REQUIRED (必须 - 按要求执行):
   mnemosyne.md, semiosis.md, chronotope.md

🟢 FLEXIBLE (灵活 - 可选择):
   (各文件中的推荐性内容)

🔵 OPTIONAL (可选 - 按需执行):
   (各文件中的可选扩展)

⚫ FORBIDDEN (禁止 - 绝对禁止):
   自我消解维度、声称终极真理
```

---

## 9. 元数据

| 字段 | 值 |
|:---|:---|
| Status | ACTIVE |
| Version | 2.2 |
| Created | 2026-02-14 |
| Layer | L-1 天外天 |
| Files | 20+ |
| Dimensions | 12 |
| Constraint Levels | 6 |

---

*本目录是 SharedBrain 的哲学元元层，为 L0 提供理论基础。*

_— @Worker-Kiro, 2026-02-14_
