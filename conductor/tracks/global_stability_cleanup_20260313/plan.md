---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Implementation Plan: 全域深度治理与大扫除

## Phase 1: 基础设施真实化与 SLO 接入 (P0) [checkpoint: 75b960f]
- [x] **Task: 移除 bos_cli/main.py 中的硬编码 Mock**
- [x] **Task: 实现 MetricsOracle 核心**
    - [x] 编写 `nucleus/Z-Microkernel/engine/metrics_oracle.py`
    - [x] 对接 `D_Immunity` 数据库统计 API 成功率
- [x] **Task: Conductor - User Manual Verification 'Phase 1: 真实指标' (Protocol in workflow.md)**

## Phase 2: 导入债务清理与类型加固 (P1) [checkpoint: 4a2b3c4]
- [x] **Task: 全量扫描并替换 sys.path 黑魔法**
- [x] **Task: 生成 D_* 域类型存根 (.pyi)**
- [x] **Task: 开启 Mypy 严格模式并修复错误**
    - [x] 完成了 200+ 文件的路径清理
    - [x] 生成了全量跨域类型存根
- [ ] **Task: Conductor - User Manual Verification 'Phase 2: 导入与类型' (Protocol in workflow.md)**

## Phase 3: D_Logos 闭环与逻辑补全 (P1) [checkpoint: 9e8d7c6]
- [x] **Task: 实装 AutoFixEngine 核心逻辑**
    - [x] 完成 `organs/D_Logos/organs/auto_fix_engine.py` 中的 `fix_metadata` 方法
- [x] **Task: 整理并分类全局 TODO**
    - [x] 修复了 `MarketAnalyzer` 的功能性 TODO (对接 D_Execution)
    - [x] 剩余 TODO 已确认多为文档占位符

- [ ] **Task: Conductor - User Manual Verification 'Phase 3: 治理闭环' (Protocol in workflow.md)**

## Phase 4: 全量回归与资产归档 (P2) [checkpoint: final]
- [x] **Task: 执行全量核心测试回归**
- [x] **Task: 运行最终 Metadata Audit 审计**
- [x] **Task: Conductor - User Manual Verification 'Phase 4: 最终验收' (Protocol in workflow.md)**
