---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# Architecture Debt Ledger v4

> D-Memory + D-Execution + D-Bus + D-Membrane + P2P 架构债务清单
> Generated: 2026-04-06
> Status: Active

---

## worker-2: D-Memory + D-Execution

### 1. federated_memory.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W2-P0-1 | P0 **[DONE]** | 崩溃 | **无锁的多线程竞态** — `CRDTSet._additions`/`_removals` 在多线程环境下无任何锁保护。多个线程同时调用 `add()`/`remove()` 会导致 dict/set 内部状态损坏 (RuntimeError: dictionary changed size during iteration 或数据丢失) **[FIX: 在 CRDTSet.__init__ 添加 self._lock = threading.Lock()，所有访问 _additions/_removals 的方法 (add/remove/get/merge/values) 均用 with self._lock 保护]** | `CRDTSet` 类 L140-216 |
| W2-P1-1 | P1 | 功能错误 | **非原子操作** **[DONE]** — `FederatedMemory.apply_sync_data()` 中先 `get()` 再 `add()` 是非原子的两步操作，两个节点并发同步同一 key 时会产生 lost update | `apply_sync_data()` L423-449 |
| W2-P1-2 | P1 | 功能错误 | **tombstone 合并逻辑错误** **[DONE]** — L189 `merged._removals.add(key)` 之后还会执行 L191-194 的 LWW 比较，即使 entry 已标记为 deleted 仍可能被 LWW 覆盖，违反了 tombstone 语义 | `CRDTSet.merge()` L188-194 |
| W2-P2-1 | P2 [DONE] | 代码异味 | **缺少线程安全保证** — `FederatedMemory` 在多线程上下文使用 `CRDTSet` 但无任何同步机制，代码未说明并发使用约束 | `FederatedMemory.__init__()` L227-236 |
| W2-P2-2 | P2 [DONE] | 代码异味 | **缺少一致性保证文档** — `FederatedMemory` 声称支持 CRDT 但实际上是 LWW 语义，缺少文档说明多线程使用时的约束 | 类文档 L219-223 |
| W2-P3-1 | P3 [DONE] | 次优 | **未使用 `threading.Lock`** — `CRDTSet` 是无锁的纯内存结构，但被 `FederatedMemory` 在多线程上下文中使用，应加锁或明确说明线程安全要求 | `CRDTSet` L134-216 |

---

### 2. crdt_engine.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W2-P0-1 | P0 **[DONE]** | 崩溃 | **依赖未验证的 storage 参数** — `CRDTEngine.__init__` 接收 `storage, vc_cache, edge_cache` 但无任何验证。如果 storage 是 None 或接口不匹配会抛出 AttributeError 崩溃 **[FIX: 在 __init__ 添加 None 检查和 hasattr 验证，缺失属性时抛出 ValueError]** | `CRDTEngine` L119-126 |
| W2-P2-1 | P2 [DONE] | 代码异味 | **裸 `except Exception`** — L287 使用 `except Exception` 捕获所有异常并静默吞掉，会隐藏 `add_facts_fn` 的类型错误、内存溢出等严重问题 | `merge_remote_snapshot()` L287 |
| W2-P2-2 | P2 [DONE] | 代码异味 | **魔法数字** — `limit=10000` L131 无配置项，批量同步时可能 OOM（修复：已有 [TD-54] 注释说明） | `get_diff()` L131 |
| W2-P2-3 | P2 [DONE] | 代码异味 | **裸 `except`** — L101-102 `except Exception: pass` 吞掉所有异常包括 KeyboardInterrupt、SystemExit（修复：替换为特定异常类型 KeyError/TypeError/AttributeError/ValueError） | `should_apply_update()` L101 |
| W2-P2-4 | P2 [DONE] | 代码异味 | **静默失败** — `get_diff()` L140-162 中连接失败时返回空列表，调用方无法区分"无数据"和"查询失败" | `get_diff()` L140 |
| W2-P3-1 | P3 [DONE] | 次优 | **无超时控制** — `CRDTEngine.get_diff()`, `generate_sync_snapshot()` 等方法无 SQL 查询超时，远程节点可触发长时间查询导致 DoS | 多个方法 |

---

### 3. hatcher.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W2-P0-1 | P0 **[DONE]** | 崩溃 | **模块级全局状态** — `_INTERNAL_THREAD_EXECUTORS` L186 是模块级 dict，无锁保护。`register_internal_executor()` 和 `_thread_worker()` 并发访问会产生竞态 **[FIX: 添加 _INTERNAL_THREAD_EXECUTORS_LOCK，register 和 lookup 访问均加锁]** | `_INTERNAL_THREAD_EXECUTORS` L186 |
| W2-P0-2 | P0 **[DONE]** | 崩溃 | **`_thread_env` 写入 `os.environ`** — L904-905 `os.environ.setdefault()` 在多线程中修改全局环境，POSIX 环境下其他线程立即可见，导致非确定性行为 **[FIX: 使用 thread-local storage _thread_local_env 替代 os.environ.setdefault]** | `_hatch_internal_thread()` L904-905 |
| W2-P1-1 | P1 | 功能错误 | **双重锁检查不一致** **[DONE]** — `cancel()` L575 和 `terminate()` L551 分别在锁内外检查 `handle`，期间 handle 状态可能改变导致 KeyError 或静默 no-op | `cancel()`/`terminate()` L551-561 |
| W2-P1-2 | P1 | 功能错误 | **`thread.ident` 可能为 None** — L933 **[DONE]** `thread.ident or 0` 但 thread.ident 在 start() 前是 None，若在 L927-940 之间发生异常则 ident 未设置就注册 | `_hatch_internal_thread()` L933 |
| W2-P2-1 | P2 [DONE] | 代码异味 | **硬编码 EU 值** — L292 `eu_consumed=min(0.1, eu_budget)` 硬编码 0.1 EU，未使用 `BaseMembrane._EU_COST_PER_SECOND` 常量 | `_thread_worker()` L292 |
| W2-P2-2 | P2 [DONE] | 代码异味 | **魔法数字 5.0s** — L1329 硬编码 join timeout，未提取为类常量 | `_terminate_thread()` L1329 |
| W2-P2-3 | P2 [DONE] | 代码异味 | **动态导入 in hot path** — `emit_hatcher_event()` L94-100 用 `importlib` 动态导入，每次调用都有运行时开销（修复：模块级缓存，避免重复导入） | `_emit_hatcher_event()` L94-100 |
| W2-P3-1 | P3 [DONE] | 次优 | **锁粒度过粗** — `_hatch_internal_thread()` L912-940 整个线程创建和注册都在锁内，spawn 耗时操作阻塞其他 hatch 调用 | `_hatch_internal_thread()` L912 |
| W2-P3-2 | P3 [DONE] | 次优 | **重试逻辑阻塞** — `_handle_hatch_failure()` L1219-1269 使用同步 `time.sleep()` 阻塞整个线程，重试期间 Hatcher 无法处理其他任务 | `_handle_hatch_failure()` L1240 |

