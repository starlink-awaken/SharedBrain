---
Type: Standard
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Carrier'
Authority: nucleus/Z-Core/L1-Intent/rules/R1-ACT-SYS-VS01-int_01_vision_statement.md
Created: '2026-02-26'
Layer: L2
Constraint: REQUIRED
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
Updated: '2026-03-01'
Upstream: Z-Core/L1-Intent/rules/R1-ACT-SYS-VS01-int_01_vision_statement.md
Summary: 关于 R2-HER-SYS-CT01-law_25_bdsk_protocol.md 的定义，主要涵盖 ---。
Tags:
- cell
- system-core
---

# ⚖️ B.D.S.K. 多元辩证治理协议



## 🤖 AI Semantic Context
> **AI 指引**: 这是系统的宪法。它规定了 Agent 的权限边界和核心禁令。你在执行敏感操作（如删除资产、跨域访问）前，必须检索此文件。

## 0. 形式化摘要 ≝

```
BDSK_Protocol ≝ {Builder, Devil, Sage, Keeper}
Verify(Proposal) ↔ ∀role ∈ BDSK_Protocol: RoleAudit(Proposal, role) = PASSED
```

## 1. 核心定义

B.D.S.K. 是 SharedBrain 的核心决策验证框架，旨在通过模拟“虚拟董事会”来对抗单一 Agent 的认知偏差。

- **B (Builder)**: 验证工程可行性、MVP 投资回报率 (ROI) 及 Ring 层级适配性。
- **D (Devil)**: 执行反脆弱性测试，挖掘安全漏洞、边缘情况及逻辑死锁。
- **S (Sage)**: 锚定 L-2 至 L0 层的核心公理，确保意图与系统灵魂长期对齐。
- **K (Keeper)**: 维护记忆连续性 (3PC)、文档标准及运维一致性。

## 2. 强制性约束

1. 所有涉及 L0-L2 层的 RFC 必须包含 **「B.D.S.K. 战略分析」** 章节。
2. 任何角色提出「CRITICAL_REJECTION」时，该 RFC 必须进入强制性的「辩证修正期」。

## 元机制族引用

- 元机制族引用：`data/organs/memory/05-docs/docs/knowledge/distilled/active/pack--egmp-meta-mechanisms--20260216/README.md`
