---
Type: Report
Status: ACTIVE
Layer: L4-Operations
Version: 1.0.0
Owner: '@Kiro'
Authority: nucleus/Z-Microkernel/gateways/AGENTS.md
Created: 2026-03-07
Updated: 2026-03-07
Summary: organs/*.py/ 目录错误创建问题修复报告 — BaseMembrane 路径验证增强，26个错误目录清理
Tags:
  - report
  - bugfix
  - base-membrane
  - path-validation
  - cleanup
---

# organs/*.py/ 目录错误创建问题修复报告

## 概述

修复了系统运行时自动创建 26 个错误目录的问题（`organs/arbitrator.py/data/`, `organs/cognitive_bus.py/data/` 等）。

## 文档索引

1. **[01-root-cause-analysis.md](01-root-cause-analysis.md)** - 根本原因深度分析
   - 问题描述与现象
   - 代码逻辑分析
   - 错误场景复现
   - 历史遗留问题
   - 详细修复方案
   - 验证结果
   - 预防措施

2. **[02-fix-summary-zh.md](02-fix-summary-zh.md)** - 修复总结（中文）
   - 问题简述
   - 根本原因
   - 修复方案
   - 验证结果
   - 影响范围

## 快速总结

### 问题
`BaseMembrane._ensure_data_directory()` 方法将 `.py` 文件名误当作目录名，创建了 26 个错误目录。

### 根本原因
```python
# 错误逻辑
parts = ["organs", "arbitrator.py"]
domain_dir = parts[1]  # "arbitrator.py" ❌
# 创建: organs/arbitrator.py/data/ ❌
```

### 修复方案
1. ✅ 增强路径验证（Domain 必须以 `D-` 开头，不能以 `.py` 结尾）
2. ✅ 清理 26 个错误目录
3. ✅ 所有测试通过

### 修复的文件
- `nucleus/Z-Microkernel/gateways/base_membrane.py`
- `nucleus/Z-Spore/init/base_membrane.py` (符号链接)

### 清理脚本
- `bin/devtools/cleanup/remove_invalid_organ_directories.py`

## 验证

```bash
# 确认没有错误目录
$ find organs -maxdepth 1 -type d -name "*.py" | wc -l
0

# 确认正常目录存在
$ ls -d organs/D-*/data/
organs/D-Economy/data/
organs/D-Execution/data/
organs/D-Genesis/data/
organs/D-Immunity/data/
organs/D-Memory/data/
...

# 测试通过
$ python3 -m pytest tests/unit/nucleus/Z-Spore/test_base_membrane.py
======================== 22 passed in 0.18s =========================
```

## 状态

✅ **已完全修复** - 2026-03-07

- 根本原因已找到并修复
- 所有错误目录已清理
- 所有相关测试通过
- 未来不会再出现此问题

## 相关链接

- 修复的代码: `nucleus/Z-Microkernel/gateways/base_membrane.py:382-420`
- 清理脚本: `bin/devtools/cleanup/remove_invalid_organ_directories.py`
- 测试文件: `tests/unit/nucleus/Z-Spore/test_base_membrane.py`
