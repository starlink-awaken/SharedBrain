---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Codex'
Authority: nucleus/Z-Core/L1-Intent/rules/R1-ACT-SYS-VS01-int_01_vision_statement.md
Created: '2026-02-16'
Updated: '2026-03-01'
Layer: L2
Constraint: REQUIRED
Type: Standard
ID: RFC-20260216-VDDP-01
Parent: rfc--egmp-meta-protocol--20260216.md
Tags:
- value
- drift
- meta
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
Summary: 关于 R2-HER-SYS-CT01-law_88_value_drift_detection.md 的定义，主要涵盖 ---。
---

## 0. 形式化摘要 ≝



## 🤖 AI Semantic Context
> **AI 指引**: 这是系统的宪法。它规定了 Agent 的权限边界和核心禁令。你在执行敏感操作（如删除资产、跨域访问）前，必须检索此文件。

```
Rfcvaluedriftdetection20260216 ≝ { ... }
```



## 形式化摘要 ≝

```
VDDP ≝ {Signal, Drift, Correct}
∀v ∈ Value: drift(v) ⇒ detect(v)
□ monitor(Value) ∧ ◇ correct(Deviation)
VDDP ⊣ EGMP
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。

# RFC — Value Drift Detection Protocol

## 1. 目的
监测提案与执行是否偏离价值观体系。

## 2. 触发条件
- 高风险变更
- 价值争议
- 复盘发现偏差

## 3. 产出物
- 漂移检测记录
- 纠偏建议
- EvidenceChain

## 4. 与 EGMP 关系
VDDP 属于 Value + Authority 轴。
## 元机制族引用

- 元机制族引用：`data/organs/memory/05-docs/docs/knowledge/distilled/active/pack--egmp-meta-mechanisms--20260216/README.md`