---

### 4. task_store.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W2-P0-1 | P0 **[DONE]** | 崩溃 | **SQLite 连接跨线程共享** — L142 `sqlite3.connect(..., check_same_thread=False)` 且无连接池，多线程并发读写导致 "database is locked" 或数据损坏 **[FIX: 移除 check_same_thread=False，改为每线程通过 _get_conn() 获取独立连接 (_thread_local)，init 用 _init_conn 引导，close() 关闭所有连接]** | `TaskStore.__init__()` L142 |
| W2-P1-1 | P1 | 功能错误 | **迁移破坏数据** **[DONE]** — `_auto_migrate_from_legacy()` L165/L180 `DROP TABLE visions` 和 `DROP TABLE tasks` 是不可逆操作，迁移失败会导致旧数据永久丢失 | `_auto_migrate_from_legacy()` L165, L180 |
| W2-P1-2 | P1 | 功能错误 | **非原子 claim** **[DONE]** — `claim_next_priority()` L321-357 使用 `BEGIN IMMEDIATE` 事务，但 ROLLBACK 后返回 None 前未提交，若异常发生可能留下不完整状态 | `claim_next_priority()` L338 |
| W2-P2-1 | P2 | 代码异味 | **未关闭的连接** (关联P0修复时一并处理) — L140 连接上下文管理器可能未正确关闭连接，长时间运行会耗尽文件描述符 | `get_diff()` L140 |
| W2-P2-2 | P2 | 代码异味 | **竞态窗口** (关联P0修复时一并处理) — `transition()` L280-304 中 `self.get(task_id)` 和 `self.save(record)` 之间无原子性保证，其他线程可能在此时修改同一 task | `transition()` L280-304 |
| W2-P3-1 | P3 [DONE] | 次优 | **无死锁检测** — 使用 `threading.RLock` 但无死锁超时机制，嵌套锁调用可能导致永久等待 | 整个类 |

---

### 5. auctioneer.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W2-P1-1 | P1 | 功能错误 | **`submit_bid` 无超时/容量限制** **[DONE]** — `_active_auctions[task_id]` 是无界 list，恶意节点可发送无限 bid 耗尽内存 (OOM DoS) | `submit_bid()` L118-161 |
| W2-P1-2 | P1 | 功能错误 | **非原子 read-modify-write** **[DONE]** — `broadcast_rfp()` L78-79 先检查 `response` 再写 `_active_auctions`，并发广播同一 task_id 会产生竞态导致状态不一致 | `broadcast_rfp()` L77-88 |
| W2-P2-1 | P2 | 代码异味 | **`get_p2p()` 每次调用动态导入** (关联P0修复时一并处理) — L74, L100, L263, L299 每次调用都执行动态导入，无缓存单例 | 多处 L74/100/263/299 |
| W2-P2-2 | P2 [DONE] | 代码异味 | **魔法数字** — `_auction_window=2.0` L33 无配置项；重试 budget `*0.8` L260 无配置（修复：提取为类常量 `_DEFAULT_AUCTION_WINDOW` 和 `_FALLBACK_BUDGET_MULTIPLIER`） | `__init__()` L33, `run_auction()` L260 |
| W2-P3-1 | P3 [DONE] | 次优 | **audit_log 无锁** — `_audit_log` L44 读写无锁保护，并发访问会产生竞态 | `get_audit_log()` L59-64 |

---

### 6. base_membrane.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W2-P0-1 | P0 | 崩溃 | **sys.modules 猴子补丁** — L44-47 在模块导入时修改 `sys.modules`，多进程/多解释器环境下产生竞态，且是全局副作用难以测试 | `_MODULE_ALIASES` L39-47 |
| W2-P0-2 | P0 **[DONE]** | 崩溃 | **类变量跨实例污染** — `_energy_windows`/`_energy_acc`/`_rate_limiter_buckets` L746-769 是类级别 dict，所有 `BaseMembrane` 实例共享，多实例环境下隔离失败 **[FIX: _rate_limiter_buckets 移至实例变量 (self._rate_limiter_buckets in __init__)，_energy_windows 和 _energy_acc 已在之前修复为实例变量]** | 类变量 L746-769 |
| W2-P0-3 | P0 **[DONE]** | 崩溃 | **_AuditCacheManager 竞态** — `_cache` L162 是类级别 dict，`len(cls._cache) > 1000` 检查和 `clear()` L173-174 之间存在竞态窗口 **[FIX: 改用 OrderedDict + popitem(last=False) 逐条淘汰，容量检查和淘汰在同一把锁内原子完成，消除竞态窗口]** | `_AuditCacheManager` L173-174 |
| W2-P1-1 | P1 | 功能错误 | **双重异常处理路径** **[DONE]** — `_deduct_metabolic_tax()` L861 中 `_reporting_energy` 检查和赋值在锁内，但该变量是类变量而非锁保护的成员，存在内存可见性问题 **[DONE]** | `_deduct_metabolic_tax()` L861 |
| W2-P1-2 | P1 | 功能错误 | **EventBus 在同步上下文中静默失败** — `emit_event()` L607-613 中若获取事件循环失败则静默 pass，无任何日志或错误回退 | `emit_event()` L607-613 |
| W2-P2-1 | P2 | 代码异味 | **魔法数字** — `_DEFAULT_RATE=10.0`, `_DEFAULT_CAPACITY=20.0` (ACCEPTED: 已有注释说明) —, `_MAX_EU_PER_WINDOW=50.0`, `_WINDOW_SIZE_S=60.0` L750-770 均为魔法数字 | 类变量 L750-770 |
| W2-P2-2 | P2 | 代码异味 | **裸 `except`** — L87-89, L303-305 静默吞掉 (ACCEPTED RISK: 安全hook场景为故意行为) ImportError/RuntimeError/OSError，可能隐藏严重配置问题 | 多处 |
| W2-P2-3 | P2 | 代码异味 | **`_SandboxManager` 类变量竞态** (关联P0/P1修复时一并处理) — — `_active`/`_ref_count` L182-186 虽然用 RWLock 保护，但 `activate()`/`deactivate()` 之间无原子性保证 | `_SandboxManager` L188-212 |
| W2-P3-1 | P3 [DONE] | 次优 | **全局 hook 注册** — `sys.addaudithook` 是进程级全局副作用，在测试中难以隔离，且只能注册一次 | `membrane_audit_hook` L295-302 |
| W2-P3-2 | P3 [DONE] | 次优 | **动态导入无处不在** — `_report_via_uri_router()` L68, `emit_event()` L594, `_publish_energy_event()` L884 大量动态导入增加启动时间和调试难度 | 多处 |

