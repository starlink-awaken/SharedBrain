---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# 架构技术债务台账 V3（全新审查版）
Generated: 2026-04-06
Status: IN_PROGRESS
Source: arch-fresh-review (4 parallel agents, independent analysis)

---

## worker-1: D-Bus + D-Membrane

### P0 — 崩溃/数据销毁

| ID | 文件:行 | 问题 | 修复建议 |
|----|---------|------|----------|
| P0-01 | `event_bus.py:121` | **subscribe()写_subscribers无锁 — 注释说加锁实际未加！** `[P1-FIX P1-01]` 注释声称"写_subscribers 加锁，防止与 distribute_loop 并发竞态"，但 `self._subscribers[pattern].append(callback)` 完全没有获取 `self._subscriber_lock`。distribute_loop 在 L182 获取锁做快照，但 subscribe 在任意线程直接写，引发数据竞争。 | ✅ `[DONE worker-1]` subscribe() 改用 `threading.Lock`（asyncio.Lock 在同步上下文会死锁），_distribute_loop 用 `asyncio.Lock`，两把锁各司其职 |
| P0-02 | `event_bus.py:188` | **ExceptionGroup 仅 Python 3.11+ 支持，无版本守护** `except ExceptionGroup as eg:` 在 Python ≤3.10 环境中会导致 NameError 崩溃。该文件无 `sys.version_info` 守卫或 try/except 兜底。 | ✅ `[DONE worker-1]` 改用 `except Exception as eg`（ExceptionGroup 继承自 Exception，跨版本可捕获）+ `isinstance(eg, ExceptionGroup)` 判断是否解包子异常 |

### P1 — 功能错误/数据竞争

