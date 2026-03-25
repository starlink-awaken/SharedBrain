# Z-Microkernel 核心模块架构与技术债务审计报告

**审计范围:** `nucleus/Z-Microkernel` 核心模块
**审计日期:** 2026-03-25
**审计人:** Code Reviewer (Worker-1)

---

## 执行摘要

本次审计覆盖 8 个核心模块文件，涵盖事件总线、事件路由、沙盒膜、实例注册、能力目录、文件系统监控、热加载器和 URI 路由。整体代码质量较好，架构设计清晰，但存在若干需要关注的技术债务。

| 模块 | 文件 | 质量评级 |
|------|------|----------|
| EventBus | `organs/event_bus.py` | B+ (有中等风险) |
| EventRouter | `organs/event_router.py` | A- |
| BaseMembrane | `Z-Spore/init/base_membrane.py` | B+ (有中等风险) |
| InstanceRegistry | `infrastructure/instance_registry.py` | B |
| DomainCapabilityCatalog | `organs/domain_capability_catalog.py` | B |
| FSWatcher | `infrastructure/fs_watcher.py` | B+ |
| HotLoader | `infrastructure/hot_loader.py` | A- |
| URIRouter | `mesh/routing/uri_router.py` | B- |

---

## 一、技术债务（按严重程度分类）

### CRITICAL（必须修复）

#### 1. [CRITICAL] 无界队列 — 内存耗尽风险 ✅ FIXED: 2026-03-25
- **文件:** `organs/event_bus.py:179`
- **问题:** `asyncio.Queue()` 无大小限制，事件爆发时可能导致内存耗尽
- **影响:** 拒绝服务（DoS）风险
- **修复:** `asyncio.Queue(maxsize=1000)` 或根据业务需求设定合理上限

---

### HIGH（应该修复）

#### 2. [HIGH] 日志格式混用 — f-string 与 %-formatting 不一致 ✅ FIXED: 2026-03-25
- **文件:** `mesh/routing/uri_router.py:213`
- **问题:** 混用了 f-string 和 % formatting
  ```python
  # ❌ 第213行: f-string 中使用 % 格式化
  _log.warning(f"⚠️ [URIRouter] Failed to auto-register organs: {e}")
  ```
- **修复:** 统一使用结构化日志或一致的风格
  ```python
  _log.warning("[URIRouter] Failed to auto-register organs: %s", e)
  ```

#### 3. [HIGH] BaseMembrane 多处混用 f-string 与 % logging ✅ FIXED: 2026-03-25
- **文件:** `Z-Spore/init/base_membrane.py:246, 390, 497`
- **问题:** 多处日志语句混用格式：
  ```python
  # 第246行
  _log.info("🛑 [Membrane Sandbox] 非法调用拦截: {detail}")
  # 第390行
  _log.info("✅ [BaseMembrane] Membrane system initialized with {len(spec_paths or [])} specs")
  # 第497行
  _log.info("✅ [BaseMembrane] Added column {column_name} to table {table_name}")
  ```
  以上三处意图使用 f-string 但语法错误（`{detail}` 等变量未用 f-string 前缀），会被作为字面字符串输出
- **修复:** 统一使用 `logger.info("message: %s", value)` 风格，或统一使用 f-string（推荐后者，但需全量检查）

#### 4. [HIGH] EventBus 单例双重实现混乱 ✅ FIXED: 2026-03-25
- **文件:** `organs/event_bus.py:391-406`
- **问题:** 同时存在两种单例实现方式：
  1. `EventBus.__new__` 类级单例（171-184行）
  2. `get_event_bus()` 模块级单例（391-396行）
  两种机制并存导致理解困难，且全局 `_event_bus` 变量与类 `_instance` 字段需要手动同步（reset 时需要两处重置）
- **修复:** 保留一种机制（推荐 `__new__` 单例），`get_event_bus()` 直接返回 `EventBus()` 即可

#### 5. [HIGH] EventRouter 单例同样双重实现 ✅ FIXED: 2026-03-25
- **文件:** `organs/event_router.py:87-94` + `351-359`
- **问题:** 与 EventBus 相同的双重单例问题
- **修复:** 同上，统一到单一机制