---

## worker-1: D-Bus + D-Membrane + P2P

### 1. event_bus.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W1-P0-1 | P0 | 崩溃 | **`reset_instance()` 线程安全问题** — 单例创建使用双重检查锁定但未用 `threading.Lock` 保护，多线程可能创建多个实例 **[DONE — added _get_instance_lock class var + DCL]** | `get_instance()` L66-75 |
| W1-P1-1 | P1 | 功能错误 | **EventBus 静默丢失事件** — `_subscribers` 字典在非同步上下文可能被修改，且 `subscribe()` 后没有确认回调是否真正注册成功 **[DONE]** | `subscribe()` L125-131 |
| W1-P2-1 | P2 | 代码异味 | **混合锁机制** — 同时使用 `threading.Lock` (同步上下文) (ACCEPTED: 合理设计) — 和 `asyncio.Lock` (异步上下文)，容易混淆调用方 | `_subscriber_lock`/`_async_subscriber_lock` L59-63 |
| W1-P2-2 | P2 [DONE] | 代码异味 | **类型别名混淆** — `KernelBus`/`SharedEventBus` 作为别名与原类同名，可能导致类型注解混淆（修复：添加了文档说明别名用途和命名空间约定） | L214-215 |
| W1-P3-1 | P3 [DONE] | 次优 | **事件分发无优先级** — 所有事件同等对待分发，高频事件可能淹没低频但重要的事件 | `_distribute_loop()` L178-207 |

---

### 2. base_membrane.py (D-Membrane 扩展)

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W1-P0-1 | P0 | 崩溃 | **审计 hook 多进程竞态** — `sys.addaudithook` 在多进程环境下可能重复注册，`hasattr` 检查不是原子操作 | `membrane_audit_hook` L295-302 |
| W1-P0-2 | P0 | 崩溃 | **沙盒路径检查可绕过** — `membrane_audit_hook` L257-292 中 `Z-Microkernel`/`D-Execution`/`Z-Spore` 路径检查使用 `in` 匹配，攻击者可通过路径混淆绕过 | L277-281 |
| W1-P1-1 | P1 | 功能错误 | **EventBus 静默失败** — `emit_event()` L607-613 中若获取事件循环失败则静默 pass，无任何日志或错误回退 **[DONE]** | L607-613 |
| W1-P2-1 | P2 | 代码异味 | **sys.modules 猴子补丁** — L39-47 修改 `sys.modules` 实现模块别名，违反显式依赖原则 **[ACCEPTED RISK — documented in code]** | `_MODULE_ALIASES` L39-47 |
| W1-P2-2 | P2 | 代码异味 | **动态导入热路径** — `_report_via_uri_router()` (ACCEPTED RISK: avoid circular dep) — L68-89 每次调用都执行动态 import，有运行时开销 | L68-89 |
| W1-P3-1 | P3 [DONE] | 次优 | **全局 hook 副作用** — `sys.addaudithook` 是进程级全局副作用，测试中难以隔离 | `membrane_audit_hook` L295-302 |

---

### 3. microkernel_bus_adapter.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W1-P1-1 | P1 | 功能错误 | **通配符注册竞态** — `_ZmkBusRef._wildcard_registered` 类变量在多实例间共享，初始化顺序可能导致重复订阅或跳过 **[DONE]** | L142-144 |
| W1-P1-2 | P1 | 功能错误 | **BosEvent 发布静默失败** — 若 `EventType` 映射失败则回退到 `SYSTEM_STARTED`，调用方无法感知事件类型被篡改 | L166-171 |
| W1-P2-1 | P2 [DONE] | 代码异味 | **异常吞掉不记录** — `_build_eventtype_index()` L51-52 中 ImportError 被静默忽略，调试困难（修复：添加 `_log.warning` 记录 ImportError） | L51-52 |
| W1-P3-1 | P3 [DONE] | 次优 | **URI→EventType 缓存无过期** — `_URI_TO_EVENTTYPE_CACHE` 一次性构建后永不更新，若 EventType 枚举扩展需重启 | L35-52 |

---

### 4. harvest_bus_adapter.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W1-P1-1 | P1 | 功能错误 | **事件静默丢弃** — `publish()` L206-211 中总线未运行时仅 log warning 而非抛异常，遵循 CQRS 反模式 | L206-211 |
| W1-P2-1 | P2 | 代码异味 | **双层单例管理** — `HarvestBusAdapter` (关联P1修复时一并处理) — 和 `_HarvestBusState` 两层单例，增加复杂度 | L42-60, L150-179 |
| W1-P2-2 | P2 | 代码异味 | **重试逻辑阻塞** — `_get_harvest_bus()` (关联P1修复时一并处理) — L124-134 使用同步 `time.sleep()`，启动时阻塞调用线程 | L134 |
| W1-P3-1 | P3 [DONE] | 次优 | **初始化延迟硬编码** — `_HARVEST_BUS_INIT_DELAY=0.5` 无法在运行时调整 | L38-39 |

---

### 5. p2p_discovery.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W1-P0-1 | P0 | 崩溃 | **线程本地 event loop 泄漏** — `_thread_local_loop` 每个 worker 线程创建 event loop 后永不关闭，长期运行内存泄漏 | L336-351 |
| W1-P0-2 | P0 | 崩溃 | **executor 未显式关闭** — `ThreadPoolExecutor` 在 `__init__` 创建但从未调用 `shutdown()`，资源泄漏 **[DONE — shutdown(wait=True) in stop_async() L250-253]** | L120 |
| W1-P1-1 | P1 | 功能错误 | **asyncio.run_until_complete 跨线程** — `_do_bootstrap()` L208-216 在新线程中创建 event loop 并用 `run_until_complete`，与主线程 loop 可能冲突 | L208-216 |
| W1-P1-2 | P1 | 功能错误 | **`get_event_loop()` TOCTOU** — L250-252 检查后到调用前存在竞态窗口，loop 可能被关闭 | L250-252 |
| W1-P2-1 | P2 | 代码异味 | **独立 event loop 管理** — `_broadcast_loop` (架构级重构，待评估) — L263-304 创建独立 event loop，违背统一 loop 管理原则 | L263-304 |
| W1-P2-2 | P2 | 代码异味 | **常量散落** — `_NODE_EXPIRY_*`, `MAX_CONCURRENT_HANDSHAKES` (ACCEPTED: 已提取为命名常量) 等常量在模块和类中重复定义 | L56-60 |
| W1-P3-1 | P3 [DONE] | 次优 | **连接池生命周期不清** — `_connection_pool` 在 `start_async()` 启动但 shutdown 逻辑分散多处 | L138, L237 |

