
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


# 架构债务追踪

**创建日期**: 2025-03-13
**版本**: 2.4.0-beta

---

## 摘要

本文档追踪 SharedBrain B-OS 项目中发现的所有架构债务，包括优先级、状态和修复计划。

---

## 债务列表

### DEBT-001: Z-Microkernel 反向导入 organs 模块

| 属性 | 值 |
|------|-----|
| **严重程度** | ~~严重~~ 已接受 |
| **状态** | ✅ 已解决 |
| **位置** | `nucleus/Z-Spore/init/base_membrane.py:42-52` |
| **描述** | `_load_coordinator_class()` 直接导入 `organs.D_Execution.organs.execution_coordinator` |

**结论**: 根据 ADR-008，这是 ARCH-02 compliant 的边界穿越模式，已被项目团队接受。

---

### DEBT-003: sys.path 污染

| 属性 | 值 |
|------|-----|
| **严重程度** | ~~高~~ 已修复 |
| **状态** | ✅ 已解决 |
| **位置** | `nucleus/Z-Spore/init/base_membrane.py` (已移除) |
| **描述** | 核心模块中修改 `sys.path`，导致不可预测的导入行为 |

**修复方案**:
- 使用标准导入替代 sys.path 操纵
- 使用 `pip install -e .` 进行可编辑安装

**修复记录**: 2025-03-13 移除 base_membrane.py 中的 sys.path.insert 调用

---

### DEBT-006: 重复的 SQLite 连接模式

| 属性 | 值 |
|------|-----|
| **严重程度** | 中 |
| **状态** | ✅ 已解决 |
| **位置** | 12+ 个文件 |
| **描述** | 每个模块都实现了相似的 SQLite 连接逻辑 |

**现状**: 所有文件已使用 `managed_connection` 统一包装连接，确保一致的 commit/rollback/close 语义。

**工具类**: `nucleus/Z-Microkernel/utilities/sqlite_utils.py`
- `create_connection()` - 创建连接
- `managed_connection()` - 包装连接（已被广泛使用）
- `ConnectionContext` - 上下文管理器

---

### DEBT-008: BaseMembrane 职责过多

| 属性 | 值 |
|------|-----|
| **严重程度** | 高 |
| **状态** | 🔴 待规划 |
| **位置** | `nucleus/Z-Spore/init/base_membrane.py` |
| **描述** | `BaseMembrane` 类承担过多职责（800+ 行） |

**职责列表**:
1. 生命周期管理
2. 元数据加载
3. 注册客户端
4. 膜验证
5. 代谢计费
6. 安全沙盒
7. 审计日志

**修复方案**:
- 将 `BaseMembrane` 作为接口
- 各职责通过组合而非继承实现

---

### DEBT-011: 异常静默处理

| 属性 | 值 |
|------|-----|
| **严重程度** | 高 |
| **状态** | ✅ 已修复 |
| **位置** | `nucleus/Z-Spore/init/base_membrane.py` |
| **描述** | 安全相关错误被静默处理 |

**修复内容**:
- 使用特定异常类型替代 `Exception`
- 添加适当的日志记录
- 移除 `BOS_DEBUG` 条件日志

- 添加 `# DEBT-011-fix` 注释标记

---

## 修复优先级

| 优先级 | 债务ID | 预计工作量 | 影响 |
|--------|--------|------------|------|
| P0 | DEBT-003 | 2 周 | 导入系统稳定性 |
| P1 | DEBT-011 | 1 周 | 安全性 |
| P2 | DEBT-006 | 2 周 | 代码重复 |
| P3 | DEBT-008 | 4 周 | 可维护性 |

---

## 修复进度

- [x] DEBT-001: 已确认为 ARCH-02 compliant
- [x] DEBT-003: 已修复
- [x] DEBT-006: SQLite 连接模式已统一
- [ ] DEBT-008: BaseMembrane 职责
- [x] DEBT-011: 已修复

---

**下次更新**: 修复任一债务后
