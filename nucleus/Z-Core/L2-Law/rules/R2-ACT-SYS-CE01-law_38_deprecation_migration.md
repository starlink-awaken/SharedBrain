---
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Archetype_Source: Z-Spore/archetypes/cells/law_38_deprecation_migration.md
Class: Cell
Created: '2026-03-01'
Updated: '2026-03-01'
Version: 1.0.0
Summary: 'Auto-distilled logic for R2-ACT-SYS-CE01-law_38_deprecation_migration.md via Shadow Reasoning.'
Tags:
- cell
- differentiated
---

## 0. 形式化摘要 ≝



## 🤖 AI Semantic Context
> **AI 指引**: 这是系统的宪法。它规定了 Agent 的权限边界和核心禁令。你在执行敏感操作（如删除资产、跨域访问）前，必须检索此文件。

```
Rfcdeprecationmigration20260216 ≝ { ... }
```



## 形式化摘要 ≝

```
DMP ≝ {Deprecate, Migrate, Compat, Sunset}
∀s ∈ Standard: deprecated(s) ⇒ migrated(s)
□ plan(Migration) ∧ ◇ preserve(Compat)
DMP ⊣ EGMP
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。

# RFC — Deprecation & Migration Protocol

## 1. 目的
定义标准/协议弃用与迁移路径，避免断裂与重复治理。

## 2. 流程
1. Deprecate 宣告
2. 迁移计划
3. 兼容期
4. Sunset 关闭

## 2.1 触发条件
- 标准/协议被新版本替换
- 兼容性成本过高

## 2.2 产出物 (最小清单)
- 弃用声明与时间表
- 迁移计划
- EvidenceChain

## 3. 与 EGMP 关系
DMP 属于 Evidence + Change 轴。
## 元机制族引用

- 元机制族引用：`05-Memory/05-knowledge/distilled/active/pack--egmp-meta-mechanisms--20260216/README.md`