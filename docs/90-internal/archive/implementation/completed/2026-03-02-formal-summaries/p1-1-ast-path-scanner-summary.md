---
Authority: docs/AGENTS.md
---

---
Owner: '@Unassigned'
---

---
Version: 1.0.0
---

---
Status: ACTIVE
---

---
Type: Unknown
---

---
{}
---

---
Owner: '@Unassigned'
---

---
Version: 1.0.0
---

---
Type: Markdown
Status: Active
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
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

---

## 实施内容

### 1. 创建 AST 路径扫描工具

**文件**: `bin/devtools/scan_hardcoded_paths.py`

**功能**:
- 使用 Python AST 分析而非正则表达式，避免误报
- 支持三种输出格式：text, json, markdown
- 自动排除测试文件、虚拟环境等
- 按严重程度分类：error, warning, info
- 支持递归扫描目录

**核心特性**:
```python
class HardcodedPathScanner(ast.NodeVisitor):
    # 检测以下路径模式:
    # - Unix 绝对路径 (/Users/, /home/, /Volumes/, /tmp/, /var/)
    # - Windows 绝对路径 (C:\, D:\)
    # - 相对路径 (./, ../, subdir/)
    # - 排除 URLs, file:// 协议, __pycache__ 等
```

**使用方法**:
```bash
# 扫描 nucleus 目录
python3 bin/devtools/scan_hardcoded_paths.py nucleus/

# 生成 JSON 报告
python3 bin/devtools/scan_hardcoded_paths.py nucleus/ --format json --output report.json

# 生成 Markdown 报告
python3 bin/devtools/scan_hardcoded_paths.py nucleus/ --format markdown --output report.md

# 预提交 hook 模式
python3 bin/devtools/scan_hardcoded_paths.py nucleus/ --fail-on-issues --min-severity error
```

### 2. 扫描结果

**初始扫描结果**:
- 总问题数: 271
  - Error 级别: 13
  - Warning 级别: 258
  - Info 级别: 0

**Error 级别问题列表**:

| 文件 | 行号 | 硬编码路径 | 严重性 |
|------|------|-----------|--------|
| archetype_distiller.py | 24 | `/Volumes/Model/Workspace/SharedBrain` | 高 |
| env_resolver.py | 30 | `/Volumes/Model/Workspace/SharedBrain` | 高 |
| compute_harvester.py | 24 | `/Users/xiamingxing/Library/Mobile Documents/com~apple~CloudDocs/SharedConf/CC_Switch/cc-switch.db` | 高 |
| compute_harvester.py | 25 | `/Users/xiamingxing/.antigravity_tools/accounts.json` | 高 |
| leviathan_dashboard.py | 8 | `/Volumes/Model/Workspace/SharedBrain` | 高 |
| primordial_toolkit.py | 33 | `/Volumes/Model/Workspace/SharedBrain` | 高 |
| mutation_validator.py | 23 | `/Volumes/Model/Workspace/SharedBrain` | 高 |

**注意**: Z-Microkernel 目录下的文件都是符号链接，指向 Z-Spore/engine 下的对应文件。

### 3. 修复内容

#### 3.1 修复 `env_resolver.py`

**修改前**:
```python
def _load_config(self):
    # 唯一的硬编码：寻找根目录
    self.root = Path(os.environ.get("BOS_ROOT", "/Volumes/Model/Workspace/SharedBrain"))
```

**修改后**:
```python
def _load_config(self):
    # 读取根目录环境变量（不允许硬编码默认值，符合软编码公理）
    bos_root = os.environ.get("BOS_ROOT")
    if not bos_root:
        raise ValueError(
            "BOS_ROOT environment variable is not set. "
            "Please set it to the SharedBrain root directory path, e.g.:\n"
            "  export BOS_ROOT=/path/to/SharedBrain\n"
            "  or in Python: os.environ['BOS_ROOT'] = '/path/to/SharedBrain'"
        )
    self.root = Path(bos_root)
```

**影响**:
- ✅ 移除硬编码默认值
- ✅ 如果环境变量未设置，抛出清晰的错误消息
- ✅ 符合软编码公理 (R0-ACT-SYS-AX01-07)

#### 3.2 修复 `archetype_distiller.py`

**修改前**:
```python
import os
import re
from pathlib import Path

import yaml


class ArchetypeDistiller:
    def __init__(self, root_dir=None):
        self.root = Path(root_dir or os.environ.get("BOS_ROOT", "/Volumes/Model/Workspace/SharedBrain"))
```

**修改后**:
```python
import os
import re
from pathlib import Path

import yaml

from .env_resolver import Config


class ArchetypeDistiller:
    def __init__(self, root_dir=None):
        if root_dir:
            self.root = Path(root_dir)
        else:
            self.root = Config.get_root()
```

