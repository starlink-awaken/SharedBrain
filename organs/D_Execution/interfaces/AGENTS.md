---
Type: LeafNavigator
Layer: L3
Domain: organs
Module: D-Execution
Owner: '@Prime'
Created: '2026-03-09'
Status: ACTIVE
Updated: 2026-04-30
---

# D-Execution Interfaces

> Interface contracts for CLI adapters in the Meta-Swarm Protocol.

## Overview

This module defines the interface contracts for external CLI agent adapters (e.g., Claude Code, Copilot).

## Interfaces

| Interface | Purpose |
|-----------|---------|
| `ICliAdapter` | Abstract base for CLI agent adapters |

## Usage

```python
from organs.D_Execution.interfaces import ICliAdapter

class ClaudeCodeAdapter(ICliAdapter):
    ...
```

## Constraints

- All adapters MUST implement `ICliAdapter`
- Adapters should inherit from `BaseMembrane` for membrane compliance
- Cross-domain calls via BOS-URI

## 🗺️ 位置与职责

> `organs/D-Execution/interfaces/` 是 D-Execution 域的接口定义目录，提供 CLI 适配器的抽象接口层。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `interfaces/` | CLI 适配器接口定义 | 定义新的外部 Agent 接口契约 |
| `organs/engine/` | 执行引擎核心 | 修改任务调度、Agent 生命周期 |
| `organs/adapters/` | 外部适配器实现 | 实现具体的 CLI 适配器 |

## ✍️ 操作规范

### 接口定义约定

- 所有接口必须继承自 `ICliAdapter`
- 接口方法使用 snake_case 命名
- 必须定义类型注解和文档字符串
- 遵循 membrane 模式实现

## 🔗 依赖关系

- **依赖于**: `nucleus/` (核心协议), `organs/D-Execution/` (执行域)
- **被依赖于**: `organs/D-Gateway/` (网关集成), `bin/` (CLI 入口)
- **对外接口**: `ICliAdapter` 抽象基类

## ✅ 验证与测试

```bash
# 运行 D-Execution 相关测试
python3 -m pytest tests/unit/organs/D-Execution/ -q --override-ini="addopts=" --timeout=60
```

## 📚 文档位置

- D-Execution 域总览: `organs/D-Execution/README.md`
- 执行引擎文档: `organs/D-Execution/organs/engine/`
- 适配器实现: `organs/D-Execution/organs/adapters/`

## 🔄 如何更新本文件

新增接口时同步更新**接口表**和**路由表**；更新 `Updated:` 字段（`YYYY-MM-DD`）。