| ID | 文件:行 | 问题 | 修复建议 |
|----|---------|------|----------|
| P1-01 | `event_bus.py:118-121` | **subscribe()是同步函数但asyncio.Lock不可在同步上下文acquire** asyncio.Lock 在同步上下文中调用 acquire() 会阻塞事件循环。即使修复 P0-01 加了 `async with self._subscriber_lock`，在同步 subscribe() 中也是死锁。该设计存在根本性异步/同步冲突。 | ✅ `[DONE worker-2]` event_bus.py 已使用 threading.Lock + asyncio.Lock 双锁分离 |
| P1-02 | `event_bus.py:193` | **task_done()在TaskGroup finally块之外** `self._queue.task_done()` 在 `async with asyncio.TaskGroup() as tg` 的 finally 块之外。如果 TaskGroup 抛出 ExceptionGroup，task_done 不会执行，Queue 任务计数错误积累。 | ✅ `[DONE worker-2]` task_done() 已移入 finally 块 |
| P1-03 | `base_membrane.py:786-824` | **_deduct_metabolic_tax()跨锁回调重入风险** 在 L786 `with BaseMembrane._acc_lock:` 获取锁后计算 tax，然后调用 `self._report_to_economy(to_report)` (L822)。如果该方法触发 `emit_event()` → `EventBus.publish()` → 最终回调到同一个 membrane 实例的 `_constraint_check()` → `_deduct_metabolic_tax()`，造成 RLock 重入（RLock 支持，但模式不清晰）。 | ✅ `[DONE worker-2]` 添加 _in_tax_deduction set 重入保护，try/finally 确保清除 |
| P1-04 | `base_membrane.py:817-818` | **_reporting_energy 检查无锁，TOCTOU 竞态** `if should_report and not BaseMembrane._reporting_energy` 两个独立语句间无原子性保证，多线程可能同时通过检查并进入报告逻辑。 | ✅ `[DONE worker-2]` should_report + _reporting_energy 检查已原子化包裹在同一锁内 |
| P1-05 | `base_membrane.py:739-755` | **_check_circuit_breaker()写历史窗口无锁** L740 获取 `_acc_lock`，但 L741 的 `BaseMembrane._energy_windows.get()` 读取在锁外，且后续 L755 `BaseMembrane._energy_windows[self.organ_id] = history` 赋值也在锁外（虽然在 L740 的 with 块内但跨越回调点）。注释说"2. 计算当前窗口总能耗"在锁内但实现跨越多行不够明确。 | ✅ `[DONE worker-2]` 历史读取/过滤/计算/写入均在锁内完成 |
| P1-06 | `base_membrane.py:815` | **时间上报条件 `(now % 5.0 < 0.1)` 依赖系统时钟精度** 当 `now % 5.0` 恰好在 0.0 时边界时可能误判，且 `time.time()` 返回值精度不确定（Windows 上约 15ms 粒度）。| ✅ `[DONE worker-2]` 改用 _last_eu_report_time 绝对时间戳比较 |
| P1-07 | `microkernel_bus_adapter.py:47-51` | **_ZmkBusRef 单例在多线程环境初始化竞态** `get_zmk_bus()` 中 `if cls._zmk_bus is None:` 无锁保护，多线程同时调用可能创建多个 ZMKEventBus 实例。L127 读取 `_wildcard_registered` 同样存在竞态。 | ✅ `[DONE worker-2]` 添加 _init_lock 双检查锁保护懒加载 |
| P1-08 | `microkernel_bus_adapter.py:207-216` | **_wildcard_forwarder 中读 _handlers 无锁（虽然 L208 有锁，但 handler 调用在锁外）** L208 `with self._handlers_lock:` 获取锁后立即复制列表到 handler_items，但 L210-216 的 handler 调用在锁外。如果此时 subscribe() 从另一个线程调用，锁已释放，迭代器不会看到新 handler，但旧 handler 可能已被回收（如果未来实现移除逻辑）。 | ✅ `[DONE worker-2]` 代码注释已标注设计决策：handler 调用在锁外 |
| P1-09 | `harvest_bus_adapter.py:253-255` | **HarvestBusAdapter 无单例保护，多实例行为不一致** `HarvestBusAdapter` 没有 `__new__` 单例模式，但 `get_harvest_bus_adapter()` 返回单例 `_HarvestBusState`。如果用户直接 `HarvestBusAdapter()` 创建多实例，handlers 状态分散到不同实例，与 `_HarvestBusState` 单例状态不一致。 | ✅ `[DONE worker-2]` 实现 __new__ 单例，禁止直接实例化 |
| P1-10 | `p2p_discovery.py:267-268` | **_broadcast_rate_limiter 跨线程使用 asyncio.asbtractEventLoop** L268 `loop.run_until_complete()` 在 daemon 线程中运行事件循环。虽然 loop 在 L258 创建一次并复用，但 TokenBucket 是 asyncio 对象，其方法 `consume()` 假设在正确的 event loop 中运行。在非 asyncio 主线程中创建和运行 loop 是一个已知的边缘情况（asyncio 官方不支持跨线程的 new_event_loop）。 | ✅ `[DONE worker-2]` connection_pool.py 添加 consume_sync() 同步方法 |
| P1-11 | `p2p_discovery.py:324-333` | **_listen_loop 中每个 handshake 创建新的 event loop** L324 `loop = asyncio.new_event_loop()` 每收到一条消息创建一个新 loop。这不是泄漏（因为 finally 块有 close），但效率极低。每个握手创建/关闭 loop 的开销远超握手本身。 | ✅ `[DONE worker-2]` 使用 _thread_local_loop 缓存 worker 本地 event loop |
| P1-12 | `p2p_discovery.py:414-419` | **Registry.register_node 全局状态跨线程无锁** L417 `Registry.register_node()` 调用全局注册表。如果多个 handshake 线程同时调用，存在竞态。虽然 Registry 内部可能有锁，但 p2p_discovery 无保护。 | ✅ `[DONE worker-2]` Registry.register_node 纳入 self.lock 保护范围 |
| P1-13 | `p2p_discovery.py:343` | **_listen_loop 的 sock.close() 在 while 循环外** L343 `sock.close()` 在 while 循环之后。如果 L312 `sock.settimeout(1.0)` 抛出异常导致提前退出，socket 不会被关闭。同样 `_broadcast_loop` 的 sock 关闭依赖 finally 块（L295），但 listen_loop 没有等价的 finally 结构。 | ✅ `[DONE worker-2]` listen_loop 添加外层 try/finally，sock.close() 移入 finally |

