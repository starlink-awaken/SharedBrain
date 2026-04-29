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
ID: RFC-20260216-VWP-01
Parent: rfc--egmp-meta-protocol--20260216.md
Tags:
- value
- weighting
- accountability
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
Summary: 关于 R2-HER-SYS-CT01-law_89_value_weighting.md 的定义，主要涵盖 ---。
---

## 0. 形式化摘要 ≝



## 🤖 AI Semantic Context
> **AI 指引**: 这是系统的宪法。它规定了 Agent 的权限边界和核心禁令。你在执行敏感操作（如删除资产、跨域访问）前，必须检索此文件。

```
Rfcvalueweighting20260216 ≝ { ... }
```



## 形式化摘要 ≝

```
VWP ≝ {Value, Weight, Feedback, Sanction}
∀w ∈ Worker: weight(w) ← feedback(w)
□ reward(quality) ∧ ◇ correct(deviation)
VWP ⊣ EGMP
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。

# RFC — Value & Weighting Protocol

## 1. 目的
建立价值评价体系与 Worker 权重反馈机制。

## 2. 核心指标
- 问题贡献值
- 执行质量值
- 闭环完整度
- 协作影响值

## 2.1 触发条件
- 任务交付完成
- 复盘产出
- 审计结果生成

## 2.2 产出物 (最小清单)
- 权重评分记录
- 激励/惩戒记录
- EvidenceChain

## 3. 与 EGMP 关系
VWP 属于 Value 轴。
## 元机制族引用

- 元机制族引用：`data/organs/memory/05-docs/docs/knowledge/distilled/active/pack--egmp-meta-mechanisms--20260216/README.md`
