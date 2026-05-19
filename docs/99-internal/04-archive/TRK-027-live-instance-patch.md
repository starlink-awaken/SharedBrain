---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# TRK-027: LiveInstancePatch Mechanism

**Date:** 2026-03-25
**Status:** ACTIVE
**Type:** Runtime Infrastructure
**Layer:** Z-Microkernel / Infrastructure
**Owner:** @Prime
**Related TRKs:** TRK-026 (HotReload)

---

## Summary

LiveInstancePatch (活体实例修补) 是在模块重载后，对系统中活跃实例的 `__class__` 指针进行原子化替换的机制。它作为 HotReload (TRK-026) 的后置步骤，确保运行时对象立即使用新的类定义，而无需重启进程或重建实例。

**核心职责：**
- 通过 `InstanceRegistry`（弱引用注册表）追踪所有活跃实例
- 使用 `InstanceSurgeon` 执行 `instance.__class__ = new_class` 指针交换
- 在修补前检查实例是否处于忙碌状态（`is_executing` 标志），避免并发冲突
- 提供 `verify_state_compatibility()` 启发式验证新旧类的状态兼容性
- 提供 `run_shadow_test()` 创建临时实例进行干跑测试

---

## Architecture

```
HotLoader.safe_reload() 重载模块
        │
        ▼
┌──────────────────────────────────┐
│     InstanceRegistry              │  ◄── 弱引用追踪所有活跃类实例
│  (instance_registry.py)           │      _registry: dict[class_name -> WeakSet]
│  get_instance_registry()           │      register(instance) / get_instances_by_class()
└──────────────┬───────────────────┘
               │ get_instances_by_class(class_name)
               ▼
┌──────────────────────────────────┐
│      InstanceSurgeon              │  ◄── TRK-027: 指针手术
│   (instance_surgeon.py)           │      apply_patch() → instance.__class__ = new_class
│                                    │      verify_state_compatibility()
└──────────────┬───────────────────┘      run_shadow_test()
               │ patch 成功
               ▼
    instance.__class__ 已指向新类定义
    实例方法/行为立即使用新实现
```

---

## Implementation

### 1. InstanceRegistry (`nucleus/Z-Microkernel/infrastructure/instance_registry.py`)

**文件路径：** `nucleus/Z-Microkernel/infrastructure/instance_registry.py`

**单例模式：** `__new__` 确保全局唯一实例。

**核心属性：**

| 属性 | 类型 | 说明 |
|------|------|------|
| `_registry` | `dict[str, WeakSet[Any]]` | 类名 → 活跃实例的弱引用集合 |

**核心方法：**

- `register(instance)` — 将实例注册到追踪列表（按类名索引）。使用 `WeakSet` 自动清理 GC 实例。
- `get_instances_by_class(class_name) -> list[Any]` — 获取指定类的所有活跃实例，供 `InstanceSurgeon` 遍历。
- `get_all_classes() -> set[str]` — 获取当前追踪的所有类名。

### 2. InstanceSurgeon (`nucleus/Z-Microkernel/infrastructure/instance_surgeon.py`)

**文件路径：** `nucleus/Z-Microkernel/infrastructure/instance_surgeon.py`

**核心方法：**

- `apply_patch(instance, new_class) -> bool` — 执行指针手术的核心方法：
  1. 检查 `is_executing` 标志，防止修补正在执行的实例
  2. 记录新旧类名
  3. 执行 `instance.__class__ = new_class`（Python 允许在运行时替换实例的类指针）
  4. 记录日志并返回成功/失败状态

- `verify_state_compatibility(instance, new_class) -> bool` — 启发式检查实例 `__dict__` 是否满足新类的需求。当前实现为演示逻辑（TDD 场景），实际生产环境会结合 `ast` 静态分析。

- `run_shadow_test(new_class, sample_instance) -> bool` — 创建新类的临时实例（`__new__`），可选复制样本实例状态，运行基础验证。

**安全约束：**

- `is_executing` 标志检查 — 避免在实例执行关键操作时进行修补，防止状态不一致
- 弱引用注册 — `InstanceRegistry` 使用 `WeakSet`，实例被 GC 时自动注销，不阻止垃圾回收

### 3. 与 HotReload 的集成

在 `HotLoader.safe_reload()` 的流程中（`hot_loader.py:128-154`）：

```python
# 遍历模块中定义的所有类
for name, obj in inspect.getmembers(reloaded_module, inspect.isclass):
    instances = registry.get_instances_by_class(name)
    for instance in instances:
        if surgeon.apply_patch(instance, obj):
            self._patch_counts[module_name] += 1
```

---

## Usage

```python
from nucleus.Z_Microkernel.infrastructure.instance_registry import (
    get_instance_registry,
)
from nucleus.Z_Microkernel.infrastructure.instance_surgeon import InstanceSurgeon

# 注册实例
registry = get_instance_registry()
registry.register(my_instance)

# 获取活跃实例
instances = registry.get_instances_by_class("MyClass")

# 执行指针修补
surgeon = InstanceSurgeon()
for inst in instances:
    surgeon.apply_patch(inst, NewClassDefinition)

# 验证兼容性
compatible = surgeon.verify_state_compatibility(inst, NewClassDefinition)

# 影子测试
ok = surgeon.run_shadow_test(NewClassDefinition, sample_instance=inst)
```

---

## Related

| TRK | 标题 | 关系 |
|-----|------|------|
| TRK-026 | HotReload | LiveInstancePatch 作为其重载后置步骤，在 `safe_reload()` 中自动触发 |
| InstanceRegistry | 弱引用追踪 | InstanceSurgeon 依赖其定位活跃实例 |
| HotLoader | _patch_counts | 记录每个模块的实例修补次数 |
| EventBus | MODULE_RELOADED | HotReload 在修补后广播，通知其他组件 |