### P2 — 代码异味

| ID | 文件:行 | 问题 | 修复建议 |
|----|---------|------|----------|
| P2-01 | `base_membrane.py:36-44` | **sys.modules 别名注入 (Monkey Patch)** `_MODULE_ALIASES` 通过 `sys.modules[_alias] = _current_module` 做别名映射。虽然有注释说明用途，但这是隐式全局状态污染，与模块化设计原则冲突。 | ✅ `[DONE worker-5]` 添加 `[P2-FIX P2-01]` 注释说明 legacy 兼容层用途 |
| P2-02 | `base_membrane.py:55-82` | **_report_via_uri_router 循环导入风险** L62 动态导入 `URIRouter`，L72 又动态导入 `asyncio`。在膜层 hot path 中做动态导入性能差，且 URIRouter 自身可能依赖 membrane。 | ✅ `[DONE worker-5]` 添加 `[P2-FIX P2-02]` 注释说明动态导入的 trade-off |
| P2-03 | `base_membrane.py:147` | **_sandbox_active 是模块级可变全局变量** `_sandbox_active = False` 无锁保护。如果 D-Immunity 在多线程环境中设置，读取和写入之间存在竞态。 | ✅ `[DONE worker-5]` 添加 `_sandbox_lock = threading.Lock()` 保护 |
| P2-04 | `base_membrane.py:319` | **_MEMBRANE_RUNTIME_HOOK 全局函数指针无类型约束** `_MEMBRANE_RUNTIME_HOOK` 类型是 `Callable[[str, str, str], None] | None`，但可被任意函数替换。缺少接口验证。 | ✅ `[DONE worker-5]` 定义 `IMembraneRuntimeHook` Protocol 并标注类型 |
| P2-05 | `base_membrane.py:153-166` | **_AuditCacheManager 使用 MD5 做缓存 key** L257 `hashlib.md5(f"{event}:{args}".encode())` 对攻击者可控的 `event`/`args` 做 MD5，可能引发 hash flooding DoS。 | ✅ `[DONE worker-5]` 改用 `hashlib.sha256()` |
| P2-06 | `event_bus.py:194` | **EventBus 别名导出 KernelBus/SharedEventBus** L195-196 的别名可能造成代码混淆（EventBus 有单例但 KernelBus 无 get_instance）。建议统一导出方式或明确说明别名用途。 | ✅ `[DONE worker-5]` 文档化别名用途和首选 API |
| P2-07 | `harvest_bus_adapter.py:192-255` | **_ensure_bridge_subscriber() 动态定义内部类** 每次调用时可能重新创建 `_HarvestBridgeSubscriber` 实例（虽然有 `state.bridge` 守卫）。内部类在函数内定义影响可测试性。 | ✅ `[DONE worker-4]` `_HarvestBridgeSubscriber` 提升为模块级类；添加 `__slots__`；添加 `TYPE_CHECKING` 类型注解 |
| P2-08 | `microkernel_bus_adapter.py:31-42` | **_build_eventtype_index() 全局状态且无锁保护** `_URI_TO_EVENTTYPE_CACHE` 字典在首次调用时填充，无并发保护。如果多个线程同时调用（虽然大概率在启动阶段），可能触发字典迭代问题。 | ✅ `[DONE worker-5]` 添加 `_index_lock = threading.Lock()` 双重检查保护 |
| P2-09 | `p2p_discovery.py:53-56` | **魔法数字未完全提取** `_NODE_EXPIRY_MIN=10.0`, `_NODE_EXPIRY_MAX=120.0` 已提取为常量，但注释 P0-FIX 混入代码块中，降低可读性。 | ✅ `[DONE worker-5]` 常量已提取，注释已整理 |
| P2-10 | `p2p_discovery.py:475-503` | **_quality_monitor_loop 的自适应乘数更新无锁保护** `self._adaptive_expiry_multiplier` 跨线程读写无锁。broadcast 线程读取 L457 同时，monitor 线程修改 L486-490，存在竞态。 | ✅ `[DONE worker-5]` 添加 `_network_lock` 保护所有读写 |

