# Implementation Plan: 全项债务分析与治理 (Omni-Debt Audit & Remediation)

## Phase 1: 深度审计与问题识别 (Audit & Identification)
- [ ] Task: 架构与技术债审计
    - 扫描循环依赖、`sys.path` 注入及非规范导入。
    - 检查模块导入拓扑（Import Topology）。
- [ ] Task: 质量、文档与产品债审计
    - 扫描缺失的 docstrings、陈旧的 `AGENTS.md`。
    - 评估 CLI 交互反馈与报错信息清晰度。
- [ ] Task: 生成初步审计报告
    - 汇总所有发现至 `DEBT_AUDIT_REPORT.md`。
- [ ] Task: Conductor - User Manual Verification 'Phase 1: 审计与识别' (Protocol in workflow.md)

## Phase 2: 方案制定与注册更新 (Strategy & Registry)
- [ ] Task: 制定治理策略
    - 为每个审计项匹配具体的修复策略（重构/重写/文档）。
- [ ] Task: 更新全域债务注册表
    - 将高优项正式录入 `TECHNICAL_DEBT.md`。
- [ ] Task: Conductor - User Manual Verification 'Phase 2: 方案与注册' (Protocol in workflow.md)

## Phase 3: 自动化治理与资产修复 (Remediation)
- [ ] Task: 自动修复元数据与 Frontmatter
    - 运行治理脚本修复元数据冲突。
- [ ] Task: 文档模版补全与更新
    - 同步并补齐陈旧的 `AGENTS.md` 描述。
- [ ] Task: 遗留脚本清理
    - 移除 `bin/` 和 `organs/` 中的冗余或重复脚本。
- [ ] Task: Conductor - User Manual Verification 'Phase 3: 治理与修复' (Protocol in workflow.md)

## Phase 4: 全量回归与结项 (Final Verification)
- [ ] Task: 核心路径回归测试
    - 确保治理操作未引入副作用。
- [ ] Task: Conductor - User Manual Verification 'Phase 4: 最终结项' (Protocol in workflow.md)
