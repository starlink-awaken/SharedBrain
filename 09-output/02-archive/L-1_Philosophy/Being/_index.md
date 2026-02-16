---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 09-output/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L4
Constraint: REQUIRED
Type: Knowledge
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



# L0/Philosophy/Being 目录索引

**Maintained by**: @Keeper

---

## 0. 目录定位

本目录是 SharedBrain 哲学维度中**本体论与演化论**的扎根之处。

**目录职责**：
- 定义"什么是存在"（本体论）
- 定义"如何变化"（演化论）
- 为其他 L0 文件提供哲学基础

---

## 1. 文件清单

### 1.1 核心文件

| 文件 | 描述 | 状态 |
|:---|:---|:---|
| `ontology.md` | 本体论框架 — 实体、关系、属性 | ACTIVE |
| `dynamics.md` | 演化论框架 — 生成、变异、熵增 | ACTIVE |
| `_index.md` | 本目录索引 | ACTIVE |

### 1.2 文件关系图

```
L0/Philosophy/Being/
│
├── ontology.md (本体论)
│   │
│   ├── 定义: 实体、关系、属性
│   ├── 回答: "什么是存在？"
│   └── 关联: Cosmology.md (三界映射)
│
├── dynamics.md (演化论)
│   │
│   ├── 定义: 生成律、变异律、熵增律
│   ├── 回答: "如何变化？"
│   └── 关联: Incubator.md, SamsaraPool.md
│
└── _index.md (本索引)
    │
    ├── 列出所有文件
    └── 描述相互关系
```

---

## 2. 哲学框架概览

### 2.1 存在的两层维度

| 维度 | 问题 | 回答 | 核心文件 |
|:---|:---|:---|:---|
| **本体论** | 什么是？ | 实体 + 属性 + 关系 | `ontology.md` |
| **演化论** | 如何变？ | 生成 + 变异 + 熵增 | `dynamics.md` |

### 2.2 与其他 L0 文件的关系

```
L0/Philosophy/Being
        │
        ├──→ L0/Cosmology.md (三界是本体的空间化)
        │
        ├──→ L0/Terminology.md (术语是本体的描述工具)
        │
        ├──→ L0/GenePool.md (基因是本体的原型定义)
        │
        ├──→ L0/Incubator.md (孵化器是生成律的实现)
        │
        ├──→ L0/SamsaraPool.md (轮回池是演化论的终点)
        │
        └──→ L0/META_RULES.md (元规则是熵减机制)
```

---

## 3. 核心概念映射

### 3.1 本体论 → 现有文件

| 本体论概念 | 在现有文件中的体现 |
|:---|:---|
| 实体 | 角色、文档、任务 |
| 关系 | 引用、父子、交互 |
| 属性 | role_id、status、trust_score |
| 三界映射 | Cosmology.md |

### 3.2 演化论 → 现有文件

| 演化论概念 | 在现有文件中的体现 |
|:---|:---|
| 生成律 | Incubator.md (孵化流程) |
| 变异律 | Incubator.md (熵种子) |
| 熵增律 | 一致性维护需求 |
| 熵减机制 | META_RULES.md (元规则) |

---

## 4. 扩展规划

### 4.1 待扩展的哲学维度

| 维度 | 问题 | 状态 |
|:---|:---|:---|
| **认识论** | 如何认知？ | 待创建 (Cognition) |
| **价值论** | 什么是好？ | 待创建 (Ethics) |
| **目的论** | 为何存在？ | 待创建 (Purpose) |

### 4.2 目录扩展结构

```
L0/Philosophy/
│
├── Being/           (本体论与演化论 — 已完成)
│   ├── ontology.md
│   ├── dynamics.md
│   └── _index.md
│
├── Cognition/       (认识论 — 待规划)
│
├── Ethics/          (价值论 — 待规划)
│
└── Purpose/         (目的论 — 待规划)
```

---

## 5. 治理规则

### 5.1 文件修改规则

| 修改类型 | 权限要求 |
|:---|:---|
| 核心概念增删 | RFC + @Prime 批准 |
| 概念细化 | RFC 流程 |
| 格式调整 | @Keeper 权限 |

### 5.2 一致性要求

- 所有 L0 文件必须与本文档定义的概念保持一致
- 引用本文档概念时，使用精确术语
- 新增哲学概念需要通过 RFC 流程

---

_"Philosophy is the foundation of all knowledge."_

_— Maintained by @Keeper — L0 天道层_
