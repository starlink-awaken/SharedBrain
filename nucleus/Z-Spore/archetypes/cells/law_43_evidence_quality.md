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
ID: RFC-20260216-EQP-01
Parent: rfc--egmp-meta-protocol--20260216.md
Tags:
- evidence
- quality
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
Summary: 关于 R2-HER-SYS-CT01-law_43_evidence_quality.md 的定义，主要涵盖 ---。
---

## 0. 形式化摘要 ≝



## 🤖 AI Semantic Context
> **AI 指引**: 这是系统的宪法。它规定了 Agent 的权限边界和核心禁令。你在执行敏感操作（如删除资产、跨域访问）前，必须检索此文件。

```
Rfcevidencequality20260216 ≝ { ... }
```



## 形式化摘要 ≝

```
EQP ≝ {Evidence, Score, Threshold, Audit}
∀e ∈ Evidence: score(e) ≥ threshold ⇒ acceptable(e)
□ normalize(Scoring) ∧ ◇ improve(Evidence)
EQP ⊣ EGMP
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。

# RFC — Evidence Quality Protocol

## 1. 目的
统一证据质量标准，避免“低质量证据”驱动决策。

## 2. 机制
- 证据评分与阈值
- 低质量证据必须补充或降权

## 2.1 触发条件
- 证据不可验证或缺字段
- 决策争议需要证据复核

## 2.2 产出物 (最小清单)
- 证据评分记录
- 补证/降权记录
- EvidenceChain

## 3. 与 EGMP 关系
EQP 属于 Evidence 轴。
## 元机制族引用

- 元机制族引用：`data/organs/memory/05-docs/docs/knowledge/distilled/active/pack--egmp-meta-mechanisms--20260216/README.md`
