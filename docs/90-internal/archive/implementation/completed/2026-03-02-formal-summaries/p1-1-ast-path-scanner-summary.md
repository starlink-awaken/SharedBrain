---
Type: Unknown
Status: ACTIVE
Version: 1.0.0
Owner: '@Unassigned'
Updated: '2026-03-14'
Authority: docs/AGENTS.md
---

## 0. 形式化摘要 ≝

```logic
Document(Name) :
    Define(Goal)    : [待补充 - 一句话描述文档目标]
    Define(Scope)   : [待补充 - 适用范围]
□ (Success_Criteria)
Constraint: "[!!]" (关键约束)
```

## 🤖 AI Semantic Context

> **AI 指引**: [待补充 - AI 应如何理解和使用此文档]
>
> **使用时机**:
> 1. [场景 1 - 待补充]
> 2. [场景 2 - 待补充]
>
> **禁止行为**:
> - [禁止事项 1 - 待补充]



# P1.1 AST 路径扫描工具 - 实施总结

## 任务概述

**目标**: 创建智能的硬编码路径扫描器，使用 AST 分析避免误报，并修复发现的 error 级别硬编码路径

**日期**: 2026-03-02

**状态**: ✅ 已完成
## 符合的设计原则

### ✅ 渐进式重构
- 保持现有 API 接口不变
- 修改仅涉及内部实现
- 支持向后兼容（显式传入参数仍有效）

### ✅ 向后兼容
- 所有修改都保留了显式传入参数的能力
- 仅在未提供参数时使用新的解析逻辑

### ✅ 实用主义
- 优先修复最严重的 error 级别问题
- Warning 级别的相对路径保持不变（它们是合理的）

### ✅ 软编码公理
- 所有硬编码的绝对路径都已移除
- 使用环境变量或配置系统
- 符合 R0-ACT-SYS-AX01-07 软编码公理
## 相关文件

### 已修改的文件
- `nucleus/Z-Spore/engine/env_resolver.py`
- `nucleus/Z-Spore/engine/archetype_distiller.py`
- `nucleus/Z-Spore/engine/leviathan_dashboard.py`
- `nucleus/Z-Spore/engine/primordial_toolkit.py`
- `nucleus/Z-Spore/engine/mutation_validator.py`
- `nucleus/Z-Spore/engine/compute_harvester.py`

### 已创建的文件
- `bin/devtools/scan_hardcoded_paths.py`
- `hardcoded_paths_report.md`
- `P1.1_ast_path_scanner_summary.md` (本文件)

### 符号链接（自动同步）
- `nucleus/Z-Microkernel/organs/env_resolver.py` → `../../Z-Spore/engine/env_resolver.py`
- `nucleus/Z-Microkernel/organs/archetype_distiller.py` → `../../Z-Spore/engine/archetype_distiller.py`
- `nucleus/Z-Microkernel/organs/compute_harvester.py` → `../../Z-Spore/engine/compute_harvester.py`
- `nucleus/Z-Microkernel/organs/leviathan_dashboard.py` → `../../Z-Spore/engine/leviathan_dashboard.py`
- `nucleus/Z-Microkernel/organs/primordial_toolkit.py` → `../../Z-Spore/engine/primordial_toolkit.py`
## 验证清单

- ✅ 创建 AST 扫描工具
- ✅ 扫描 nucleus 目录
- ✅ 识别所有 error 级别硬编码路径
- ✅ 修复所有 error 级别问题
- ✅ 验证修复后的扫描结果
- ✅ 创建实施总结文档
- ✅ 生成详细扫描报告

---

## 作者说明

本次修复严格遵循软编码公理 (R0-ACT-SYS-AX01-07)，所有硬编码的绝对路径都已通过环境变量或配置系统替换。修复后的代码更加可移植和可维护。
