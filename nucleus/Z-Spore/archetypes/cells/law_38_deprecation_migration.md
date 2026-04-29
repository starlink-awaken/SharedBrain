---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Codex'
Authority: nucleus/Z-Core/L1-Intent/rules/R1-ACT-SYS-VS01-int_01_vision_statement.md
Created: '2026-02-16'
Updated: '2026-03-01'
Layer: L2
Constraint: REQUIRED
Type: Protocol
ID: RFC-20260216-DMP-01
Parent: rfc--egmp-meta-protocol--20260216.md
Tags:
- deprecation
- migration
- governance
Protection: SACRED
Membrane:
  Protocol: Constitutional_Contract_v1
  Interfaces:
  - name: query_rights
    desc: 查询 Agent 在此法框架下的权限边界。
  Constraints:
  - trigger: SENSITIVE_OP
    action: InquisitionEngine.check_authority
    desc: 敏感操作必须匹配宪法授权。
Class: Cell
Upstream: Z-Core/L1-Intent/rules/R1-ACT-SYS-VS01-int_01_vision_statement.md
Summary: 关于 R2-HER-SYS-CT01-law_38_deprecation_migration.md 的定义，主要涵盖 ---。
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

- 元机制族引用：`data/organs/memory/05-docs/docs/knowledge/distilled/active/pack--egmp-meta-mechanisms--20260216/README.md`