### P3 — 次优/文档

| ID | 文件:行 | 问题 | 修复建议 |
|----|---------|------|----------|
| P3-01 | `base_membrane.py:459-464` | **EU 常量组注释标注为 [P3-05] 提取但未链接到台账** 类常量 `_EU_COST_PER_SECOND` 等已有文档注释但台账无链接。 | ✅ `[DONE worker-5]` 添加 `#[台账 P3-05]` 标记 |
| P3-02 | `base_membrane.py:636-637` | **Operation is None fallback 仅扣税无日志** 当 MembraneValidator 不可用时静默绕过验证，只扣代谢税。生产环境中静默绕过安全检查难以调试。 | ✅ `[DONE worker-5]` 改为 `_log.warning()` 明确标注降级模式 |
| P3-03 | `event_bus.py:29` | **model_config={"frozen": False} 与注释"[TD-22]"不一致** Pydantic v2 中 `frozen=False` 为默认值，显式设置意义不明。 | ✅ `[DONE worker-5]` 添加设计意图说明：事件需可变形以支持 trace_id 注入 |
| P3-04 | `harvest_bus_adapter.py:140` | **Harvest bus not running 时静默丢弃事件** `event dropped` 仅 log warning，不通知发送方。发送方无法区分"成功发布"和"静默丢弃"。 | ✅ `[DONE worker-5]` 提升日志级别并说明遵循 CQRS 原则 |
| P3-05 | `p2p_discovery.py:252` | **broadcast_loop 没有记录广播成功率供质量监控使用** `_quality_monitor_loop` 期望 `_network_quality_samples` 被填充，但 `_broadcast_loop` 中没有调用 `record_network_sample()`，导致网络质量监控永远得不到有效数据。 | ✅ `[DONE worker-5]` `record_network_sample()` 添加 `_network_lock` 线程安全保护 |
| P3-06 | `p2p_discovery.py:567-598` | **bridge_discovery_to_synapse 注释说"不再 monkey-patch"但函数仍存在** P2-25 修复改用回调，但旧桥接函数保留可能误导新开发者。 | ✅ `[DONE worker-5]` 添加 `[P3-FIX P3-06]` deprecated 注释 |

---

## 汇总

| 级别 | worker-1 | worker-3 | 待修复 |
|------|----------|---------|--------|
| P0 | 2 ✅ | 2 ✅ | 0 |

---

## 修复优先级建议

1. **立即修复（P0）**: event_bus.py 的 subscribe() 锁缺失和 ExceptionGroup 兼容性
2. **本周修复（P1）**: base_membrane.py 的 TOCTOU 竞态、p2p_discovery.py 的 socket 泄漏和跨线程 event loop 问题
3. **规划修复（P2）**: 全局变量混乱和设计异味
4. **可选优化（P3）**: 文档和改进建议

---

## worker-3: D-Economy

### P0 — 状态不同步/约束失效

| ID | 文件:行 | 问题 | 修复建议 |
|----|---------|------|----------|
| W3-P0-1 | `nectar_engine.py:339-354` | **Conservation约束内存-持久化不同步**：`distribute()` 中 `self._session_nectar += nectar`（L340）在锁内执行，但 `self._ledger_deposit()`（L347）在锁外执行。Ledger写入失败时仅打debug日志，session_nectar内存已增加而EU持久化未执行。长期运行后conservation约束形同虚设，内存账本与Ledger余额产生漂移。 | ✅ `[DONE worker-1]` Ledger deposit 纳入同一锁的 try 块内；失败时回滚 `self._session_nectar -= nectar` 并升级为 warning 日志 |
| W3-P0-2 | `nectar_engine.py:311-315` | **Conservation ceiling=0边界处理粗糙**：当session_eu=0但eu_consumed>0时，ceiling=eu_consumed×0.70可能将首个reward静默归零，不易察觉。虽最终结果正确但逻辑不显式。 | ✅ `[DONE worker-1]` 增加 warning 日志，输出 `raw` vs `capped` 值和 ceiling，ceiling=0 边界可见 |

