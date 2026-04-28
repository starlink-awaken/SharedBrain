# 全域技术债务清单 (Technical Debt Ledger)

Historical reference only. Current debt tracking lives in `docs/25-implementation/milestones/tech-debt-tracker.md`.

## 状态摘要
- **P0 (阻塞级)**: 1
- **P1 (核心/规范级)**: 3
- **P2 (一般优化)**: 1
- **P3 (低优/建议)**: 0

---

## 债务详情

### P0 - 阻塞与安全隐患
- **[DBT-04] 正式验证脚本损坏**: `tests/formal/test_task_store_invariants.py` 收集报错。
  - **影响**: 任务持久化状态机的不变式验证失效，无法保证复杂并发下的数据一致性。
  - **修复**: 修复导入路径或 Mock 依赖，恢复 `pytest` 收集能力。

### P1 - 架构与一致性债务
- **[DBT-01] 产品定义文档编号混乱**: `conductor/product.md` 功能项编号无序。
  - **影响**: 增加认知负载，不利于产品能力的对外展示。
  - **修复**: 按功能层级重新排序。
- **[DBT-02] 模块命名不统一**: 中划线 (`-`) 与下划线 (`_`) 在物理目录与文档中混用。
  - **影响**: 导致自动化脚本路径解析失败。
  - **修复**: 统一物理层为下划线，文档引用对齐。
- **[DBT-03] 开发环境依赖缺失**: `tests/property` 依赖 `hypothesis` 但未在环境中安装。
  - **影响**: 导致测试套件收集阶段中断 (Exit Code 4)。
  - **修复**: 更新 `requirements-dev.txt` 并安装。

### P2 - 质量与性能债务
- **[DBT-05] 核心测试覆盖盲区**: 源代码与测试文件比率为 1253:1094。
  - **影响**: 约 15% 的代码变更缺乏自动化防护。
  - **修复**: 逐步建立覆盖率基准。
