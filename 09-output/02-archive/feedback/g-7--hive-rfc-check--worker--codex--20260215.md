---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Codex'
Authority: 07-memory/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L4
Constraint: REQUIRED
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



# DELIVERY — G-7 `hive rfc check` 自动化工具

**任务**: G-7 `hive rfc check` 自动化工具开发  
**执行人**: @Worker-Codex  
**日期**: 2026-02-15  

---

## 1. 交付内容

1. 新增 CLI：`10-support/01-scripts/hive.py`
2. 索引更新：`10-support/01-scripts/README.md`

---

## 2. 使用方式

```bash
python 10-support/01-scripts/hive.py rfc check --active
python 10-support/01-scripts/hive.py rfc check --all
python 10-support/01-scripts/hive.py rfc check 06-context/01-rfc/active/rfc--example--20260215.md
```

> 实际执行委托给 `rfc_check.py`，保持一致性与复用。

---

## 3. 验收要点

- `hive rfc check` 可用
- 参数透传有效（`--active` / `--all` / 单文件）
- 无破坏性操作