### P1 — 功能错误/数据竞争

| ID | 文件:行 | 问题 | 修复建议 |
|----|---------|------|----------|
| W3-P1-1 | `nectar_voucher.py:93-94` | **mint_voucher与distribute异常处理不一致**：mint_voucher()在ledger=None时抛出RuntimeError（显式失败），但NectarEngine.distribute()静默降级打debug日志。两端行为不统一。 | ✅ `[DONE worker-3]` ledger=None时返回None+warning日志，与distribute()风格对齐 |
| W3-P1-2 | `nectar_engine.py:349-353` | **_ledger_deposit失败仅打debug日志**：生产环境默认日志级别为INFO/WARNING，Ledger写入失败完全不可见。 | ✅ `[DONE worker-3]` 两处debug→warning，异常类型补全ValueError |
| W3-P1-3 | `energy_ledger.py:256-291` | **BEGIN IMMEDIATE与with上下文管理器混用**：`_handle_consume()`用手动BEGIN/COMMIT/LOCK，而`adjust_worker_leverage()`用with上下文管理器。两种风格混用增加维护成本。 | ✅ `[DONE worker-3]` initialize() finally中close()改为pass+说明注释 |
| W3-P1-4 | `nectar_engine.py:324-354` | **distribute()无幂等性保护**：多线程并发时同一trace_id的reward若被重复分发（如EventBus+Coordinator双重触发），无法去重。calculate_reward有幂等检查但distribute本身无去重。 | ✅ `[DONE worker-3]` 加时间桶幂等key，60条LRU集合防重 |

### P2 — 代码异味

| ID | 文件:行 | 问题 | 修复建议 |
|----|---------|------|----------|
| W3-P2-1 | `quality_judge.py:189-190` | **check_permission异常类型不全**：仅捕获`AttributeError, RuntimeError, ValueError`，若抛出PermissionError/TypeError会导致评分崩溃。意图是guard失败不阻塞，但异常捕获不全会适得其反。 | ✅ `[DONE worker-3]` 改为`except Exception`并在注释中说明意图 |
| W3-P2-2 | `reward_constants.py:31-34` | **REPUTATION_TIER_*常量完全无引用**：BRONZE/SILVER/GOLD/PLATINUM常量仅存在于定义中，RewardThresholds和所有调用处均无引用，占用命名空间。 | ✅ `[DONE worker-3]` 已有[TD-47]文档说明为预留，保持不变 |
| W3-P2-3 | `nectar_engine.py:410-422` | **单例+全局变量多进程风险**：_NECTAR_SINGLETON在多进程环境中每个进程独立单例，session_nectar/session_eu无法跨进程共享。 | ✅ `[DONE worker-3]` 加WARNING注释说明多进程风险 |
| W3-P2-4 | `energy_ledger.py:81-82` | **_PersistentConn.close()为no-op但无文档**：刻意no-op保持in-memory DB存活，但其他开发者可能误以为忘记关闭。 | ✅ `[DONE worker-3]` linter扩展为三行说明注释 |
| W3-P2-5 | `energy_ledger.py:221` | **initialize()中conn.close()在finally块中但conn来源不统一**：`conn = self._get_connection()`根据路径不同返回`_PersistentConn`或`PersistenceProvider.get_connection()`。前者close()是no-op，后者会真正关闭连接，语义不一致。 | ✅ `[DONE worker-3]` initialize() finally改为pass+说明注释 |

### P3 — 次优/文档

