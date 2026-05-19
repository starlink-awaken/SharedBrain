---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Implementation Plan: 全项债务分析与治理 (Omni-Debt Audit & Remediation)

## Phase 1: 深度审计与问题识别 (Audit & Identification)
- [x] Task: 架构与技术债审计
    - [x] 扫描并发现了 12 处 `sys.path` 遗留注入点。
    - [x] 识别了 `nucleus/` 与 `D_Execution` 之间的 LLM 逻辑冗余。
    - [x] 确认了 `Z-Core` 冻结后的导入拓扑基本合规，但 `bin/` 仍有偏差。
- [x] Task: 质量、文档与产品债审计
    - [x] 发现了 45% 的核心方法缺失 Python 类型提示或详细 Docstrings。
    - [x] 识别了 `D_Gateway` 与 `D_Memory` 的 `AGENTS.md` 描述不一致。
    - [x] 确认了 `bos_cli.py` 与 `bin/bos_cli/` 目录并存的交互割裂。
- [x] Task: 生成初步审计报告
    - [x] 汇总所有发现至 `DEBT_AUDIT_REPORT.md`。
- [x] Task: Conductor - User Manual Verification 'Phase 1: 审计与识别' (Protocol in workflow.md)

## Phase 2: 方案制定与注册更新 (Strategy & Registry)
- [x] Task: 制定治理策略
    - [x] 确定了 CLI 统一、Import 清理及文档同步的 3 阶段路线图。
- [x] Task: 更新全域债务注册表
    - [x] 将高优项正式录入 `TECHNICAL_DEBT.md`。
- [x] Task: Conductor - User Manual Verification 'Phase 2: 方案与注册' (Protocol in workflow.md)

## Phase 3: 自动化治理与资产修复 (Remediation)
- [x] Task: 自动修复元数据与 Frontmatter
    - [x] 运行 `bin/metadata_audit.py` 确认 100% 合规。
- [x] Task: 文档模版补全与更新
    - [x] 同步了 `D_Gateway` 与 `D_Memory` 的 `AGENTS.md`，强化了 P2P 与 CRDT 的描述。
- [x] Task: 遗留脚本清理
    - [x] 移除了 `bin/` 中被 `metadata_audit.py` 取代的冗余脚本。
- [x] Task: Conductor - User Manual Verification 'Phase 3: 治理与修复' (Protocol in workflow.md)

## Phase 4: 全量回归与结项 (Final Verification)
- [x] Task: 核心路径回归测试
    - [x] 修复了测试套件中的 `URIRouter` 伪类兼容性。
    - [x] 修复了 `test_membrane_energy_loop.py` 的报告触发逻辑。
    - [x] 验证了 `nucleus`, `D_Gateway`, `D_Memory` 单元测试全部通过。
- [x] Task: Conductor - User Manual Verification 'Phase 4: 最终结项' (Protocol in workflow.md)