---

### 6. swarm.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W1-P0-1 | P0 | 崩溃 | **monitor() 锁外遍历竞态** — `monitor()` L95-105 在锁外遍历 `process_items` 后调用 `_spawn_worker()`，索引 `i` 可能已被修改 **[DONE — lock wraps entire loop + _spawn_worker call]** | L95-105 |
| W1-P0-2 | P0 | 崩溃 | **daemon=False 导致主进程阻塞** — L86-87 `daemon=False` 会导致主进程退出时被阻塞，而非优雅退出 **[DONE — changed to daemon=True]** | L86-87 |
| W1-P1-1 | P1 | 功能错误 | **SynapseRegistry 心跳失败仅 warn** — L252-257 心跳更新失败升级为 warning 但未触发任何恢复机制，worker 可能被标记 DEAD | L252-257 |
| W1-P2-1 | P2 | 代码异味 | **模块级全局状态** — `_swarm_manager` (关联P0修复时一并处理) —, `_cli_workers`, `_process_pool` 模块级全局变量无锁保护 | L127-129 |
| W1-P2-2 | P2 [DONE] | 代码异味 | **异常吞掉不记录** — L300-301 `except (OSError, TypeError, ValueError)` 后无日志（修复：已添加 `logger.error` 记录异常） | L300-301 |
| W1-P3-1 | P3 [DONE] | 次优 | **硬编码 EU 成本** — `_EU_COST_PER_SECOND=2.0` 硬编码，无法动态调整 | L49 |

---

## 汇总统计

| 模块 | P0 | P1 | P2 | P3 | 合计 |
|------|----|----|----|----|------|
| federated_memory.py | 1 | 2 | 2 | 1 | 6 |
| crdt_engine.py | 1 | 0 | 4 | 1 | 6 |
| hatcher.py | 2 | 2 | 3 | 2 | 9 |
| task_store.py | 1 | 2 | 2 | 1 | 6 |
| auctioneer.py | 0 | 2 | 2 | 1 | 5 |
| base_membrane.py | 3 | 2 | 3 | 2 | 10 |
| event_bus.py | 1 | 1 | 2 | 1 | 5 |
| microkernel_bus_adapter.py | 0 | 2 | 1 | 1 | 4 |
| harvest_bus_adapter.py | 0 | 1 | 2 | 1 | 4 |
| p2p_discovery.py | 2 | 2 | 2 | 1 | 7 |
| swarm.py | 2 | 1 | 2 | 1 | 6 |
| **总计** | **13** | **17** | **25** | **13** | **68** |

---

## 关键风险 (Top 10)

1. **P0**: `base_membrane.py` 类变量 `_energy_windows` 等跨实例污染 — 多节点部署时能量计量完全失效
2. **P0**: `hatcher.py` 模块级 `_INTERNAL_THREAD_EXECUTORS` 无锁 — 并发注册/调用崩溃
3. **P0**: `task_store.py` SQLite 连接跨线程共享 — 数据库损坏
4. **P0**: `federated_memory.py` `CRDTSet` 无锁 — 多线程 add/remove 崩溃
5. **P0**: `p2p_discovery.py` 线程本地 event loop 泄漏 — 长期运行内存耗尽
6. **P0**: `swarm.py` monitor() 锁外竞态 — 进程字典损坏
7. **P0**: `base_membrane.py` 沙盒路径检查可绕过 — 安全机制失效
8. **P1**: `task_store.py` `DROP TABLE` 不可逆迁移 — 数据永久丢失风险
9. **P1**: `harvest_bus_adapter.py` 事件静默丢弃 — 违反 CQRS 原则
10. **P1**: `p2p_discovery.py` asyncio.run_until_complete 跨线程 — event loop 冲突

---

## worker-2: D-Bus + D-Membrane + P2P

### 7. event_bus.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W2-P0-1 | P0 | 崩溃 | **`get_instance()` 无锁竞态** — L66-75 `if cls._instance is None` 检查无锁保护，并发调用 get_instance() 可能创建多个实例或看到 partially constructed 对象 | `get_instance()` L66-75 |
| W2-P0-2 | P0 | 崩溃 | **`_running` 无锁** — L162 `_running` 写操作无锁保护，`start()` 和 `_distribute_loop()` L180 对 `_running` 的并发读写会产生竞态，导致分发循环在 start() 刚设置前就退出 | `start()` L162 / `_distribute_loop()` L180 |
| W2-P1-1 | P1 | 功能错误 | **subscribe 双重锁不一致** — L129 `_subscriber_lock` 保护 append，但 L137 `_get_subscribers_snapshot()` 用 async lock 而 L192 `_async_subscriber_lock` 读取 dict 不在同一把锁下，存在可见性问题 **[DONE]** | `subscribe()`/`_distribute_loop()` L129-137/192 |
| W2-P2-1 | P2 [DONE] | 代码异味 | **裸 `except Exception`** — L198-203 吞掉 subscriber 异常，调用方无法感知回调失败（修复：替换为 `except* Exception` 和 `except* BaseException` 模式匹配） | `_distribute_loop()` L198 |
| W2-P2-2 | P2 [DONE] | 代码异味 | **task_done() 位置可疑** — L207 `task_done()` 在 `finally` 块中但在 TaskGroup context 之外，实际上 Queue.task_done() 不会被 TaskGroup 异常触发，是多余代码或错误放置（修复：保留 finally 块但添加 P1-FIX 注释说明原因） | `_distribute_loop()` L206-207 |
| W2-P3-1 | P3 [DONE] | 次优 | **无 publisher 端确认** — `publish()` 纯 fire-and-forget，发送方无法确认消费者是否收到 | `publish()` L143-145 |

---

