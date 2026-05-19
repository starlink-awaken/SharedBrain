---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Track: 全面执行：深度治理、SLO 真实化与逻辑闭环

## Overview
本音轨旨在清理 B-OS 系统中积累的 600+ 项技术债、Mock 占位符及逻辑空洞。通过接入真实指标、强制规范化导入、生成类型存根以及实装治理引擎核心算法，将系统从“原型状态”推向“生产级稳态”。

## Functional Requirements
1.  **SLO 真实化 (P0)**:
    *   移除 `bos health` 中的所有硬编码 Mock 值。
    *   实装 `MetricsOracle`：对接 `D_Immunity` 数据库统计真实指标。
2.  **全量导入债务清零 (P1)**:
    *   **规范化迁移**：移除全域残留的 `sys.path.insert`。
    *   **类型增强**：为 `organs/D_*` 符号链接目录生成 `.pyi` 类型存根文件。
3.  **治理逻辑闭环 (P1)**:
    *   **D_Logos 引擎实装**：完成 `auto_fix_engine.py` 中的 `fix_metadata` 方法。
    *   **TODO 注释大扫除**：自动化脚本提取全域 TODO 并导出为治理清单。
4.  **架构纯度与类型安全 (P2)**:
    *   实装 mypy 严格模式校验。

## Non-Functional Requirements
-   **审计合规**：`bin/metadata_audit.py` 必须 100% 成功。
-   **类型安全**：消除所有隐式 `Any` 类型导致的检查漏洞。

## Acceptance Criteria
- [ ] **AC1**: `bos health` 显示真实数据。
- [ ] **AC2**: `mypy` 严格模式全绿。
- [ ] **AC3**: 全域 `sys.path` 注入清零。
- [ ] **AC4**: `D_Logos` 具备自主修复元数据能力。
- [ ] **AC5**: 9000+ 测试全绿。

## Out of Scope
- 重写第三方依赖。
- 大规模 UI 变动。