#### 6. [HIGH] Class-level mutable default — 潜在共享状态 ✅ FIXED: 2026-03-25
- **文件:** `infrastructure/instance_registry.py:30`
- **问题:**
  ```python
  class HotLoader:
      _generations: dict[str, int] = {}  # 类属性，共享可变状态！
  ```
  类属性 `_generations` 在类级别定义，但 `safe_reload` 方法中直接修改 `self._generations`：
  ```python
  self._generations[module_name] = ...  # 实际修改的是类属性
  ```
  这在小概率场景下可能导致继承子类意外共享状态。
- **修复:** 移至 `__init__` 作为实例属性，或显式使用 `cls._generations`

---

### MEDIUM（建议修复）

#### 7. [MEDIUM] 未使用的导入
- **文件:** `infrastructure/fs_watcher.py:17`
- **问题:** `from typing import Any` 导入了但未直接使用（仅用 `loader: Any` 类型标注，当前文件未用）
- **修复:** 如果 FSWatcher 不需要泛型注解，移除该导入

#### 8. [MEDIUM] DomainCapabilityCatalog 重复创建连接
- **文件:** `organs/domain_capability_catalog.py`
- **问题:** 每次数据库操作都创建新连接（`sqlite3.connect(self.db_path, timeout=30)`），然后通过 `managed_connection` 上下文管理器。频繁创建连接有性能开销。
- **当前代码模式:**
  ```python
  with self._lock, managed_connection(sqlite3.connect(...)) as conn:
      ...
  ```
- **修复:** 考虑维护一个长期连接，仅在事务间复用；或使用连接池

#### 9. [MEDIUM] URIRouter._auto_register_execution_organs 吞掉 ImportError
- **文件:** `mesh/routing/uri_router.py:212-213`
- **问题:** 整个自动注册流程的 `ImportError` 被静默捕获，调用者无法感知哪些注册失败
- **影响:** 静默失败导致路由缺失，难以排查
- **修复:** 至少用 `warning` 级别日志记录具体哪个模块导入失败

#### 10. [MEDIUM] BaseMembrane._ensure_data_directory 异常处理过宽
- **文件:** `Z-Spore/init/base_membrane.py:486-489`
- **问题:**
  ```python
  except OSError as e:
      _log.debug(...)  # 静默失败
  ```
  目录创建失败时仅 debug 级别日志，如果后续操作依赖该目录会导致隐晦错误
- **修复:** 提升到 warning 或 info 级别

#### 11. [MEDIUM] EventRouter._load_dlq_from_disk 未在 `__init__` 调用
- **文件:** `organs/event_router.py:276-305`
- **问题:** `_load_dlq_from_disk()` 方法存在但未在初始化时调用，重启后 DLQ 数据无法自动恢复
- **修复:** 在 `__init__` 末尾调用 `self._load_dlq_from_disk()`

#### 12. [MEDIUM] URIRouter._auto_register_execution_organs 中硬编码模块路径
- **文件:** `mesh/routing/uri_router.py:154-209`
- **问题:** 硬编码了 `organs.D_Execution.organs.execution_coordinator` 等多个模块路径。如果模块重构改名，路由注册会静默失败。
- **修复:** 使用插件发现机制或从配置读取路径

#### 13. [MEDIUM] URI Router 缺少 `__slots__` 优化
- **文件:** `mesh/routing/uri_router.py:94`
- **问题:** `URIRouter` 无 `__slots__`，实例属性较多时会有额外内存开销
- **修复:** 考虑添加 `__slots__ = (...)` 减少内存占用

---

### LOW（可选修复）

#### 14. [LOW] DomainCapabilityCatalog.get_statistics 调用了 N+1 次 fetchone
- **文件:** `organs/domain_capability_catalog.py:393-404`
- **问题:** 单次 `get_statistics` 调用了 4 次独立的 `fetchone()` 查询
- **修复:** 合并为单次查询

