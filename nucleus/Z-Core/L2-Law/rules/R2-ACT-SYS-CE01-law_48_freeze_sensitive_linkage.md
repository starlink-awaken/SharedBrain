---
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Archetype_Source: Z-Spore/archetypes/cells/law_48_freeze_sensitive_linkage.md
Class: Cell
Created: '2026-03-01'
Updated: '2026-03-01'
Version: 1.0.0
Summary: 'Auto-distilled logic for R2-ACT-SYS-CE01-law_48_freeze_sensitive_linkage.md via Shadow Reasoning.'
Tags:
- cell
- differentiated
---

## 0. 形式化摘要 ≝



## 🤖 AI Semantic Context
> **AI 指引**: 这是系统的宪法。它规定了 Agent 的权限边界和核心禁令。你在执行敏感操作（如删除资产、跨域访问）前，必须检索此文件。

```
Rfcfreezesensitivelinkage20260216 ≝ { ... }
```



## 形式化摘要 ≝

```
FSL ≝ {Freeze, SensitiveWindow, Linkage}
∀c ∈ Change: in_window(c) ⇒ gated(c)
□ enforce(Linkage) ∧ ◇ release(c)
FSL ⊣ EGMP
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。

# RFC — Freeze & Sensitive Window Linkage Protocol

## 1. 目的
将冻结机制与敏感期保护联动，控制关键窗口内的变更。

## 1.1 EGMP 归属轴
- Authority + Change

## 2. 机制
- 定义敏感期与冻结窗口
- 关键变更需额外审批
- 解除后恢复流程

## 2.1 产出物 (最小清单)
- 冻结声明与范围
- 敏感期清单
- 解除记录
- EvidenceChain

## 3. 与 EGMP 关系
FSL 属于 Authority + Change 轴。
## 元机制族引用

- 元机制族引用：`05-Memory/05-knowledge/distilled/active/pack--egmp-meta-mechanisms--20260216/README.md`