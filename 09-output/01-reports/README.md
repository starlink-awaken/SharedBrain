---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 09-output/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L4
Constraint: REQUIRED
Type: Knowledge
---
## 0. 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。



# 📊 Reports — 系统报告索引


---

## 1. 概览 (Overview)

`09-output/01-reports/` 存储系统的所有正式报告。这些报告是系统状态的**快照 (Snapshots)**，用于记录决策、进度和复盘结果。

**主要类型**:
- **Sprint Report**: 阶段性任务总结。
- **Incident Report**: 事故与异常记录。
- **Analysis Report**: 深度研究与架构分析。
- **Audit Report**: 治理合规性审计。

## 2. 命名规范 (Naming Convention)

文件必须采用以下格式：
`[YYYYMMDD]-[type]-[description].md`

**示例**:
- `20260214-sprint-phase0-summary.md`
- `20260215-audit-governance-check.md`

## 3. 报告标准 (Standard)

所有报告必须包含 Frontmatter 元数据：

```yaml
---
Type: [Sprint | Incident | Analysis | Audit]
Date: [YYYY-MM-DD]
Author: [@Worker-Name]
Status: [DRAFT | FINAL]
---
```

## 4. 索引 (Index)

*(auto-generated via synapse.py)*
[列表占位符]
