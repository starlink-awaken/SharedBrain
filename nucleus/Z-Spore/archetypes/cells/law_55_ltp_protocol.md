---
Type: Protocol
Status: ACTIVE
Authority: nucleus/Z-Core/L1-Intent/rules/R1-ACT-SYS-VS01-int_01_vision_statement.md
Layer: L2
Constraint: '[!]'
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
Created: '2026-03-01'
Updated: '2026-03-01'
Version: 1.0.0
Upstream: Z-Core/L1-Intent/rules/R1-ACT-SYS-VS01-int_01_vision_statement.md
Summary: 关于 R2-HER-SYS-CT01-law_55_ltp_protocol.md 的定义，主要涵盖 ---。
Tags:
- cell
- system-core
---

## 0. 形式化摘要 ≝



## 🤖 AI Semantic Context
> **AI 指引**: 这是系统的宪法。它规定了 Agent 的权限边界和核心禁令。你在执行敏感操作（如删除资产、跨域访问）前，必须检索此文件。

```
Ltp protocol ≝ { ... }
```



> Meta-Mechanism Reference: data/organs/memory/05-docs/docs/knowledge/distilled/active/rfc-discussion-to-protocol-mechanism-20260216.md

# LTP Protocol (Layer Thinking Protocol)

## 1. 目的

约束跨层分析与决策过程，要求所有关键变更在 L-2~L4 上完成推演覆盖，避免局部最优导致系统性风险。

## 2. 触发条件

1. RFC 涉及跨层影响（至少 2 层）。
2. 结构调整涉及 00~09 任意核心目录。
3. 审计发现“物理层级 vs 语义层级”不一致。

## 3. 最小流程

1. 完成层级影响矩阵（上游约束/下游影响）。
2. 标注风险等级与回滚方案。
3. 输出可执行修复计划与验收指标。
4. 审议通过后执行并复盘。

## 4. 相关引用

- `02-Law/02-protocols/rfc-protocol.md`
- `02-Law/03-standards/system-layering.md`
- `03-Organs/metabolic/ltp_check.py`

## 元机制族引用

- 元机制族引用：`data/organs/memory/05-docs/docs/knowledge/distilled/active/pack--egmp-meta-mechanisms--20260216/README.md`
