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
ID: RFC-20260216-DAP-01
Parent: rfc--egmp-meta-protocol--20260216.md
Tags:
- deletion
- approval
- trash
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
Summary: 关于 R2-HER-SYS-CT01-law_37_deletion_approval.md 的定义，主要涵盖 ---。
---

## 0. 形式化摘要 ≝



## 🤖 AI Semantic Context
> **AI 指引**: 这是系统的宪法。它规定了 Agent 的权限边界和核心禁令。你在执行敏感操作（如删除资产、跨域访问）前，必须检索此文件。

```
Rfcdeletionapproval20260216 ≝ { ... }
```



## 形式化摘要 ≝

```
DAP ≝ {Request, Approve, Trash, Purge}
∀d ∈ Deletion: approved(d) ⇒ permitted(d)
□ gate(Authority) ∧ ◇ recoverable(d)
DAP ⊣ EGMP
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。

# RFC — Deletion Approval Protocol

## 1. 目的
对高风险删除提供审批流程，避免误删与越权。

## 1.1 EGMP 归属轴
- Authority + Evidence

## 2. 触发条件
- L2 及以上目录删除
- 关键清单文件删除
- 回收站清空或永久删除

## 3. 流程
1. 删除申请
2. 审批与记录
3. 进入回收站
4. 需要时执行永久删除

## 4. 产出物 (最小清单)
- 删除申请记录
- 审批记录
- EvidenceChain

## 4. 与 EGMP 关系
DAP 属于 Authority + Evidence 轴。
## 元机制族引用

- 元机制族引用：`data/organs/memory/05-docs/docs/knowledge/distilled/active/pack--egmp-meta-mechanisms--20260216/README.md`
