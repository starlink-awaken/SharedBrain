---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Implementation Plan: 新一轮功能架构梳理与全域债务分析

## Phase 1: 全域债务扫描与审计 [checkpoint: 841fc8a]
- [x] Task: 运行代码静态分析与拓扑审查 a2e675d
    - [ ] 使用 `ruff`、`mypy` 或自定义的 `check_import_topology.py` 扫描依赖与类型。
- [x] Task: 审查并梳理产品/业务逻辑债务 f8e0624
    - [ ] 核对 `conductor/product.md` 与当前实现的差异，标记冗余功能。
- [x] Task: 识别测试覆盖与质量盲区 21d874e
    - [ ] 运行测试套件，排查 Flaky 测试或缺失单元测试的核心模块。
- [x] Task: Conductor - User Manual Verification 'Phase 1: 全域债务扫描与审计' (Protocol in workflow.md)

## Phase 2: 债务评估与清册生成 [checkpoint: 1924fd6]
- [x] Task: 汇总并分级债务 (P0/P1/P2/P3) f2dc47f
    - [ ] 依据影响范围，将发现的问题整理为《全域技术债务清单》(Technical Debt Ledger)。
- [x] Task: 制定 P0/P1 高优债务修复方案 2aa5fe0
    - [ ] 针对阻塞性缺陷与核心架构违规制定解决步骤。
- [x] Task: Conductor - User Manual Verification 'Phase 2: 债务评估与清册生成' (Protocol in workflow.md)

## Phase 3: 实施高优债务修复 [checkpoint: d2aa8d4]
- [x] Task: 修复 P0/P1 级别的架构与业务债务 376ffd6
    - [ ] 执行解耦、冗余剔除及核心逻辑的一致性重构。
- [x] Task: 修复 P0/P1 级别的代码与测试债务 37ced73
    - [ ] 补全关键类型提示，修复失败或不稳定的自动化测试。
- [x] Task: Conductor - User Manual Verification 'Phase 3: 实施高优债务修复' (Protocol in workflow.md)

## Phase 4: 回归验证与资产归档 [checkpoint: 484e275]
- [x] Task: 运行全量系统回归测试 3476cbe
    - [ ] 确保修复债务后没有引入新的回归问题，自动化测试全绿。
- [x] Task: 更新架构图及依赖定义文档 e350e16
    - [ ] 同步修改后的物理结构到文档资产中。
- [x] Task: Conductor - User Manual Verification 'Phase 4: 回归验证与资产归档' (Protocol in workflow.md)
## Phase: Review Fixes
- [x] Task: Apply review suggestions 41be3df
