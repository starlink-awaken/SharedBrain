# Implementation Plan: 全域深度治理与大扫除

## Phase 1: 基础设施真实化与 SLO 接入 (P0) [checkpoint: 75b960f]
- [x] **Task: 移除 bos_cli/main.py 中的硬编码 Mock**
- [x] **Task: 实现 MetricsOracle 核心**
    - [x] 编写 `nucleus/Z-Microkernel/engine/metrics_oracle.py`
    - [x] 对接 `D-Immunity` 数据库统计 API 成功率
- [x] **Task: Conductor - User Manual Verification 'Phase 1: 真实指标' (Protocol in workflow.md)**

## Phase 2: 导入债务清理与类型加固 (P1)
- [ ] **Task: 全量扫描并替换 sys.path 黑魔法**
- [ ] **Task: 生成 D-* 域类型存根 (.pyi)**
- [ ] **Task: 开启 Mypy 严格模式并修复错误**
- [ ] **Task: Conductor - User Manual Verification 'Phase 2: 导入与类型' (Protocol in workflow.md)**

## Phase 3: D-Logos 闭环与逻辑补全 (P1)
- [ ] **Task: 实装 AutoFixEngine 核心逻辑**
    - [ ] 完成 `organs/D-Logos/organs/auto_fix_engine.py` 中的 `fix_metadata` 方法
- [ ] **Task: TODO 注释分类与清理**
- [ ] **Task: Conductor - User Manual Verification 'Phase 3: 治理闭环' (Protocol in workflow.md)**

## Phase 4: 全量回归与资产归档 (P2)
- [ ] **Task: 执行全量 9000+ 测试回归**
- [ ] **Task: 运行最终 Metadata Audit 审计**
- [ ] **Task: Conductor - User Manual Verification 'Phase 4: 最终验收' (Protocol in workflow.md)**
