---
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Archetype_Source: Z-Spore/archetypes/cells/law_18_access_control.md
Class: Cell
Created: '2026-03-01'
Updated: '2026-03-01'
Version: 1.0.0
Summary: 'Auto-distilled logic for R2-ACT-SYS-CE01-law_18_access_control.md via Shadow Reasoning.'
Tags:
- cell
- differentiated
---

## 0. 形式化摘要 ≝



## 🤖 AI Semantic Context
> **AI 指引**: 这是系统的宪法。它规定了 Agent 的权限边界和核心禁令。你在执行敏感操作（如删除资产、跨域访问）前，必须检索此文件。

```
Rfcaccesscontrol20260216 ≝ { ... }
```



## 形式化摘要 ≝

```
ACP ≝ {Role, Permission, Scope}
∀a ∈ Action: permitted(a) ⇒ allowed(a)
□ enforce(Permission) ∧ ◇ refine(Scope)
ACP ⊣ EGMP
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。

# RFC — Access Control Protocol

## 1. 目的
定义角色权限与动作范围，避免越权操作。

## 2. 机制
- 角色-权限矩阵
- 授权链验证

## 2.1 触发条件
- 新角色/权限变更
- 高风险操作请求

## 2.2 产出物 (最小清单)
- 权限矩阵
- 授权记录
- EvidenceChain

## 3. 与 EGMP 关系
ACP 属于 Authority 轴。
## 元机制族引用

- 元机制族引用：`05-Memory/05-knowledge/distilled/active/pack--egmp-meta-mechanisms--20260216/README.md`