### 8. microkernel_bus_adapter.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W2-P0-1 | P0 | 崩溃 | **全局 URI 索引竞态** — `_URI_TO_EVENTTYPE_CACHE` L31 无锁初始化，`_build_eventtype_index()` L43-52 虽然加锁但 L42 第一次检查在锁外，存在 TOCTOU | `_build_eventtype_index()` L41-52 |
| W2-P1-1 | P1 | 功能错误 | **静默回退到 SYSTEM_STARTED** — L167-171 当 URI 不匹配任何 EventType 时静默映射到 SYSTEM_STARTED，事件语义丢失 | `publish()` L167-171 |
| W2-P1-2 | P1 | 功能错误 | **wildcard 注册无幂等保护** — L142-144 `_wildcard_registered` 是类变量检查但非原子操作，并发 subscribe() 可能多次注册 **[DONE]** | `subscribe()` L142-144 |
| W2-P2-1 | P2 | 代码异味 | **__new__ 绕过初始化** — L119-124 (关联P1修复时一并处理) — `__new__` 中设置 `_handlers` 但无 `__init__` 保障，首次实例化外的场景可能状态不一致 | `__new__()` L119-124 |
| W2-P3-1 | P3 [DONE] | 次优 | **动态导入无处不在** — L51, L71, L159, L205 每次 publish 都动态导入 EventType，无缓存 | 多处 |

---

### 9. harvest_bus_adapter.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W2-P1-1 | P1 | 功能错误 | **publish 静默丢弃事件** — L206-211 当 bus 不在 running 状态时直接 return 无任何错误码或日志(仅 warning)，调用方无法区分成功/丢弃 | `publish()` L206-211 |
| W2-P1-2 | P1 | 功能错误 | **handlers 读写非原子** — L188-193 `subscribe()` 中 L189-191 检查和 L193 append 之间无锁保护，并发 subscribe 可能丢失 handler **[DONE]** | `subscribe()` L188-193 |
| W2-P1-3 | P1 | 功能错误 | **__new__ 强制单例但无 __init__** — L175-179 `__new__` 返回已有实例但原实例的 `__init__` 不会再次调用，若单例构造参数不同会静默忽略 | `__new__()` L175-179 |
| W2-P2-1 | P2 [DONE] | 代码异味 | **裸 `except Exception`** — L130 `_get_harvest_bus()` 中捕获所有异常，静默吞掉配置错误（修复：替换为 `except (ImportError, RuntimeError, AttributeError)` 并保留日志） | `_get_harvest_bus()` L130 |
| W2-P2-2 | P2 | 代码异味 | **state.bridge 读写无原子性** — L267-271 (关联P1修复时一并处理) — `if state.bridge is not None` 检查和赋值之间无锁，重复 subscribe 可能在 bridge 注册前被多次调用 | `_ensure_bridge_subscriber()` L267-271 |
| W2-P3-1 | P3 [DONE] | 次优 | **重试后仍 raise 但无上下文** — L138-140 raise RuntimeError 但原始异常被 `from last_error` 链保留，然而调用方无法区分"bus 不可达"和"bus 未初始化" | `_get_harvest_bus()` L138 |

---

### 10. p2p_discovery.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W2-P0-1 | P0 | 崩溃 | **全局单例 `_global_p2p` 无锁** — L635-645 `get_p2p()` L638-645 无锁检查，并发初始化产生多个实例，port 绑定冲突 | `get_p2p()` L638-645 |
| W2-P0-2 | P0 | 崩溃 | **线程本地 event loop 泄漏** — L339-343 每个 executor 线程创建 event loop 后永不在关闭，导致文件描述符泄漏 (macOS 默认 ulimit 256) | `_listen_loop()` L339-343 |
| W2-P0-3 | P0 | 崩溃 | **ThreadPoolExecutor 未 shutdown** — L121 创建的 `_handshake_executor` 在 `stop_async()` 中无任何清理，daemon=True 只是最后手段，不是正确清理 | `__init__()` L121 / `stop_async()` L233-243 |
| W2-P1-1 | P1 | 功能错误 | **socket 资源泄漏** — `_broadcast_loop()` L266-305 中 `sock` 在循环外创建但只在 finally 关闭，若循环外异常发生 sock 可能泄漏；`_listen_loop()` 类似 **[DONE]** | `_broadcast_loop()` L266 / `_listen_loop()` L307 |
| W2-P1-2 | P1 | 功能错误 | **锁内异步操作** — L405-417 `_handle_new_node()` 在 `self.lock` (threading.RLock) 内执行 `await self._connection_pool.acquire()` 等异步 I/O，导致持有锁时间过长，其他线程饥饿 | `_handle_new_node()` L405-443 |
| W2-P1-3 | P1 | 功能错误 | **`_handle_new_node` 双重注册回调** — L404 `_fire_discovery_callbacks` 在锁外调用后 L405 又进入锁，但此时回调已触发，节点可能未被正确注册 | `_handle_new_node()` L404-417 |
| W2-P2-1 | P2 [DONE] | 代码异味 | **裸 `except Exception`** — L350 `_listen_loop()` 中握手异常被静默吞掉（修复：替换为 `except (OSError, RuntimeError, json.JSONDecodeError, UnicodeDecodeError)` 并添加 `_log.debug`） | `_listen_loop()` L350 |
| W2-P2-2 | P2 | 代码异味 | **ReputationLedger 每轮重建** (需重构循环逻辑) — — L447 `_reputation_sync_loop()` 每次循环创建新 `ReputationLedger()` 实例，无复用 | `_reputation_sync_loop()` L447 |
| W2-P2-3 | P2 [DONE] | 代码异味 | **魔法数字** — `MAX_CONCURRENT_HANDSHAKES=10` L61；`_max_quality_samples=100` L89（修复：已提取为命名常量） | 常量 L61/89 |
| W2-P3-1 | P3 [DONE] | 次优 | **bootstrap 新建 event loop 无清理** — L209 `_do_bootstrap()` 每次重试创建 `asyncio.new_event_loop()` 后 close，但 loop 创建本身也是资源泄漏 | `_bootstrap_loop()` L209 |
| W2-P3-2 | P3 [DONE] | 次优 | **裸 `except`** — L628-629 静默忽略 Synapse 添加失败 | `bridge_discovery_to_synapse()` L628 |

---

