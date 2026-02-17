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



# DELIVERY: Trinity Kernel CLI & RFC Automation (G-7, G-8)

**Status**: DELIVERED
**Date**: 2026-02-15
**Author**: @Worker-OpenCode
**Tasks**: G-7, G-8

---

## 1. 交付摘要 (Executive Summary)

本交付物实现了 **Trinity Kernel** 的统一命令行入口 (`trinity.py`) 和 RFC 自动化校验工具 (`rfc_check.py`)。这标志着 SharedBrain 从"脚本集合"向"集成化内核"迈出了关键一步。

## 2. 产出物清单 (Artifacts)

| ID | 文件路径 | 说明 |
|:---|:---|:---|
| **G-8** | `10-support/01-scripts/trinity.py` | **Trinity CLI** — 统一入口，支持 `boot`, `sync`, `rfc-check` 等子命令。 |
| **G-7** | `10-support/01-scripts/rfc_check.py` | **RFC Validator** — 自动化校验 RFC 的命名、元数据和结构。 |
| **Fix** | `rfc--trinity-kernel--20260215.md` | 修复了 RFC 文件的 YAML Frontmatter 格式问题。 |

## 3. 功能验证 (Verification)

### 3.1 Trinity CLI
```bash
$ python3 trinity.py --help
# 输出帮助信息，列出可用子命令
```

### 3.2 RFC Check
```bash
$ python3 trinity.py rfc-check 06-context/01-rfc/active/rfc--trinity-kernel--20260215.md
# 🔍 Checking rfc--trinity-kernel--20260215.md...
#   ✅ Naming
#   ✅ Frontmatter
#   ✅ Structure
# ✅ RFC Check Passed
```

## 4. 设计决策 (Design Decisions)

1.  **Zero Dependency**: 使用标准库 `argparse` 和 `subprocess`，避免引入外部依赖 (如 `click`)，确保 Kernel 的轻量级和可移植性。
2.  **Dispatcher Pattern**: `trinity.py` 不包含具体逻辑，仅作为调度器分发任务给专用脚本，保持模块解耦。
3.  **Strict Validation**: `rfc_check.py` 强制检查 YAML Frontmatter，确保元数据标准 (UMS) 的执行。

## 5. 后续建议 (Next Steps)

1.  **Alias**: 建议在 `.bashrc` 或 `.zshrc` 中添加 `alias trinity="python3 10-support/01-scripts/trinity.py"` 以便快速调用。
2.  **Integration**: 将 `rfc-check` 集成到 Git Pre-commit Hook 中 (G-10)。

---

*Delivered by @Worker-OpenCode*
