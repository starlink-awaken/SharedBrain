---
Type: Document
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
# 全域技术债务清单 (Technical Debt Ledger)

Historical reference only. Current debt tracking lives in `docs/25-implementation/milestones/tech-debt-tracker.md`, and this file must not be used for active prioritization or current status counts.

## 状态摘要
- **P0 (阻塞级)**: 0
- **P1 (核心/规范级)**: 2
- **P2 (一般优化)**: 1
- **P3 (低优/建议)**: 0

---

## 债务详情

### P0 - 阻塞与安全隐患
- _(empty — DBT-04 已修复，详见已解决条目区段。)_

### P1 - 架构与一致性债务
- **[DBT-01] 产品定义文档编号混乱**: `conductor/product.md` 功能项编号无序。
  - **影响**: 增加认知负载，不利于产品能力的对外展示。
  - **修复**: 按功能层级重新排序。
- **[DBT-02] 模块命名不统一**: 中划线 (`-`) 与下划线 (`_`) 在物理目录与文档中混用。
  - **影响**: 导致自动化脚本路径解析失败。
  - **修复**: 统一物理层为下划线，文档引用对齐。

### P2 - 质量与性能债务
- **[DBT-05] 核心测试覆盖盲区**: 源代码与测试文件比率为 1253:1094。
  - **影响**: 约 15% 的代码变更缺乏自动化防护。
  - **修复**: 逐步建立覆盖率基准。

---

## 已解决（保留历史记录）

- **[DBT-03] 开发环境依赖缺失** ✅ RESOLVED 2026-04-30
  - `hypothesis` 已声明在 `requirements/dev.txt` 并随 `.venv` 安装（v6.152.4）。
  - 验证：`tests/property/` 收集与执行正常。
- **[DBT-04] 正式验证脚本损坏** ✅ RESOLVED 2026-04-30
  - `tests/formal/test_task_store_invariants.py` 当前可正常收集并通过两条不变式：
    `test_task_store_terminal_state_invariants`、`test_task_store_retry_count_invariant`。
  - 验证：`.venv/bin/python -m pytest tests/formal/test_task_store_invariants.py` 全绿。