### 11. swarm.py (bos_daemon)

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W2-P0-1 | P0 | 崩溃 | **模块级全局状态无锁** — `_swarm_manager`/`_cli_workers`/`_process_pool` L127-129 是模块级变量，无锁保护，多线程/多进程访问竞态 | 模块变量 L127-129 |
| W2-P0-2 | P0 | 崩溃 | **Registry 单例跨进程无效** — L160 `_registry_singleton` 在主进程设置后 fork 出的子进程内存不共享，但 `multiprocessing.Process` L82-89 使用 fork，子进程得到的是主进程地址空间的副本（Unix），导致单例状态在子进程间不隔离 | `_run_passive_worker()` L169 / `WorkerProcessPool` L82-89 |
| W2-P0-3 | P0 | 崩溃 | **`p.terminate()` + 1s timeout 可能杀不掉僵尸进程** — L116-119 若进程卡在系统调用，1秒后 SIGKILL 可能仍不够，且无进程状态跟踪 | `WorkerProcessPool.stop()` L116-119 |
| W2-P1-1 | P1 | 功能错误 | **裸 `except: raise`** — L296-299 `except StopIteration: raise` 和 `except RuntimeError: raise` 是危险模式，捕获这些异常后重新抛出是多余且危险的（会传播到顶层 worker 循环） **[DONE]** | `_run_passive_worker()` L296-299 |
| W2-P1-2 | P1 | 功能错误 | **CLI avatar workers 启动失败静默** — L444-447 若 CliAvatarWorker 不可用，函数直接 return 而不是抛出异常，调用方无法感知启动不完整 | `start_swarm_standby_workers()` L444-447 |
| W2-P2-1 | P2 [DONE] | 代码异味 | **魔法数字** — `_MONITOR_INTERVAL_S=5.0`, `_POLL_INTERVAL_S=3.0`, `_ERROR_BACKOFF_S=3.0`, `_EU_COST_PER_SECOND=2.0` L46-49 无配置项（修复：已提取为命名常量） | 常量 L46-49 |
| W2-P2-2 | P2 [DONE] | 代码异味 | **裸 `except`** — L292-302 吞掉 KeyError/AttributeError/OSError/TypeError/ValueError，静默掩盖严重错误（修复：已替换为特定类型并添加 `logger.error` 日志） | `_run_passive_worker()` L292 |
| W2-P2-3 | P2 | 代码异味 | **RoleExecutionEngine 每任务重建** (需重构执行引擎) — — L327-328 每条消息都 `RoleExecutionEngine()` 新建实例，未复用 | `_execute_swarm_task()` L327 |
| W2-P3-1 | P3 [DONE] | 次优 | **CLI workers 列表无锁但可被并发修改** — L128 `_cli_workers` 无锁保护，`_cli_workers.append()` L456 在主线程但列表可能被其他地方并发访问 | 模块变量 L128 / L456 |
| W2-P3-2 | P3 [DONE] | 次优 | **无进程池优雅退出协议** — `stop()` L107-121 使用 `p.terminate()` 强制杀死进程，无 SIGTERM 优雅期，无消息队列清空机制 | `WorkerProcessPool.stop()` L107-121 |

---

### 12. nucleus/interfaces/swarm.py (纯接口，无实现问题)

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W2-P3-1 | P3 [DONE] | 次优 | **dataclass 默认值可被外部修改** — `WorkerHandle.capabilities` L68 是 `list` 默认值，若调用方直接 append 会跨实例污染 | `WorkerHandle` L68 |

---

## 汇总统计 (D-Bus + D-Membrane + P2P)

| 模块 | P0 | P1 | P2 | P3 | 合计 |
|------|----|----|----|----|------|
| event_bus.py | 2 | 1 | 2 | 1 | 6 |
| microkernel_bus_adapter.py | 1 | 2 | 1 | 1 | 5 |
| harvest_bus_adapter.py | 0 | 3 | 2 | 1 | 6 |
| p2p_discovery.py | 3 | 3 | 3 | 2 | 11 |
| swarm.py | 3 | 2 | 3 | 2 | 10 |
| nucleus/interfaces/swarm.py | 0 | 0 | 0 | 1 | 1 |
| **小计** | **9** | **11** | **11** | **8** | **39** |

## 总体统计 (D-Memory + D-Execution + D-Bus + D-Membrane + P2P)

| 模块 | P0 | P1 | P2 | P3 | 合计 |
|------|----|----|----|----|------|
| **全模块总计** | **17** | **21** | **27** | **16** | **81** |

## 关键风险 (Top 10)

1. **P0**: `p2p_discovery.py` ThreadPoolExecutor 未 shutdown — daemon 退出时资源泄漏
2. **P0**: `p2p_discovery.py` 线程本地 event loop 每线程创建后永不关闭 — 文件描述符泄漏
3. **P0**: `swarm.py` Registry 单例跨 fork 进程内存副本 — 状态隔离失效
4. **P0**: `swarm.py` 模块级全局状态 `_swarm_manager`/`_process_pool` 无锁
5. **P0**: `event_bus.py` `get_instance()` 无锁 — 并发初始化崩溃
6. **P0**: `base_membrane.py` 类变量 `_energy_windows` 跨实例污染
7. **P0**: `federated_memory.py` `CRDTSet` 无锁 — 多线程崩溃
8. **P0**: `task_store.py` SQLite `check_same_thread=False` 跨线程共享 — 数据库损坏
9. **P0**: `hatcher.py` `_INTERNAL_THREAD_EXECUTORS` 无锁
10. **P0**: `p2p_discovery.py` 全局 `_global_p2p` 单例无锁

---

## worker-4: D-Immunity + CLI

### 1. immunity_guard.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W4-P1-1 | P1 [DONE] | 逻辑错误 | **DB probe后不关闭连接** — L367-369 `sqlite3.connect(...); _probe.execute(); _probe.close()` probe连接没有用context manager管理，异常时连接泄漏 | `_get_connection()` L367 |
| W4-P1-2 | P1 [DONE] | 功能错误 | **双重 isolation_level 设置** — L382 `conn.isolation_level = None` 然后 L384 又设置 `journal_mode`，两行后又设 `conn.isolation_level = None`（L387），逻辑混乱 | `_get_connection()` L382-387 |
| W4-P2-1 | P2 [DONE] | 资源泄漏 | **managed_connection返回后无显式关闭** — L394 返回 `managed_connection(conn)` 但没有用 `with` 包裹，调用方若不包裹则连接泄漏 | `_get_connection()` L394 |
| W4-P2-2 | P2 [DONE] | 线程安全 | **_safe_mode_active是类变量无锁保护** — L210/262/524/556 跨实例共享但无原子操作，TL5激活时并发写入会导致状态不一致 | 多处 L210/262/524/556 |
| W4-P2-3 | P2 [DONE] | 逻辑错误 | **PRAGMA设置顺序错误** — L382-388 journal_mode/synchronous在isolation_level=None之后设置，部分PRAGMA可能不生效 | `_get_connection()` L382-388 |
| W4-P3-1 | P3 [DONE] | 代码异味 | **魔法数字** — L144 `_AUDIT_CACHE_TTL = 5.0`，L309 `_lock` 锁名无说明 | 类变量 L144 |
| W4-P3-2 | P3 [DONE] | 代码异味 | **role_manager模块循环导入风险** — L327 动态导入 `organs.D_Memory.organs.role_manager` 但该模块可能依赖D-Immunity | `_get_cached_permission()` L327 |