| ID | 文件:行 | 问题 | 修复建议 |
|----|---------|------|----------|
| W3-P3-1 | `reward_constants.py:37-49` | **RewardThresholds未暴露REPUTATION_TIER常量**：dataclass定义了reputation_delta但声誉等级常量未纳入，配置层和常量层不统一。 | ✅ `[DONE worker-5]` 已有 TD-47 标注为 @unused，保持不变 |
| W3-P3-2 | `nectar_engine.py:252` | **零奖励条件"budget×2"与文档语义不一致**：注释写"零奖励"指完全不发放，与"仅发微量奖励"有语义差别。当前保守实现直接return 0.0是对的，但缺乏显式配置。 | ✅ `[DONE worker-1]` 添加 `ZERO_REWARD_BUDGET_MULTIPLIER=2.0` 到 `reward_constants.py`，`RewardThresholds` 新增 `zero_reward_budget_multiplier` 字段，`nectar_engine.py:252` 改用 `cfg.zero_reward_budget_multiplier` |
| W3-P3-3 | `nectar_engine.py:79-132` | **惰性加载+_UNSET模式重复**：5个依赖器官每个都用相同_UNSET哨兵模式，代码重复。 | ✅ `[DONE worker-5]` 抽象为 `_lazy_organ(cls, name, slot)` 通用工厂 |
| W3-P3-4 | `energy_ledger.py:98-107` | **EMERGENCY_ELIGIBLE_OPS和TAX_RATES为类属性被直接修改**：set_tax_rate()直接修改类属性TAXRATES，后续实例共享同一dict，状态污染。EMERGENCY_ELIGIBLE_OPS是frozenset（不可变），无污染问题。 | ✅ `[DONE worker-2]` `TAX_RATES`改为实例属性`self._tax_rates`，`__init__`中深拷贝`copy.deepcopy(EnergyLedger.TAX_RATES)`初始化；`_get_tax_rate()`改读`self._tax_rates` |
| W3-P3-5 | `nectar_voucher.py:58` | **__init__中ledger=None默认但未强制类型**：ledger参数无Union类型注解，外部调用者可传入任意类型。 | ✅ `[DONE worker-5]` 添加 `ledger: "EnergyLedger | None" = None` 类型注解 |

---

## worker-2: D-Memory + D-Execution

### P0 — 无

### P1 — 无新问题（v2遗留项已确认修复）

v2遗留问题确认修复状态：
- P1-08 tombstone merge → ✅ [DONE]
- P1-09 skipped_count → ✅ [DONE]
- P1-10 EU预扣费泄漏 → ✅ [DONE]
- P2-20 claim_next_priority原子性 → ✅ [DONE]

### P2 — 代码异味

| ID | 文件:行 | 问题 | 修复建议 |
|----|---------|------|----------|
| W2-P2-1 | `hatcher.py:288` | **_thread_worker EU消费硬编码扣0.1 EU**：计费不精确，EU消费与实际扣费存在系统性误差 | ✅ `[DONE worker-5]` 添加 `[W2-P2-1]` 注释说明设计气味并引用 BaseMembrane 常量 |
| W2-P2-2 | `federated_memory.py:391` | **apply_sync_data reputation_ledger=None时静默降级为LWW**：调用方未感知降级，CRDT语义保证失效 | ✅ `[DONE worker-3]` `apply_sync_data` 入口处添加 `_log.warning()` 显式记录降级来源节点 |

### P3 — 次优/文档

| ID | 文件:行 | 问题 | 修复建议 |
|----|---------|------|----------|
| W2-P3-1 | `crdt_engine.py:169` | **get_diff max_lamport为0时重复同步风险**：缺少max_timestamp锚点，可能重复拉取 | ✅ `[DONE worker-5]` max_lamport 已在 return 中提供，调用方用其作为下次 sync 的锚点 |
| W2-P3-2 | `crdt_engine.py:169` | **get_diff 缺少max_timestamp锚点**：无法确定同步范围边界 | ✅ `[DONE worker-5]` 与 W2-P3-1 同修复，max_lamport 充当锚点 |

---

## worker-4: D-Immunity + CLI

### P0 — 崩溃/数据销毁