#### 15. [LOW] FSWatcher 路径到模块名映射使用硬编码启发式
- **文件:** `infrastructure/fs_watcher.py:96-97`
- **问题:**
  ```python
  if "test_pkg" in p.parts: return "test_pkg.dynamic_mod"
  if "rollback_pkg" in p.parts: return "rollback_pkg.stable_mod"
  ```
  硬编码测试路径，通用性差
- **修复:** 基于项目结构配置或 sys.path 动态推断

#### 16. [LOW] HotLoader._generations 类属性访问风格不统一
- **文件:** `infrastructure/hot_loader.py:30,96,110,117-118`
- **问题:** 第30行声明为类属性 `_generations`，但第96行用 `self._generations` 访问（Python 实际解析为类属性）
- **修复:** 统一使用 `cls._generations` 或改为实例属性

#### 17. [LOW] EventBus 缺少 max queue size 配置
- **文件:** `organs/event_bus.py:179`
- **问题:** `asyncio.Queue()` 硬编码，无可配置性
- **修复:** 从配置或环境变量读取队列大小上限

---

## 二、文档债务

### 18. [MEDIUM] URIRouter 部分方法缺少返回值文档
- **文件:** `mesh/routing/uri_router.py`
- **问题:** `register()`, `unregister()`, `list_routes()`, `_setup_metrics()` 无 docstring
- **修复:** 补充 Google style docstring

### 19. [LOW] BaseMembrane._safe_add_column 缺少参数说明
- **文件:** `Z-Spore/init/base_membrane.py:491-496`
- **问题:** 参数 `conn`, `table_name`, `column_name`, `column_def` 无说明
- **修复:** 补充 Args 块

### 20. [LOW] EventRouter._create_router_handler 缺少 docstring
- **文件:** `organs/event_router.py:143-166`
- **问题:** 内部方法无文档
- **修复:** 补充说明其创建带错误处理的路由处理器的职责

---

## 三、正面观察（值得肯定的模式）

1. **hot_loader.py** — 完整的 AST 语法验证、原子性回滚机制、MODULE_RELOADED 事件广播、清晰的文档结构
2. **event_bus.py** — 通配符订阅、优雅降级（处理器异常不阻断其他处理器）、生命周期管理器
3. **event_router.py** — DLQ 持久化、统计收集、enable/disable 动态控制
4. **base_membrane.py** — ADR-010 分解（mixin 模式避免 God Class）、DEBT-xxx 注释追踪债务、MembraneValidator 不可旁路设计
5. **domain_capability_catalog.py** — FTS5 全文索引、扩展的心跳机制、完善的索引策略
6. **uri_router.py** — LRU 缓存、指标收集、fallback 类优雅降级（不依赖未实现的模块）
7. **instance_registry.py** — 使用 `weakref.WeakSet` 避免内存泄漏
8. **fs_watcher.py** — asyncio 异步循环、超时取消处理

---

## 四、修复优先级建议

### 立即修复（当前 sprint）
1. [CRITICAL] EventBus 无界队列 → 设置 `maxsize`
2. [HIGH] BaseMembrane f-string 语法错误修复（3处）
3. [HIGH] EventBus/EventRouter 双重单例统一

### 下一 sprint
4. [HIGH] URIRouter 日志格式混用
5. [HIGH] HotLoader 类属性共享状态
6. [MEDIUM] EventRouter DLQ 启动加载
7. [MEDIUM] URIRouter 静默 ImportError 处理

### 后续迭代
8. [MEDIUM] DomainCapabilityCatalog 连接复用优化
9. [MEDIUM] URIRouter 硬编码路径外置
10. [LOW] FSWatcher 路径映射通用化

---

## 五、总体评估

**架构完整性:** B+ — 核心组件设计合理，职责划分清晰，但单例模式实现不统一是较大隐患
**代码质量:** B — 整体风格一致，类型提示覆盖率高，主要问题是日志格式混用
**安全性:** B — BaseMembrane 的沙盒和审计设计完善，但存在静默失败的边缘情况
**可维护性:** B — 命名清晰，结构良好，测试覆盖率待评估

**综合评级: B+**

主要风险点集中在无界队列和单例双重实现上，建议优先处理 CRITICAL 和 HIGH 项目。