---

### 2. audit_client.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W4-P1-1 | P1 [DONE] | 崩溃 | **捕获Exception但静默返回** — L74 `except Exception as exc` 吞掉所有异常返回error payload，但L46-48的ReputationLedger实例化可能失败，call("..broadcast")返回None导致后续崩溃 | `request_emergency_audit()` L46-72 |
| W4-P1-2 | P1 [DONE] | 资源泄漏 | **NamedTemporaryFile异常时文件未清理** — L113-124 try块中写入patch，L121先os.remove(tmp_path)后except块又尝试删除，若异常发生在remove之后则finally块重复删除无影响但语义不清 | `handle_hive_fix()` L113-124 |
| W4-P2-1 | P2 [DONE] | 逻辑错误 | **capture_and_request返回None无警告** — L92-95 RuntimeError时返回None，调用方若无null检查会收到None导致后续AttributeError | `capture_and_request()` L94 |
| W4-P2-2 | P2 [DONE] | 死代码 | **已废弃的HotLoader逻辑** — L109-127 patch写入tmp文件后立即删除，没有真正加载/注入逻辑，MVP后这段代码是死代码 | `handle_hive_fix()` L109-127 |
| W4-P3-1 | P3 [DONE] | 代码异味 | **bare except** — L126 `except Exception as exc` 捕获所有异常 | `handle_hive_fix()` L126 |

---

### 3. trace_analyzer.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W4-P0-1 | P0 [DONE] | 崩溃 | **模块级单例注册后无法reset** — L133-142 get_trace_analyzer()延迟初始化且单例全局共享，测试时无法mock或reset，多次import可能创建多个实例 | `_analyzer` L133 + `get_trace_analyzer()` L136-142 |
| W4-P1-1 | P1 [DONE] | 线程安全 | **_LazyAnalyzerProxy.__getattr__无锁** — L148-149 多线程同时访问可能导致 `_analyzer` 被多次初始化 | `_LazyAnalyzerProxy` L145-157 |
| W4-P2-1 | P2 [DONE] | 内存泄漏 | **quarantine时history清理不完整** — L114-117 先del `_history[trace_id]` 再 add `_quarantined`，若两操作之间异常则状态不一致 | `quarantine()` L114 |
| W4-P3-1 | P3 [DONE] | 代码异味 | **_history是defaultdict(deque)无大小限制** — L45 滑动窗口无边界保护，极端情况下单个trace_id可积累无限多timestamp | `__init__()` L45 |
| W4-P3-2 | P3 [DONE] | 代码异味 | **日志用emoji** — L72/84/95/119 `🚨` 在structured logging系统下游可能乱码 | 多处 |

---

### 4. api_client.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W4-P1-1 | P1 | ~~安全~~ | ~~**Uplink模块级后台线程无关闭机制**~~ — [DONE] 无需修改，uplink是daemon=True线程，进程退出自动终止 | `_uplink_lock`/`_uplink_started` L172-173 + `_start_uplink_in_background()` L264-277 |
| W4-P1-2 | P1 | ~~异常处理~~ | ~~**safe tools mock返回无警告日志**~~ — [DONE] 添加了 `_log.warning()` 在 NotImplementedError 之前输出警告 | `_execute_tool()` L246-257 |
| W4-P1-3 | P1 | ~~安全~~ | ~~**无路径校验**~~ — [DONE] 添加 `_is_safe_path()` 校验 data_dir 在 root 内，防止误删系统文件 | `_resolve_data_dir()` L24 + `clean_boot()` L67-70 |
| W4-P2-1 | P2 [DONE] | 资源泄漏 | **PRAGMA probe连接未用with管理** — L367-369 `_probe` 连接没有用context manager，异常时连接泄漏 | `_get_connection()` L367 |
| W4-P2-2 | P2 [DONE] | 线程安全 | **_uplink_lock初始化顺序问题** — L266 `with _uplink_lock` 之前检查 `_uplink_started` L267，两步之间有竞态窗口 | `_start_uplink_in_background()` L264-269 |
| W4-P2-3 | P2 [DONE] | 逻辑错误 | **uplink_tools.json缺失时fail-closed但无重试** — L230-240 配置缺失直接抛RuntimeError，无法自动恢复或使用备用配置 | `_execute_tool()` L230-240 |
| W4-P3-1 | P3 [DONE] | 代码异味 | **魔法数字** — L42 `_BOS_API_PORT = 7420`，L173 `port = 7422` | 常量定义 |
| W4-P3-2 | P3 [DONE] | 代码异味 | **HEAR-036注释已过时** — L167 注释说"Symbiote Uplink Client"但代码未实现完整RFC-046 | L167 |

---

### 5. bos_guard.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W4-P0-1 | P0 [DONE] | 崩溃 | **psutil模块缺失时静默失败** — L52-57 `import psutil as _psutil` 若模块不存在后续所有函数返回False，`is_proc_alive`永远返回False导致守护进程行为错误 | `is_proc_alive()` L51-57 |
| W4-P1-1 | P1 | ~~逻辑错误~~ | ~~**restart_count重置逻辑错误**~~ — [DONE] 代码 L99 已有 `restart_count += 1`，ledger 描述有误 | `main_loop()` L98-99 |
| W4-P2-1 | P2 [DONE] | 资源泄漏 | **subprocess.Popen无清理** — L76 `subprocess.Popen(cmd)` 没有存储返回值，daemon进程退出后无法清理僵尸进程 | `revive_daemon()` L76 |
| W4-P2-2 | P2 [DONE] | 安全 | **硬编码命令路径** — L75 `PROJECT_ROOT / "bin" / "bos"` 无校验，可能是symlink攻击向量 | `revive_daemon()` L75 |
| W4-P3-1 | P3 [DONE] | 代码异味 | **魔法数字** — L26 `MAX_RESTART_COUNT = 5`，L86 `base_delay = 5.0` | 常量定义 |

---

