---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# TRK-026: HotReload Mechanism

**Date:** 2026-03-25
**Status:** ACTIVE
**Type:** Runtime Infrastructure
**Layer:** Z-Microkernel / Infrastructure
**Owner:** @Prime
**Related TRKs:** TRK-027 (LiveInstancePatch), TRK-032 (SovereignShield)

---

## Summary

HotReload (热加载器) 是在运行时安全地重新加载 Python 模块的原子化机制。它通过 `FSWatcher` 监听文件系统变化，在检测到变更后执行模块重载，同时在重新加载前进行语法验证和安全审计（TRK-032），并在加载失败时自动回滚。

**核心职责：**
- 在模块重载前使用 `ast.parse()` 验证语法正确性
- 调用 SovereignShield (TRK-032) 进行代码完整性审计
- 原子化替换 `sys.modules` 中的模块对象
- 触发 TRK-027 `InstanceSurgeon` 对活跃实例进行活体修补
- 发布 `EventType.MODULE_RELOADED` 事件广播版本变更
- 失败时回滚至旧的模块引用

---

## Architecture

```
File System (.py files)
        │
        ▼
┌─────────────────────┐
│     FSWatcher        │  ◄── TRK-026: 轮询监控文件修改时间 (mtime)
│  (fs_watcher.py)     │      interval=1.0s, 仅监听 .py 文件
└─────────┬───────────┘
          │ 检测到变化
          ▼
┌─────────────────────┐
│     HotLoader        │  ◄── TRK-026: 核心重载器
│  (hot_loader.py)    │      1. validate_source() — ast语法 + TRK-032审计
└─────────┬───────────┘      2. importlib.reload() — 原子替换
          │                     │
          │              ┌──────┴──────────────┐
          │              │ 成功                 │ 失败
          ▼              ▼                      ▼
┌──────────────────┐  ┌──────────────────┐  ┌─────────────────────┐
│ InstanceSurgeon  │  │ EventBus广播      │  │ 回滚 sys.modules    │
│ (TRK-027)        │  │ MODULE_RELOADED   │  │ 到旧模块引用         │
│ 活体修补活跃实例   │  │ + generation++     │  │ 静默返回 None        │
└──────────────────┘  └──────────────────┘  └─────────────────────┘
```

---

## Implementation

### 1. HotLoader (`nucleus/Z-Microkernel/infrastructure/hot_loader.py`)

**文件路径：** `nucleus/Z-Microkernel/infrastructure/hot_loader.py`

**关键类属性（In-Memory Registry）：**

| 属性 | 类型 | 说明 |
|------|------|------|
| `_generations` | `dict[str, int]` | 每个模块的代际版本计数器 |
| `_patch_counts` | `dict[str, int]` | 每个模块的实例修补次数 |
| `_security_violations` | `dict[str, int]` | 每个模块的安全违规计数 |

**核心方法：**

- `validate_source(code: str) -> bool` — 使用 `ast.parse()` 验证语法，并调用 `SovereignShield.verify_code_integrity()` 进行安全审计（TRK-032）。SovereignShield 不可用时默认拒绝（Secure by Default）。

- `safe_reload(module_name: str) -> Any | None` — 安全重载入口：
  1. 若模块未加载则首次导入
  2. 备份旧模块引用
  3. 读取源码并验证语法 + 安全审计
  4. 调用 `importlib.reload()` 原子替换
  5. 触发 TRK-027 `InstanceSurgeon` 修补活跃实例
  6. 递增 `generation`，广播 `MODULE_RELOADED` 事件
  7. 失败时回滚 `sys.modules` 中的旧引用

### 2. FSWatcher (`nucleus/Z-Microkernel/infrastructure/fs_watcher.py`)

**文件路径：** `nucleus/Z-Microkernel/infrastructure/fs_watcher.py`

- `__init__(path: str, loader: Any, interval: float = 1.0)` — 初始化监听路径、加载器和轮询间隔
- `start() / stop()` — 启动/停止异步监听任务
- `_watch_loop()` — `asyncio` 轮询循环，检测到变更后调用 `loader.safe_reload()`
- `_scan() -> list[str]` — 遍历目录（`os.walk`），比较 `mtime` 检测文件变化
- `_path_to_module(file_path: str) -> str | None` — 将物理路径映射为 Python 模块名

**轮询策略：** 通过比较文件修改时间（`os.path.getmtime`）检测变更，非事件驱动（避免 inotify 依赖）。

---

## Usage

```python
from nucleus.Z_Microkernel.infrastructure.hot_loader import HotLoader
from nucleus.Z_Microkernel.infrastructure.fs_watcher import FSWatcher

# 手动触发重载
loader = HotLoader()
reloaded = await loader.safe_reload("organs.D_Memory.fact_graph")

# 查询代际信息
gen = HotLoader.get_generation("organs.D_Memory.fact_graph")
patch_count = HotLoader.get_patch_counts()
violations = HotLoader.get_security_violations()

# 自动监听（开发模式）
watcher = FSWatcher(path="organs/", loader=loader, interval=1.0)
watcher.start()
# ... 开发修改文件后自动热重载 ...
watcher.stop()
```

---

## Related

| TRK | 标题 | 关系 |
|-----|------|------|
| TRK-027 | LiveInstancePatch | 依赖 HotLoader 在重载后修补活跃实例的 `__class__` 指针 |
| TRK-032 | SovereignShield | HotLoader.validate_source() 依赖其进行代码安全审计 |
| EventBus | MODULE_RELOADED | HotLoader 广播模块重载事件，供其他组件响应 |
| InstanceRegistry | 弱引用追踪 | InstanceSurgeon 通过其查找活跃实例以执行修补 |
