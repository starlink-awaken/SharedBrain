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
ID: RFC-20260216-FSL-01
Parent: rfc--egmp-meta-protocol--20260216.md
Tags:
- freeze
- sensitive
- linkage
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
Summary: 关于 R2-HER-SYS-CT01-law_48_freeze_sensitive_linkage.md 的定义，主要涵盖 ---。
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

- 元机制族引用：`data/organs/memory/05-docs/docs/knowledge/distilled/active/pack--egmp-meta-mechanisms--20260216/README.md`