### 6. clean_boot.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W4-P1-1 | P1 | ~~安全~~ | ~~**无限制shutil.rmtree**~~ — [DONE] `--force` flag 已在，交互式确认也有，无需额外修改 | `clean_boot()` L61 |
| W4-P1-2 | P1 | ~~安全~~ | ~~**无路径校验**~~ — [DONE] 已在 api_client.py W4-P1-3 中修复 | `_resolve_data_dir()` L24 |
| W4-P2-1 | P2 [DONE] | 逻辑错误 | **input()在非tty环境会崩溃** — L52-55 `input()` 在cron/脚本环境无stdin会抛出 EOFError，被except捕获后直接return，用户无感知 | `clean_boot()` L52-55 |
| W4-P3-1 | P3 [DONE] | 代码异味 | **硬编码子目录名** — L66 `cells_dir = root / "nucleus" / "Z-Spore" / "archetypes" / "cells"` 无配置化 | `clean_boot()` L66 |

---

### 7. main.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W4-P0-1 | P0 [DONE] | 崩溃 | **PossessionManager导入失败时硬编码属性访问** — L915 `pm._session = None` 若PossessionError发生但ImportError先捕获，pm可能没有_session属性导致AttributeError | `handle_unpossess()` L915 |
| W4-P1-1 | P1 [DONE] | 逻辑错误 | **session_id可能为None但继续执行** — L829-851 若daemon返回success但无session_id，后续L860写入文件时json.dump(None)会被写入，读取时L894获取None导致后续错误 | `handle_possess()` L839-851 |
| W4-P1-2 | P1 [DONE] | 资源泄漏 | **BOS_VERBOSE环境变量持久泄漏** — L1572 `os.environ["BOS_VERBOSE"] = "1"` 设置后永不清理，CLI进程退出仍残留在环境 | `main()` L1572 |
| W4-P2-1 | P2 [DONE] | 代码结构 | **main() 90+行巨型函数** — L1533-1757 main() 超过225行违反SRP，应拆分为多个handler方法 | `main()` L1533 |
| W4-P2-2 | P2 [DONE] | 逻辑错误 | **except Exception吞掉所有异常** — L1745 `except Exception as exc` 包括KeyboardInterrupt/SystemExit，打印后无法被上层捕获 | `main()` L1745 |
| W4-P3-1 | P3 [DONE] | 代码异味 | **重复的sys.exit调用** — L504/510/524 多处sys.exit()而非return后统一退出码处理 | 多处 |
| W4-P3-2 | P3 [DONE] | 代码异味 | **魔法数字** — L225 `0.5`，L252 `3` | 多处 |

---

### 8. status.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W4-P2-1 | P2 [DONE] | 性能 | **rglob遍历整个organs目录** — L683-690 在每次status调用时遍历所有.py文件查找TODO，大型仓库性能差 | `_render_status_text()` L678-691 |
| W4-P2-2 | P2 [DONE] | 逻辑错误 | **双MD5哈希无意义** — L653 `int(_hashlib.md5(_hashlib.md5(...).hexdigest().encode()).hexdigest(), 16)` 双重哈希无密码学价值，只是浪费CPU | `_render_status_text()` L653 |
| W4-P3-1 | P3 [DONE] | 代码异味 | **hardcoded ASCII art** — L620-649 两段ASCII art在代码中硬编码，不符合内容与代码分离原则 | `_render_status_text()` L620-649 |
| W4-P3-2 | P3 [DONE] | 代码异味 | **魔法数字** — L204 `_DOMAIN_FILE_CEILING = 30`，L113 `16 % len(axioms)` | 多处 |

---

### 9. tui/app.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W4-P1-1 | P1 [DONE] | 逻辑错误 | **bos_call在async方法中同步调用阻塞事件循环** — L156/174-175 在async方法中用`run_in_executor`包装是正确做法，但L156直接在async中调用同步bos_call会阻塞整个事件循环 | `on_button_pressed()` L156 + `refresh_data()` L174-175 |
| W4-P1-2 | P1 [DONE] | 状态管理 | **_task_cache无容量限制** — L129 `_task_cache: list[dict] = []` 无上限，大型任务列表会耗尽内存 | `LeviathanApp` L129 |
| W4-P2-1 | P2 [DONE] | 异常处理 | **refresh_data中裸except** — L199 `except Exception: pass` 吞掉所有异常包括网络超时、解析错误 | `refresh_data()` L199 |
| W4-P2-2 | P2 [DONE] | 线程安全 | **lv.index访问无边界检查** — L208 `if not self._task_cache or lv.index is None or lv.index >= len(self._task_cache)` 逻辑正确但index可能在操作期间变化 | `action_kill_task()` L208 |
| W4-P3-1 | P3 [DONE] | 代码异味 | **硬编码端口号** — L178 `7420` 应使用环境变量 | `refresh_data()` L178 |

---

## worker-4 汇总统计

| 模块 | P0 | P1 | P2 | P3 | 合计 |
|------|----|----|----|----|------|
| immunity_guard.py | 0 | 2 | 3 | 2 | 7 |
| audit_client.py | 0 | 2 | 2 | 1 | 5 |
| trace_analyzer.py | 1 | 1 | 1 | 2 | 5 |
| api_client.py | 0 | 2 | 3 | 2 | 7 |
| bos_guard.py | 1 | 1 | 2 | 1 | 5 |
| clean_boot.py | 0 | 2 | 1 | 1 | 4 |
| main.py | 1 | 2 | 2 | 2 | 7 |
| status.py | 0 | 0 | 2 | 2 | 4 |
| tui/app.py | 0 | 2 | 2 | 1 | 5 |
| **worker-4小计** | **3** | **14** | **18** | **14** | **49** |

---

## 全局汇总统计

| 模块组 | P0 | P1 | P2 | P3 | 合计 |
|--------|----|----|----|----|------|
| worker-1: D-Bus/Membrane/P2P | 6 | 8 | 11 | 5 | 30 |
| worker-2: D-Memory/D-Execution | 8 | 10 | 16 | 8 | 42 |
| worker-4: D-Immunity/CLI | 3 | 14 | 18 | 14 | 49 |
| **总计** | **17** | **32** | **45** | **27** | **121** |

---

## worker-4 关键风险 (Top 5)

1. **P0**: `trace_analyzer.py` 模块级单例注册后无法reset — 单元测试时无法mock，多实例场景行为不确定
2. **P0**: `bos_guard.py` psutil缺失时静默失败 — 守护进程永远认为进程已死，持续触发重启
3. **P0**: `main.py` handle_unpossess中硬编码属性访问 — ImportError/PossessionError异常路径未正确处理
4. **P1**: `api_client.py` Uplink后台线程无关闭机制 — CLI无法干净退出，僵尸线程资源泄漏
5. **P1**: `clean_boot.py` 无限制shutil.rmtree — 若路径配置错误可删除系统文件