**影响**:
- ✅ 使用 EnvResolver 单例获取根目录
- ✅ 移除硬编码默认值
- ✅ 保持向后兼容（仍支持显式传入 root_dir）

#### 3.3 修复 `leviathan_dashboard.py`

**修改前**:
```python
class LeviathanDashboard:
    def __init__(self, root_dir='/Volumes/Model/Workspace/SharedBrain'):
        self.root = Path(root_dir)
```

**修改后**:
```python
from .env_resolver import Config


class LeviathanDashboard:
    def __init__(self, root_dir=None):
        self.root = Path(root_dir) if root_dir else Config.get_root()
```

**影响**:
- ✅ 使用 EnvResolver 单例
- ✅ 移除硬编码默认值

#### 3.4 修复 `primordial_toolkit.py`

**修改前**:
```python
class PrimordialSoil:
    def __init__(self, root_dir=None):
        self.root = Path(root_dir or os.environ.get("BOS_ROOT", "/Volumes/Model/Workspace/SharedBrain"))
```

**修改后**:
```python
from .env_resolver import Config


class PrimordialSoil:
    def __init__(self, root_dir=None):
        self.root = Path(root_dir) if root_dir else Config.get_root()
```

**影响**:
- ✅ 使用 EnvResolver 单例
- ✅ 移除硬编码默认值

#### 3.5 修复 `mutation_validator.py`

**修改前**:
```python
class MutationValidator:
    def __init__(self, root_dir=None):
        self.root = Path(root_dir or os.environ.get("BOS_ROOT", "/Volumes/Model/Workspace/SharedBrain"))
```

**修改后**:
```python
from .env_resolver import Config


class MutationValidator:
    def __init__(self, root_dir=None):
        self.root = Path(root_dir) if root_dir else Config.get_root()
```

**影响**:
- ✅ 使用 EnvResolver 单例
- ✅ 移除硬编码默认值

#### 3.6 修复 `compute_harvester.py`

**修改前**:
```python
class ComputeHarvester:
    def __init__(self, cognitive_db="nucleus/Z-Microkernel/data/cognitive.db"):
        self.cognitive_db = cognitive_db
        self.cc_switch_db = "/Users/xiamingxing/Library/Mobile Documents/com~apple~CloudDocs/SharedConf/CC_Switch/cc-switch.db"
        self.antigravity_cfg = "/Users/xiamingxing/.antigravity_tools/accounts.json"
```

**修改后**:
```python
class ComputeHarvester:
    def __init__(self, cognitive_db="nucleus/Z-Microkernel/data/cognitive.db"):
        self.cognitive_db = cognitive_db
        self.cc_switch_db = os.environ.get("CC_SWITCH_DB", "")
        self.antigravity_cfg = os.environ.get("ANTIGRAVITY_CFG", "")
```

**影响**:
- ✅ 使用环境变量配置外部工具路径
- ✅ 如果未设置环境变量，返回空字符串，后续检查会跳过
- ✅ 符合软编码公理

### 4. 修复后扫描结果

**最终扫描结果**:
- 总问题数: 258
  - Error 级别: 0 ✅
  - Warning 级别: 258 (合理的相对路径)
  - Info 级别: 0

**Warning 级别问题分析**:
这些警告都是合理的相对路径，主要用于：
- 符号链接配置 (bootstrap.py)
- 相对路径引用 (用于模块导入和资源定位)

这些不需要修复，因为它们是合法的相对路径使用。

---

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

---

## 后续步骤

### 环境变量设置建议

用户需要设置以下环境变量：

```bash
# 必需的根目录
export BOS_ROOT=/path/to/SharedBrain

# 可选的外部工具路径
export CC_SWITCH_DB=/path/to/cc-switch.db
export ANTIGRAVITY_CFG=/path/to/.antigravity_tools/accounts.json
```

### 预提交 Hook

可以添加以下预提交 hook 以防止新的硬编码路径：

```bash
#!/bin/bash
# .git/hooks/pre-commit

echo "🔍 Scanning for hardcoded paths..."
python3 bin/devtools/scan_hardcoded_paths.py nucleus/ --fail-on-issues --min-severity error

if [ $? -ne 0 ]; then
    echo "❌ Hardcoded paths found. Please fix them before committing."
    exit 1
fi
```

---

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

---

## 下一个任务

**P1.2**: 改进 base_membrane.py 的沙盒状态管理

**问题描述**:
- 当前使用全局变量 `_sandbox_active`
- 违反了无状态设计原则
- 可能导致并发问题

**计划**:
1. 将全局状态改为实例变量
2. 更新所有相关调用
3. 添加测试验证

---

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
