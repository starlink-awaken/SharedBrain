---
Type: Project
Status: PROPOSAL
Version: 1.0
Owner: '@Worker-Kiro'
Created: 2026-02-16
Layer: L3
---

# SharedBrain 全面治理修复项目

## 项目概述

针对 @Prime 提出的"项目整体治理，特别是目录结构、命名、层级关系"需求，制定的全面治理修复方案。

## 问题诊断

基于 @Worker-Codex 的 LayerMap RFC 评估：

- **Layer 不一致**: 461 个文件 (21%)
- **元数据缺失**: 242 个文件 (11%)
- **风险集中**: `09-output` (375 个)、`06-context` (122 个)、`07-memory` (173 个)

## 解决方案

### 三阶段方案

1. **Phase 1: 紧急修复 (P0)** — 1-2 天
   - LayerMap 对齐
   - 命名规范修复
   - 治理门禁建立

2. **Phase 2: 系统性整理 (P1)** — 3-5 天
   - 目录结构优化
   - 历史文档归档
   - 批量修复

3. **Phase 3: 长效机制 (P2)** — 持续
   - 自动化检查
   - 文档模板
   - 治理文档

## 项目文档

- **总体方案**: [governance-master-plan.md](./governance-master-plan.md)
- **执行清单**: [execution-checklist.md](./execution-checklist.md)

## 预期成果

- ✅ Layer 不一致率: 21% → 0%
- ✅ 元数据缺失率: 11% → 0%
- ✅ 目录结构清晰，所有目录有 README
- ✅ 历史文档完整归档
- ✅ 自动化检查建立
- ✅ 文档模板完善

## 时间与资源

- **预计时间**: 10 个工作日 (2 周)
- **主执行者**: @Worker-Kiro
- **协作者**: @Worker-Codex, @Worker-Antigravity, @Worker-Claude
- **审查者**: @Prime, @Board

## 当前状态

**状态**: PROPOSAL - 等待 @Prime 审批

**前置依赖**:
- RFC-20260216-LARM-01 (LayerMap 对齐) 需要先批准

**所需决策**:
1. 是否批准此治理方案？
2. 是否批准 LayerMap RFC？
3. 何时启动执行？

## 快速启动

一旦获得批准：

```bash
# 1. 创建备份目录
mkdir -p 99-backup/governance-remediation-20260216

# 2. 开始 Phase 1
# 参考 execution-checklist.md Day 1 任务

# 3. 每日进度汇报
# 更新 execution-checklist.md 完成状态
```

---

**创建者**: @Worker-Kiro
**创建时间**: 2026-02-16
**项目 ID**: GOV-REM-2026-02