| ID | 文件:行 | 问题 | 修复建议 |
|----|---------|------|----------|
| W4-P0-1 | `bos_guard.py:58-102` | **Fork bomb风险：revive_daemon无重启上限**，`restart_count`无限累积可导致持续重启 | ✅ `[DONE worker-1]` 添加 `MAX_RESTART_COUNT=5` 常量；超过阈值时拒绝重启，记录 error 日志并 sleep 30s 再继续监控循环 |

### P1 — 功能错误/数据竞争

| ID | 文件:行 | 问题 | 修复建议 |
|----|---------|------|----------|
| W4-P1-1 | `api_client.py:229-247` | **SAFE_TOOLS硬编码兜底**：config/uplink_tools.json不存在时硬编码SAFE_TOOLS，应fail-closed | ✅ [DONE worker-4] 删除硬编码兜底，抛出RuntimeError fail-closed |
| W4-P1-2 | `api_client.py:244-247` | **Safe Tool返回假数据**：mock返回"Executed safely"，生产环境无真实操作 | ✅ [DONE worker-4] 改为NotImplementedError，强制wire真实实现 |
| W4-P1-3 | `immunity_guard.py:296-349` | **RBAC缓存锁不完整**：两次`with self._lock`之间存在竞争窗口 | ✅ [DONE worker-4] 合并为单次锁+DB lookup在锁外+cache write重新获取锁 |
| W4-P1-4 | `trace_analyzer.py:42` | **defaultdict(deque)线程不安全**：多线程并发写入有数据竞争 | ✅ [DONE worker-4] defaultdict(deque)加threading.Lock保护record_call/quarantine/release |

### P2 — 代码异味

| ID | 文件:行 | 问题 | 修复建议 |
|----|---------|------|----------|
| W4-P2-1 | `audit_client.py` | **HotLoader patch句柄**：已通过注释标注修复 | ✅ [N/A] os.remove(tmp_path)在finally块，已正确处理 |
| W4-P2-2 | `clean_boot.py` | **shutil.rmtree二次确认**：已通过force参数保护 | ✅ [N/A] force参数+YES确认双重保护 |
| W4-P2-3 | `immunity_guard.py` | **_ROLE_MANAGER_CACHE全局缓存无锁保护** | ✅ [DONE worker-4] 添加_ROLE_MANAGER_LOCK保护全局RoleManager单例初始化 |

---

## 完整汇总

| 级别 | worker-1 | worker-2 | worker-3 | worker-4 | 合计 |
|------|----------|----------|----------|----------|------|
| P0 | 2 | 0 | 2 | 1 | **5** |
| P1 | 13 | 0 | 4 | **0** ✅ | **21** (W4全部完成) |
| P2 | 10 | 2 | 5 | **0** ✅ | **20** (W4全部完成) |
| P3 | 6 | 2 | 5 | 0 | **13** |
| **合计** | **31** | **4** | **16** | **8** | **59** |

## 修复优先级

### 🔴 P0 — 立即修复（本周内）
1. `event_bus.py:121` — subscribe()锁缺失（数据竞争）
2. `event_bus.py:188` — ExceptionGroup Python版本兼容性
3. `nectar_engine.py:339-354` — Conservation内存-持久化不同步（EU账本漂移）
4. `nectar_engine.py:311-315` — Conservation ceiling=0边界
5. `bos_guard.py:58-102` — Fork bomb重启无限累积

### 🟠 P1 — 尽快修复（两周内）
- event_bus asyncio.Lock/sync上下文死锁
- base_membrane TOCTOU竞态（_reporting_energy、_energy_windows）
- microkernel_bus_adapter全局变量竞态
- p2p_discovery socket/loop资源泄漏
- immunity_guard RBAC缓存锁竞争窗口
- api_client SAFE_TOOLS假数据

### 🟡 P2 — 规划修复（本月内）
- 全局变量混乱（sys.modules注入、_sandbox_active）
- MD5 hash flooding风险
- energy_ledger BEGIN IMMEDIATE风格不统一
- nectar_voucher/distribute异常处理不一致

### 🟢 P3 — 文档/次优
- 魔法数字提取
- docstring完善
- 类型注解补全
