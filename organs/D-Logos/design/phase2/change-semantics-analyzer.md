---
Type: Design Document
Status: IMPLEMENTED
Version: 1.0.0
Layer: D-Logos
Component: ChangeSemantics
Owner: '@Prime'
Constraint: '[!!] GOVERNANCE'
Summary: 'Change semantics analyzer design for D-Logos phase 2'
Tags:
- change-semantics
- design
- d-logos
Authority: organs/D-Logos/AGENTS.md
---

# 变更语义分析器设计

**版本**: 1.0.0
**状态**: 已实现
**作者**: @Kiro
**日期**: 2026-03-05

---

## 概述

变更语义分析器（Change Semantics Analyzer）分析代码变更的语义，而非仅文本差异。

## 核心原理

```
Code Before → AST Before ──┐
                            ├──→ AST Diff → Semantic Analysis → Change Semantics
Code After  → AST After  ──┘
```

## 分析层次

### Level 1: 文本差异
- 行级 diff
- 字符级 diff
- 简单的添加/删除/修改

### Level 2: 语法差异
- AST 节点对比
- 语法结构识别
- 类型变化检测

### Level 3: 语义差异
- 行为变化推断
- 影响范围分析
- 兼容性评估

## 变更类型分类

### API 变更

| 类型 | 说明 | 示例 |
|------|------|------|
| **API_ADD** | 新增 API | `def new_function():` |
| **API_REMOVE** | 删除 API | 删除函数/类 |
| **API_RENAME** | 重命名 API | `foo()` → `bar()` |
| **API_SIGNATURE_CHANGE** | 签名变更 | 参数增删改 |
| **API_DEPRECATED** | 标记废弃 | `@deprecated` |

### 参数变更

| 类型 | 说明 | 示例 |
|------|------|------|
| **PARAM_ADD** | 新增参数 | `def f(x, new=0):` |
| **PARAM_REMOVE** | 删除参数 | `def f(x):` → `def f():` |
| **PARAM_RENAME** | 重命名参数 | `def f(x):` → `def f(y):` |
| **PARAM_TYPE_CHANGE** | 类型变更 | `x: int` → `x: str` |
| **PARAM_DEFAULT_CHANGE** | 默认值变更 | `x=0` → `x=1` |

### 行为变更

| 类型 | 说明 | 检测方式 |
|------|------|---------|
| **RETURN_TYPE_CHANGE** | 返回值类型变更 | 类型注解对比 |
| **EXCEPTION_CHANGE** | 异常类型变更 | try/except 分析 |
| **CONTROL_FLOW_CHANGE** | 控制流变更 | AST 控制流节点对比 |
| **DATA_FLOW_CHANGE** | 数据流变更 | 变量使用分析 |

## 影响级别评估

### 评估维度

| 维度 | 说明 | 权重 |
|------|------|------|
| **Breaking** | 破坏性 | 0.4 |
| **Scope** | 影响范围 | 0.3 |
| **Usage** | 使用频率 | 0.2 |
| **Risk** | 风险等级 | 0.1 |

### 级别定义

| 级别 | 分数范围 | 说明 |
|------|---------|------|
| **BREAKING** | 0.8-1.0 | 破坏性变更，必须更新文档 |
| **MAJOR** | 0.5-0.8 | 重大变更，应该更新文档 |
| **MINOR** | 0.2-0.5 | 次要变更，可以更新文档 |
| **PATCH** | 0.0-0.2 | 补丁变更，可能无需更新 |

## 使用示例

```python
from organs.D_Logos.organs import ChangeSemanticsAnalyzer

analyzer = ChangeSemanticsAnalyzer()

# 分析变更
semantics = analyzer.analyze(
    before_code=old_content,
    after_code=new_content,
    file_path="module.py"
)

print(f"变更类型: {semantics.change_type}")
print(f"影响级别: {semantics.impact_level}")
print(f"置信度: {semantics.confidence}")

# 详细信息
for change in semantics.changes:
    print(f"  - {change.type}: {change.description}")
    print(f"    位置: {change.location}")
    print(f"    建议: {change.suggestion}")
```

---

**[@Kiro 签名]**
Version: 1.0.0
Status: IMPLEMENTED
