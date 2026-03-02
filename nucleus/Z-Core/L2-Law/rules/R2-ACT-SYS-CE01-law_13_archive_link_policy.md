---
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Archetype_Source: Z-Spore/archetypes/cells/law_13_archive_link_policy.md
Class: Cell
Created: '2026-03-01'
Updated: '2026-03-01'
Version: 1.0.0
Summary: 'Auto-distilled logic for R2-ACT-SYS-CE01-law_13_archive_link_policy.md via Shadow Reasoning.'
Tags:
- cell
- differentiated
---

## 0. 形式化摘要 ≝



## 🤖 AI Semantic Context
> **AI 指引**: 这是系统的宪法。它规定了 Agent 的权限边界和核心禁令。你在执行敏感操作（如删除资产、跨域访问）前，必须检索此文件。

```
Archive link policy ≝ { ... }
```



# Archive Link Policy
> Meta-Mechanism Reference: 05-Memory/05-knowledge/distilled/active/rfc-discussion-to-protocol-mechanism-20260216.md

## 1. 目标

定义归档资产（`archive` 桶）断链治理策略，避免历史噪音干扰当前发布门禁。

## 2. 范围

1. `05-Memory/05-knowledge/distilled/archive/**`
2. `06-Excrete/02-archive/**`
3. 其他路径中包含 `/archive/` 的文档

## 3. 规则

1. `active` 断链是门禁项，必须为 0。
2. `archive` 断链默认不阻塞发布，但必须纳入统计。
3. 当 `archive` 断链 > 50 或单文件断链 > 5 时，触发专项清理任务。
4. archive 中文档的模板占位链接可保留，但必须标记为“历史示例”。

## 4. 产出要求

触发专项清理时必须产出：

1. 断链审计报告：`06-Excrete/01-06-Excrete/01-reports/archive-link-audit-YYYYMMDD.md`
2. 处理清单（修复/保留/忽略）
3. bulletin 公告（含残余风险）

## 5. 校验

1. `python3 03-Organs/metabolic/link-check.py --scope active`
2. `python3 03-Organs/metabolic/link-check.py --scope all`

## 元机制族引用

- 元机制族引用：`05-Memory/05-knowledge/distilled/active/pack--egmp-meta-mechanisms--20260216/README.md`