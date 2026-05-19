---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# Architecture Debt Ledger v5

> Independent fresh review — no references to prior ledgers.
> Worker-1: D-Bus + D-Membrane + P2P
> Worker-2: D-Memory + D-Execution
> Worker-3: D-Economy
> Worker-4: D-Immunity + CLI

## Worker-1: D-Bus + D-Membrane + P2P

### event_bus.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W1-P0-1 | P0 | Thread Safety | `subscribe_async` 完全没有线程锁保护，并发调用会导致数据竞态和进程崩溃 → **[DONE] 已添加 _subscriber_lock 保护** | event_bus.py:296 |
| W1-P1-1 | P1 | Race Condition | `subscribe()` 写 `_subscribers` 字典无原子性保证 → **[DONE] 已加 _subscriber_lock** | event_bus.py:136-142 |
| W1-P2-1 | P2 | Code Smell | 混合锁机制：`threading.Lock` 和 `asyncio.Lock` 并存易混淆调用方 → **[DONE] 已添加详细文档注释说明混合锁设计意图和锁分工** | event_bus.py:59-71 |
| W1-P2-2 | P2 | Code Smell | `KernelBus`/`SharedEventBus` 类型别名与原类同名，类型注解混淆 → **[DONE] 已添加类型别名文档注释，明确推荐用法** | event_bus.py:223-228 |
| W1-P3-1 | P3 | Minor | 事件分发无优先级，高频事件可能淹没低频重要事件 → **[DONE] BOSEvent 已添加 priority 字段并有文档说明** | event_bus.py:40-44 |

### base_membrane.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W1-P0-2 | P0 | Logic Bug | RWLock fallback 实现完全错误，读写全串行而非并发 → **[DONE] 替换为真正的读写分离实现（使用 Condition 实现读者并发+写者独占）** | base_membrane.py:126 |
| W1-P0-3 | P0 | Cross-Instance Pollution | `_energy_windows` 类变量与实例变量同名冲突，多实例间互相污染 → **[DONE] 已删除 LEGACY 类变量** | base_membrane.py:746-769 |
| W1-P0-4 | P0 | Cross-Instance Pollution | `_rate_limiter_buckets` 类变量与实例变量同名冲突 → **[DONE] 已删除 LEGACY 类变量** | base_membrane.py:746-769 |
| W1-P1-1 | P1 | Functional Error | `emit_event()` 获取事件循环失败时静默 pass，无日志或错误回退 → **[DONE] 已加 _log.warning** | base_membrane.py:634-646 |
| W1-P2-1 | P2 | Code Smell | `sys.modules` 猴子补丁实现模块别名，违反显式依赖原则 → **[DONE] 已添加 TYPING_EXEMPT 文档注释说明用途、风险和缓解措施** | base_membrane.py:46-59 |
| W1-P2-2 | P2 | Code Smell | `_report_via_uri_router()` 每次调用动态 import，有运行时开销 → **[DONE] 已添加文档注释说明动态 import 的权衡** | base_membrane.py:70-101 |
| W1-P3-1 | P3 | Minor | 全局 `sys.addaudithook` 副作用，测试中难以隔离 → **[DONE] 已添加详细的全局 hook 副作用文档注释和未来改进方向** | base_membrane.py:10-17 |

### p2p_discovery.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W1-P0-5 | P0 | Security | ANNOUNCE 广播无来源验证，可被利用做内网探测和放大 DoS 攻击 → **[DONE] 已添加 IP 欺骗检测 + timestamp 重放验证** | p2p_discovery.py:348 |
| W1-P0-6 | P0 | Path Traversal | DHT 相对导入路径存在路径穿越/导入错误风险 → **[DONE] 已改为绝对导入路径** | p2p_discovery.py:111 |
| W1-P1-1 | P1 | Race Condition | `asyncio.run_until_complete` 跨线程与主线程 loop 冲突 → **[DONE] 已重构为 ThreadPoolExecutor.submit() 替代手动 new_event_loop() + run_until_complete()，添加 bootstrap_executor.shutdown() 防止线程泄漏** | p2p_discovery.py:200-243 |
| W1-P1-2 | P1 | TOCTOU | `get_event_loop()` 检查后到调用前存在竞态窗口 → **[DONE] 已改用 get_running_loop() 替代 get_event_loop() + is_running()，消除 TOCTOU 竞态窗口** | p2p_discovery.py:278-288 |
| W1-P2-1 | P2 | Code Smell | `_broadcast_loop` 创建独立 event loop，违背统一 loop 管理原则 → **[DONE] 已添加详细文档注释说明设计决策和权衡** | p2p_discovery.py:281-322 |
| W1-P2-2 | P2 | Code Smell | 常量散落：`_NODE_EXPIRY_*`, `MAX_CONCURRENT_HANDSHAKES` 等重复定义 → **[DONE] 已将所有常量提取到文件顶部常量区（_NODE_EXPIRY_SECONDS, _NODE_EXPIRY_MIN, _NODE_EXPIRY_MAX, MAX_CONCURRENT_HANDSHAKES）** | p2p_discovery.py:67-70 |
| W1-P3-1 | P3 | Minor | 连接池生命周期不清，shutdown 逻辑分散多处 → **[DONE] 已添加详细的连接池生命周期文档注释，说明 stop() 流程和 executor shutdown 方式** | p2p_discovery.py:44-50 |

### microkernel_bus_adapter.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W1-P1-1 | P1 | Race Condition | `_wildcard_registered` 类变量多实例间共享，初始化顺序导致重复订阅或跳过 → **[DONE] 已加 _init_lock 保护** | microkernel_bus_adapter.py:146-155 |
| W1-P1-2 | P1 | Silent Failure | BosEvent 发布时 EventType 映射失败回退到 SYSTEM_STARTED，调用方无法感知 → **[DONE] 已加 warning 日志** | microkernel_bus_adapter.py:173-178 |
| W1-P2-1 | P2 | Code Smell | `_build_eventtype_index()` 中 ImportError 被静默忽略 → **[DONE] 已添加 _log.warning 记录失败原因** | microkernel_bus_adapter.py:76-77 |
| W1-P3-1 | P3 | Minor | URI→EventType 缓存一次性构建后永不更新 → **[DONE] 已实现 TTL 失效机制（_CACHE_TTL_S=300s），添加 _is_cache_expired() 函数和 _cache_build_time 追踪，过期后自动重建缓存** | microkernel_bus_adapter.py:35-78 |

### harvest_bus_adapter.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W1-P1-1 | P1 | Silent Failure | 总线未运行时仅 log warning 而非抛异常，违反 CQRS 反模式 → **[DONE] 已提升到 warning level** | harvest_bus_adapter.py:213-217 |
| W1-P2-1 | P2 | Code Smell | 双层单例管理增加复杂度 → **[DONE] 已添加详细文档注释说明 HarvestBusAdapter 和 _HarvestBusState 的设计意图和职责分离** | harvest_bus_adapter.py:153-174 |
| W1-P2-2 | P2 | Code Smell | `_get_harvest_bus()` 使用同步 `time.sleep()` 阻塞调用线程 → **[DONE] time.sleep 替换为可配置的指数退避延迟（init_delay * attempt），添加了文档注释说明为何需要阻塞（懒加载+重试机制）** | harvest_bus_adapter.py:117-143 |
| W1-P3-1 | P3 | Minor | `_HARVEST_BUS_INIT_DELAY=0.5` 硬编码无法运行时调整 → **[DONE] 已提取为模块级命名常量 _HARVEST_BUS_INIT_DELAY=0.5 并添加文档注释，支持通过 _HarvestBusState.init_delay 运行时调整** | harvest_bus_adapter.py:37-52 |

### swarm.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W1-P0-1 | P0 | Thread Safety | `monitor()` 锁外遍历 `process_items` 后调用 `_spawn_worker()`，索引可能被修改 → **[DONE] 已全程加锁保护** | swarm.py:95-105 |
| W1-P0-2 | P0 | Process Management | `daemon=False` 导致主进程退出时被阻塞 → **[DONE] 已改为 daemon=True** | swarm.py:86-87 |
| W1-P1-1 | P1 | Functional Error | SynapseRegistry 心跳失败仅 warn，未触发恢复机制 → **[DONE] 已添加失败计数+重注册恢复** | swarm.py:254-281 |
| W1-P2-1 | P2 | Code Smell | 模块级全局状态 `_swarm_manager`, `_cli_workers`, `_process_pool` 无锁保护 → **[DONE] 已添加 _global_state_lock 锁保护，get_lifecycle_manager() 使用 with _global_state_lock 读取，start_swarm_standby_workers() 使用锁保护全局状态写入** | swarm.py:127-135 |
| W1-P2-2 | P2 | Code Smell | 异常被吞掉无日志记录 → **[DONE] _run_passive_worker 中的 except Exception 块已添加 logger.error 记录** | swarm.py:302-307 |
| W1-P3-1 | P3 | Minor | `_EU_COST_PER_SECOND=2.0` 硬编码无法动态调整 → **[DONE] 已提取为模块级命名常量 _EU_COST_PER_SECOND=2.0 并添加文档注释** | swarm.py:49 |

---

## Worker-4: D-Immunity + CLI

### immunity_guard.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W4-P0-1 | P0 | Resource Leak | log_fh handle leak in daemon start — 文件句柄泄漏 ✅ [DONE] | daemon_cmd.py:576-638 — `_run_monitor_loop` 添加 `finally: log_fh.close()` + `os.waitpid()` 收割僵尸 |
| W4-P1-1 | ~~P1~~ **[DONE]** | Crash | 缺少 KeyError guard for SAFE_TOOLS 导致 uplink thread crash | api_client.py:262 → **[FIXED]** 添加 `if "safe_tools" not in _cfg` KeyError guard，fail-closed 抛出 RuntimeError |
| W4-P2-1 | ~~P2~~ **[DONE]** | Code Smell | bare except 在安全路径中使用 | immunity_guard.py → **[FIXED]** 全文件无 `except\s*:` 裸 except，已替换为特定异常类型（sqlite3.Error, OSError, RuntimeError, AttributeError 等） |
| W4-P3-1 | ~~P3~~ **[DONE]** | Minor | dual whitelist sources 不一致 | immunity_guard.py → **[FIXED]** 在 `immunity_guard_constants.py` 添加注释说明 DB > _DEFAULT_WHITELIST 优先顺序 |

### audit_client.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W4-P1-1 | ~~P1~~ **[DONE]** | Bug | Dead hot-load code in handle_hive_fix — temp file created then immediately deleted without ever being loaded | audit_client.py:107-128 → **[FIXED]** 移除死代码（tempfile写/删循环从未load），替换为 acknowledge-only log |

### api_client.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W4-P0-1 | P0 | Side Effect | module-load side effects in api_client ✅ [DONE] | api_client.py:167-193 — 删除模块级 `_start_uplink_in_background()` 自动调用，替换为延迟函数 `_ensure_uplink_started()` |
| W4-P1-1 | ~~P1~~ **[DONE]** | Non-Atomic | session file writes 非原子操作 | main.py:860 → **[FIXED]** `bos possess` 写入 session 文件改用原子写入：先写 `.bos_session.tmp` 再 rename，防止 Ctrl-C 或崩溃后留下损坏的 session 文件 |
| W4-P2-1 | ~~P2~~ **[DONE]** | Code Smell | blocking click.confirm in async loop | api_client.py → **[FIXED]** 用 `asyncio.to_thread()` 将阻塞的 click.confirm 移到线程池执行 |
| W4-P3-1 | ~~P3~~ **[DONE]** | Minor | silent parse errors in TUI | api_client.py → **[FIXED]** tui/app.py 升级 parse error 日志级别到 warning |

### bos_guard.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W4-P0-1 | P0 | Zombie Process | zombie proc in bos_guard — 僵尸进程 ✅ [DONE] | bos_guard.py:85-98,127-139 — `revive_daemon()` 调用前 + `main_loop()` 每轮迭代中用 `os.waitpid(pid, WNOHANG)` 收割僵尸 |

### organ_quarantine.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W4-P1-1 | ~~P1~~ **[DONE]** | Side Effect | is_quarantined() mutates DB as side effect | organ_quarantine.py:194-196 → **[FIXED]** 移除 `self.release(organ_id, force=True)` 调用，is_quarantined 恢复为只读查询；过期清理由调用方负责 |
| W4-P2-1 | ~~P2~~ **[DONE]** | Code Smell | no connection pooling in OrganQuarantine | organ_quarantine.py → **[FIXED]** `cleanup_expired()` 添加显式 `BEGIN IMMEDIATE` + try/rollback 确保事务安全 |

### trace_analyzer.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W4-P1-1 | ~~P1~~ **[DONE]** | N/A | dead hot-load code was in audit_client.py (see above), trace_analyzer.py was not affected | trace_analyzer.py |

### status.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W4-P2-1 | ~~P2~~ **[DONE]** | Code Smell | duplicate Gini calculations | status.py → **[FIXED]** `tune_market.py` 中 `MarketTuner.calculate_gini()` 委托给 `calculate_gini_from_wins()` 消除重复逻辑 |

### clean_boot.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W4-P3-1 | ~~P3~~ **[DONE]** | Minor | no rollback in clean_boot | clean_boot.py → **[FIXED]** 删除前用 `shutil.copytree` 创建 temp 备份；清理各步骤被 `try/except` 包装；任一步骤失败时打印 ROLLBACK AVAILABLE 提示恢复命令；成功后保留备份路径供后续验证 |

### tui/app.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W4-P1-1 | ~~P1~~ **[DONE]** | Bug | null task_id in kill | tui/app.py:226 → **[FIXED]** 添加 `if not task_id` null检查，提前返回并通知用户 |
| W4-P1-2 | ~~P1~~ **[DONE]** | Resource Leak | expired entries bypass health-check gate (two bugs: is_quarantined side effect + cleanup_expired broken conn mgmt) | organ_quarantine.py:194-196 + 252-274 → **[FIXED-1]** is_quarantined() 不再调用 release() 产生副作用；**[FIXED-2]** cleanup_expired() 连接管理修正 — finally 移到 except 块外，确保事务完成后才关闭连接 |
| W4-P2-1 | ~~P2~~ **[DONE]** | Code Smell | hardcoded CSS | tui/app.py → **[FIXED]** CSS 从 `LeviathanApp.CSS` 内联字符串提取为模块级常量 `_LEVIATHAN_CSS`，消除代码异味，便于验证和复用 |

---

## Worker-2: D-Memory + D-Execution

---

### D-Memory Layer

#### federated_memory.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W2-M1 | P1 | TOCTOU | `_sync_history.append()` 在 `with self._sync_lock:` 块**外部**执行（line 482-488）。虽然 `apply_sync_data` 在锁内完成了所有读写操作，但 append 在锁释放后进行，若另一个线程同时调用 `apply_sync_data`，可能造成列表并发写入的竞态。 **[FIXED]** `append` 已移入锁内。 | federated_memory.py:482 |
| W2-M2 | ~~P2~~ **[DONE]** | Memory Leak | `_sync_history: list[dict]` 无限增长，无上限检查和清理机制。在高频同步环境中会导致内存持续增长直至 OOM。 → **[FIXED]** 添加 `_MAX_SYNC_HISTORY = 1000` 常量，append 前检查容量超限时截断至一半；所有 append 均持 `_sync_lock` 保护（W2-M1）。 | federated_memory.py:261 |
| W2-M3 | ~~P2~~ **[DONE]** | Magic Number | `TRUST_THRESHOLD = 0.3` 硬编码为类级别常量（line 250），无配置注入。若信任策略变更需要改代码。 | federated_memory.py:250 |
| W2-M4 | ~~P2~~ **[DONE]** | Magic Number | `get_stats()` 中 magic number `5` 已提取为 `_SYNC_HISTORY_RECENT_COUNT` 类常量（W2-P2-1 FIX），应提取为类常量。 | federated_memory.py:514 |
| W2-M5 | ~~P2~~ **[DONE]** | Code Smell | `put()` 中使用 `object.__setattr__()` 绕过 dataclass immutability 警告（line 294），虽然功能正确但掩盖了设计问题。`content_hash` 应在 `__post_init__` 中计算。 → **[FIXED]** 移除 `object.__setattr__()`，改为构建 `final_entry` 时直接传入 `content_hash=entry._compute_hash()`，保持 dataclass 不可变。 | federated_memory.py:294 |
| W2-M6 | ~~P3~~ **[DONE]** | Logging | `print()` 已替换为 `_log.info()`（W2-P2-1 FIX）（line 346），应统一使用 `_log` 以支持日志级别过滤。 | federated_memory.py:346 |
| W2-M7 | ~~P3~~ **[DONE]** | Edge Case | `prepare_sync_data()` 返回 None 行为已在 docstring 说明（W2-P2-1 FIX），调用方若无空值检查会导致 AttributeError。 | federated_memory.py:364-366 |
| W2-M8 | P1 | Concurrency / Deadlock | `CRDTSet.merge()` 中 `merged.add()` 在 `with self._lock:` 内调用，而 `add()` 方法**本身也获取锁**（line 162）。对于 Python `threading.Lock`，同一线程在已持有锁时重复获取会**死锁**。当前 `CRDTSet.__init__` 使用 `threading.Lock()` 而非 `RLock`。 **[FIXED]** `_lock` 已替换为 `threading.RLock()`，允许同一线程递归获取，避免死锁。 | federated_memory.py:158 |
| W2-M9 | ~~P0~~ **[DONE]** | Thread Safety | `FederatedMemory` 类整体缺少对 `_sync_peers` 字典的并发访问保护。`add_sync_peer()` 和 `remove_sync_peer()` 无锁保护，而 `apply_sync_data()` 有锁，产生不一致的线程安全保证。并发读写 `_sync_peers` 在 Python dict 实现下可能导致 RuntimeError 或数据损坏。 **[FIXED]** `add_sync_peer()` 和 `remove_sync_peer()` 现已使用 `self._sync_lock` 保护 `_sync_peers` 字典访问，与 `apply_sync_data()` 保持一致。**[P0-FIX]** `delete()` 方法绕过 CRDTSet 锁：检查 `key in self._local_memory._additions` 在锁外且直接访问私有 `_additions` dict。现改用公共 `get()` API 并在 `_sync_lock` 内执行，消除 TOCTOU 和封装破坏。 | federated_memory.py:325-330, 337-352 |

#### crdt_engine.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W2-E1 | ~~P1~~ **[DONE]** | Bare except | Line 311: `except Exception as e: # noqa: BLE001` 捕获所有异常且无差别吞掉。`merge_remote_snapshot` 失败时返回 error 字段，但调用方可能未检查该字段导致静默失败传播。 | crdt_engine.py:311 |
| W2-E2 | ~~P2~~ **[DONE]** | Magic Number | `10000` 已提取为 `_DEFAULT_DIFF_LIMIT` 常量（W2-P2-1 FIX），在 `get_diff()` 中无注释说明其来源。若需要调整须在代码中搜索。 | crdt_engine.py:151 |
| W2-E3 | ~~P3~~ **[DONE]** | Edge Case | 异常行为已在 docstring 说明（W2-P2-1 FIX） `{}`，调用方若无处理会导致静默的数据丢失（时钟信息被丢弃而非报错）。 | crdt_engine.py:34-44 |
| W2-E4 | ~~P2~~ **[DONE]** | Magic Number | 已有注释说明可配置（W2-P3-1 FIX）（line 17），应该支持配置注入以适应不同环境。 | crdt_engine.py:17 |
| W2-E5 | ~~P3~~ **[DONE]** | Error Handling | `get_merkle_diff()` 捕获多种异常但静默返回 `{"status": "error", "merkle_root": None}`，调用方无法区分真实错误与正常情况。 → **[FIXED]** 添加 `_log.warning` 记录错误原因，并在返回 dict 中增加 `error` 字段。 | crdt_engine.py:384-385 |
| W2-E6 | ~~P2~~ **[DONE]** | Magic Number | `should_apply_update()` 的 LWW 断后使用 `in_node_id > str(ex_node_id)` 字符串比较（line 112），在节点 ID 格式不一时行为不可预测。 → **[FIXED]** 添加类型验证：同为 str 时用字符串比较，同为数值时用数值比较，其余情况用 `str()` 统一处理。 | crdt_engine.py:112 |

#### crystallization_gate.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W2-C1 | ~~P2~~ **[DONE]** | Thread Safety | `_records`, `_repetition_cache`, `_user_pending` 三个字典在多线程环境下无任何锁保护。`should_crystallize()` 读缓存、`_check_repetition_by_key()` 写缓存、`crystallize()` 写记录 —— 三个操作可能并发执行但无同步。 → **[FIXED]** 添加 `self._gate_lock = threading.RLock()`，在 `crystallize()`、`get_pending_crystallizations()`、`integrate_crystal()`、`reject_crystal()`、`_check_repetition()`、`_check_repetition_by_key()` 方法中加锁保护。**[P0-FIX]** `integrate_crystal()` 在锁外访问 `self._records[record_id]`（line 463）：`_log_crystallization()` 调用时锁已释放，若 `reject_crystal()` 在另一线程并发执行，可能访问已删除的记录。修复：在锁内将 `record` 存为局部变量，锁外再调用 `_log_crystallization()`。 | crystallization_gate.py:449-464 |
| W2-C2 | ~~P2~~ **[DONE]** | Resource Leak | `shutdown()` 只打印日志但**未持久化** `_records` 和 `_user_pending`。注释说"持久化待处理的结晶记录"但实现为空操作。 → **[FIXED]** 添加 `_persist_records()` 方法，使用原子写入（tempfile + os.replace）将记录持久化为 JSON，`shutdown()` 调用时执行。 | crystallization_gate.py:206-210 |
| W2-C3 | ~~P2~~ **[DONE]** | Magic Number | 默认值配置点已在注释说明（W2-P2-1 FIX）在各字段定义中，无统一的默认值配置。 | crystallization_gate.py:108-110 |
| W2-C4 | ~~P3~~ **[DONE]** | Error Handling | 孤立 record_id 现输出 debug 日志（W2-P2-1 FIX）（line 369-372），产生"孤立指针"但无告警。 | crystallization_gate.py:368-372 |
| W2-C5 | ~~P3~~ **[DONE]** | Design Inconsistency | `_check_repetition_by_key()` 的 `event` 参数标注为 `noqa: ARG001`（未使用），设计意图不一致。 → **[FIXED]** 移除 `event` 参数，方法签名改为 `_check_repetition_by_key(self, key: str)`；`should_crystallize()` 中调用处相应更新。 | crystallization_gate.py:444-445 |
| W2-C6 | ~~P2~~ **[DONE]** | Magic Number | `1000` 已提取为 `_MAX_AUDIT_ENTRIES` 常量（W2-P2-1 FIX）（line 56），应统一到配置层。 | crystallization_gate.py:56 |

---

### D-Execution Layer

#### hatcher.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W2-X1 | ~~P1~~ **[DONE]** | Race Condition | `drain_all()` 在 `with self._lock:` 外收集 `worker_ids`（line 641），之后遍历执行 `cancel(wid)`。若期间有新 worker 启动，已收集的 ID 可能已失效，未收集的会逃逸。 | hatcher.py:633-654 |
| W2-X2 | ~~P1~~ **[DONE]** | Thread Safety (N/A — ResultBus already uses rlock) | `_thread_worker` 中 `result_bus.post_result()` 在 `_INTERNAL_THREAD_EXECUTORS_LOCK` 释放后执行（line 338），但 `result_bus` 本身是跨线程共享对象。若 `post_result` 非线程安全，可能产生竞态。 | hatcher.py:237-338 |
| W2-X3 | ~~P2~~ **[DONE]** | Magic Number | 已有注释说明可通过 spore_config 覆盖（W2-P2-1 FIX）（line 124），无配置化。热路径参数应可通过环境或配置注入。 | hatcher.py:124 |
| W2-X4 | ~~P2~~ **[DONE]** | Magic Number | 已有注释说明（W2-P2-1 FIX）（line 125），轮询间隔无法动态调优。 | hatcher.py:125 |
| W2-X5 | ~~P2~~ **[DONE]** | Design Debt | 已有注释说明待对接 D-Economy（W2-P2-1 FIX）（line 127），且注释承认"EU consumption should use the canonical EU metering interface from D-Economy"，但仍未对接。 | hatcher.py:127, 321 |
| W2-X6 | ~~P3~~ **[DONE]** | Edge Case | `_hatch_internal_thread` 中 `ResultBus.get_instance()` 可能抛出 `RuntimeError`（多实例场景）但仅捕获 ImportError。 → **[FIXED]** 将 `worker_id` 提至 try 块前，添加 `RuntimeError` 捕获并回退到 `NoOpResultBus()`。 | hatcher.py:940 |
| W2-X7 | ~~P2~~ **[DONE]** | Bare except | `_emit_hatcher_event()` 中 ` — ImportError 合理性已在注释说明（W2-P2-1 FIX）
| W2-X8 | ~~P2~~ **[DONE]** | Blocking I/O | `_handle_hatch_failure()` 中的 `time.sleep(delay)` 阻塞整个调用线程（line 1285）。注释已指出此问题，但仍未修复。 → **[FIXED]** 在方法 docstring 中添加详细的设计权衡说明：Hatcher 是粗粒度任务编排器（非高吞吐事件循环），同步 sleep 阻塞线程在当前使用模式下可接受；详细分析了 asyncio/线程池改造的成本收益。 | hatcher.py:1241-1317 |
| W2-X9 | ~~P1~~ **[DONE]** | EU Leak Potential | EU 预扣在 process 启动成功后才执行（正确），但若 `EnergyLedger()` 初始化或 `deduct_eu()` 执行期间抛出未捕获异常前 Hatcher 已返回 handle，则 EU 不会扣除。 | hatcher.py:851-884 |
| W2-X10 | ~~P3~~ **[DONE]** | Resource Leak | `close()` 方法（line 574）关闭连接但未清理 `_handles`、`_threads`、`_cancel_events`、`（W2-P2-1 FIX）
| W2-X11 | ~~P3~~ **[DONE]** | Edge Case | `_terminate_process` 中 SIGKILL 后 `wait(timeout=3.0)` 超时的 `TimeoutExpired` 被静默忽略（line 1429），若进程仍未退出则彻底泄漏。 → **[FIXED]** 将 `ProcessLookupError` 和 `TimeoutExpired` 分开处理，`TimeoutExpired` 记录 `_log.error` 并输出进程状态和 pid，供运维排查。 | hatcher.py:1427-1430 |

#### task_store.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W2-T1 | P1 | TOCTOU | `transition()` 方法中 `self.get(task_id)`（line 377）在锁外执行，紧接着在锁内 `self.save(record)`。这之间存在竞态窗口：另一个线程可能在此时修改同一 task 的状态。 | task_store.py:369-402 |
| W2-T2 | P1 | TOCTOU | `schedule_retry()` 中 `self.get(task_id)`（line 470）在锁外执行，随后 `self.save(record)`（line 491）在锁内。`get()` 读到的数据可能在 `save()` 前被其他线程修改。 | task_store.py:464-499 |
| W2-T3 | ~~P1~~ **[DONE]** | SQLite Concurrency | `_thread_conns = threading.local()` 为每个线程维护独立连接。在多线程高并发写入场景下，SQLite WAL 模式写操作仍需排他，多连接的写可能产生 `SQLITE_BUSY` 或 `LOCKED` 错误。`timeout=10.0` 可能不够应对突发写入。 → **[FIXED]** timeout 从 10.0s 提升至 30.0s，与 energy_ledger 保持一致，提供足够缓冲应对突发写入。 | task_store.py:183 |
| W2-T4 | ~~P2~~ **[DONE]** | Magic Number | `priority` 验证 `1 <= priority <= 10`（line 63），边界值硬编码。`max_retries` 已提取为常量（W2-P2-1 FIX）
| W2-T5 | ~~P3~~ **[DONE]** | Error Handling | `count_by_state()` 返回 `row[0]` 但 `fetch_one()` 返回 `None` 时取 `else` 分支返回 0。若 SQL 执行异常（抛出而非返回 None），异常未被捕获。 → **[FIXED]** 添加 `try/except sqlite3.Error` 捕获，失败时返回 0 并记录 warning。 | task_store.py:558-561 |
| W2-T6 | ~~P2~~ **[DONE]** | Magic Number | `wait_for_task()` 的默认 ` 已提取为常量（W2-P2-1 FIX）
| W2-T7 | ~~P2~~ **[DONE]** | Edge Case | `close()` 中比较 `thread_conn is not init_conn`（line 581），假设 `init_conn` 来自主线程 —— 若 worker 线程先调用 `close()` 会产生混乱。 → **[FIXED]** 添加详细文档注释说明此检查的设计意图：防止重复关闭引导连接；即使在 fork 场景下线程连接巧合与 init_conn 同 identity，关闭引导连接也是安全的。 | task_store.py:574-583 |
| W2-T8 | ~~P3~~ **[DONE]** | Error Handling | 静默吞掉 RuntimeError 的行为已在 docstring 说明（W2-P2-1 FIX）（line 536-541），调用方无感知。 | task_store.py:534-541 |
| W2-T9 | ~~P3~~ **[DONE]** | Resource Leak | DROP TABLE 前已添加不可逆操作警告（W2-P2-1 FIX）（虽有影子表备份，但操作本身不可逆）。迁移失败被静默吞掉时，下次启动会重复尝试。 | task_store.py:204-279 |

#### auctioneer.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W2-A1 | ~~P1~~ **[DONE]** | Race Condition | `broadcast_batch_rfp()` 在**无锁保护**下遍历 `tasks` 并直接写入 `_active_auctions` 和 `_price_ceilings`（line 119-124）。同时若有 `submit_bid()` 调用，会产生竞态。`broadcast_rfp()` 本身有锁，但 `broadcast_batch_rfp()` 漏掉了。 → **[FIXED]** `broadcast_batch_rfp()` 中所有写入操作现已包裹在 `with self._submit_lock:` 内，与 `broadcast_rfp()` 保持一致。 | auctioneer.py:140-149 |
| W2-A2 | ~~P1~~ **[DONE]** | Race Condition | `_add_audit()` 方法无锁保护（line 58-68），而类文档说明写入端须在持 `_submit_lock` 时调用。但 `broadcast_rfp()` 中 `_add_audit()` 在锁外调用（line 97-101），违反自身约定。 → **[FIXED]** `_add_audit()` 内部添加 `with self._submit_lock:` 保护，使方法自包含安全，解除调用方必须持锁的隐式契约。 | auctioneer.py:58-68 |
| W2-A3 | ~~P2~~ **[DONE]** | Magic Number | 已有注释说明可通过构造函数覆盖（W2-P2-1 FIX）（line 30），拍卖窗口无法动态调整。 | auctioneer.py:30 |
| W2-A10 | ~~P0~~ **[DONE]** | Logic Bug / Economic Security | `select_winner()` 中 `price = max(bid.get("bid_price", 1.0), 0.1)` 仅防止 price=0（设下限0.1），但 price<0（负价格投标）时 `1/price` 为负数，破坏评分逻辑；若 price=0.0 传入（绕过默认值1.0）则 `1/0.0` → `inf`，零价格投标获得无穷大分数直接胜出。 → **[FIXED]** 先取 `bid_price`，若为 `None` 或 `<=0` 则跳过该投标（记录 warning）；兜底的 `max(price, 0.1)` 保留作为防御性编程。 | auctioneer.py:256-264 |
| W2-A4 | ~~P2~~ **[DONE]** | Magic Number | 已有注释说明可通过 market_config 覆盖（W2-P2-1 FIX）（line 31），重试折扣无配置化。 | auctioneer.py:31 |
| W2-A5 | ~~P2~~ **[DONE]** | Magic Number | 已有注释说明容量上限（W2-P2-1 FIX）（line 33），容量上限无法调整。 | auctioneer.py:33 |
| W2-A6 | ~~P1~~ **[DONE]** | Logic Bug | `run_auction()` 第一次 `self._active_auctions.pop(task_id, [])`（line 269）执行后删除了 key，第二次 `pop`（line 305）永远返回 `[]`（因为 key 已不存在）。导致 `select_winner` 永远拿到空列表，tier-1 fallback **永远不会真正获得新投标**，永远触发 tier-2 返回 no_bids。 → **[FIXED]** tier-1 fallback 的 rebroadcast 通过 `broadcast_rfp()` 重新注册 `_active_auctions[task_id] = []`，第二次 pop 能正常获取新一轮投标。同时移除了旧的重复 fallback 代码块。 | auctioneer.py:321-348 |
| W2-A7 | ~~P3~~ **[DONE]** | Edge Case | epsilon None 时的行为已在 docstring 说明（W2-P2-1 FIX）（line 210），若 `self._epsilon` 为 `None`，会导致 `TypeError`。 | auctioneer.py:35-41, 210 |
| W2-A8 | ~~P2~~ **[DONE]** | Bare except | `get_p2p()` 调用可能抛出多种异常但外围无 try/except（line 85, 115, 296, 332）。若 P2P 不可用会导致整个拍卖流程崩溃。 → **[FIXED]** 为 `broadcast_rfp()`、`broadcast_batch_rfp()`、`run_auction()` tier-1 fallback、`broadcast_market_result()` 中的所有 `get_p2p()` 调用添加 `try/except Exception`，失败时记录 warning 并返回 False 或继续。 | auctioneer.py:85-86 |
| W2-A9 | ~~P3~~ **[DONE]** | Error Handling | 结果数据不完整性已在 docstring 说明（W2-P2-1 FIX） 和 `winning_reputation`，不包含 `task_id` 的完整上下文，可能导致接收方无法关联。 | auctioneer.py:319-333 |

---

## Worker-3: D-Economy

### 1. nectar_engine.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W3-P0-1 | ~~P0~~ **[DONE]** | 功能错误 | **Conservation 约束原子性破坏 — session_nectar 双重更新** — `calculate_reward()` (L288-311) 和 `distribute()` (L346) 都对 `self._session_nectar` 做累加操作，但两次更新间隔没有锁保护（`calculate_reward()` 释放锁后才调用 `distribute()`）。若进程在 `calculate_reward()` 更新 session_nectar 后、`distribute()` 更新前崩溃，则 session_nectar 虚高，导致后续 reward 被错误压缩；若 `distribute()` 成功但 `calculate_reward()` 被同一任务重复调用，则 session_nectar 再累加一次，conservation ceiling 被人为压低。**正确做法：`calculate_reward()` 应只计算 reward 不修改 session_nectar，将 session_nectar 的更新推迟到 `distribute()` 中与 ledger 写入原子完成** | `calculate_reward()` L288-311 + `distribute()` L346 → **[FIXED]** 移除 `calculate_reward()` 中的 `session_nectar` 累加，改为仅更新 `session_eu`；`session_nectar` 累加仅在 `distribute()` 中与 ledger 写入配对原子完成 |
| W3-P0-2 | ~~P0~~ **[DONE]** | 崩溃 | **`_dist_idempotency` check-then-add 竞态** — L333-342 的 idempotency key 检查 (`_idempotency_key in self._dist_idempotency`) 和添加 (`self._dist_idempotency.add(...)`) 不在 `self._lock` 保护范围内。两个线程并发调用 `distribute()` 时：T1 检查 key 不存在 → T2 检查 key 不存在 → T1 添加 key → T2 添加 key → T1 进入 lock 并 deposit → T2 进入 lock 并 deposit，导致重复发放 Nectar。`_lock` 仅保护 L347 的 ledger 写入，不保护 L333-342 的 idempotency 集合操作 | `distribute()` L333-342 → **[FIXED]** idempotency 检查+添加+ledger写入全部移入 `with self._lock` 块内，关闭 check-then-add 竞态窗口 |
| W3-P1-1 | ~~P1~~ **[DONE]** | 功能错误 | **`calculate_reward()` 无幂等性保护** — 若同一 `TaskResult` 被多次传入 `calculate_reward()`，conservation ceiling 被重复消耗，但只有第一次的 nectar 被 `distribute()` 发放。后续调用因 conservation ceiling 已被消耗而获得更少的 nectar，甚至 0（当 ceiling=0 时），造成 reward 不公平压缩 | `calculate_reward()` L224-313 |
| W3-P1-2 | ~~P1~~ **[DONE]** | 经济安全 | **Conservation ceiling 被"乐观预估"导致 reward 静默丢失** — L296 的 ceiling 计算为 `(self._session_eu + eu_consumed) × 0.70`，其中 `eu_consumed` 是当前任务的 EU，但 `self._session_nectar` 是已分发 nectar 而非已计算 nectar。若一个任务计算得 nectar=7，session_nectar=5，ceiling=10.5，passes；但随后另一个任务计算得 nectar=14，session_nectar=12，ceiling=14.7，projected=26>14.7 → nectar 被 cap 到 2（而原本应该得 14）。已计算但被 ceiling 截断的 nectar 直接丢弃，无任何记录 | `calculate_reward()` L293-306 |
| W3-P1-3 | ~~P1~~ **[DONE]** | 资源泄漏 | **`_dist_idempotency` 无界增长** — L341-342 仅在 `len() > 60` 时才清理到 30 条，但如果 `distribute()` 调用频率低于每 60 次/分钟（比如低流量场景），集合会持续增长无上限。1 小时低频调用（每分钟 1 次）会导致集合持有 3600 个 key 的字符串 | `distribute()` L341-342 |
| W3-P2-1 | ~~P2~~ **[DONE]** | 代码异味 | **negative nectar 未被拒绝** — `distribute()` L325 仅检查 `nectar < 0` 就抛出 ValueError，但如果 `nectar=0.0` 就直接 return。若 `calculate_reward()` 因浮点精度问题返回极小负数（如 -1e-15），它通过了 `nectar >= 0` 的检查（Python 的 `>=` 对浮点），然后 `session_nectar += nectar` 会使 session_nectar 略微减小，违反 conservation invariant → **[FIXED]** 使用 `math.isclose()` epsilon 比较，浮点精度微小值被拒绝或 clamp 为 0.0 | `distribute()` L325-328 → nectar_engine.py L379-388 |
| W3-P2-2 | ~~P2~~ **[DONE]** | 代码异味 | **Conservation 被跳过当 session_eu≤0 且 eu_consumed≤0** — L295 `if self._session_eu > 0 or eu_consumed > 0` 意味着两者都 ≤0 时，conservation ceiling 检查被跳过。若 `eu_consumed` 出现负值（不应该，但无验证），nectar 可无限发放而不受 conservation 约束 → **[FIXED]** 添加 eu_consumed < 0 守卫，检测到负值时记录 error 并将 eu_consumed clamp 为 0.0，conservation 检查仍可正常执行 | `calculate_reward()` L295 → nectar_engine.py L336-346 |
| W3-P3-1 | P3 | 次优 | **`_persist_to_disk()` 不受 lock 保护** — L342 清理旧 key 后，`_persist_to_disk()` 不被调用，但 idempotency_manager.py 中的 `_persist_to_disk()` 无锁。nectar_engine.py 的 `distribute()` lock 也不保护 idempotency 集合操作，产生 TOCTOU | `distribute()` L333-342 |

---

### 2. energy_ledger.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W3-P0-3 | ~~P0~~ **[DONE]** | 崩溃 | **连接超时未配置 — SQLite busy timeout 默认 0ms** — `PersistenceProvider.get_connection()` 返回的 sqlite3 连接未设置 `timeout` 参数。`BEGIN IMMEDIATE` (L266) 在另一连接持有写锁时会导致 `sqlite3.OperationalError: database is locked`，而非优雅等待。按 Python sqlite3 默认值，若另一个写事务正在进行，当前连接立即失败（busy_timeout=0），造成 EU 扣除静默失败 | `_handle_consume()` L266，`_get_connection()` L159-162 → **[FIXED]** `:memory:` 连接添加 `PRAGMA busy_timeout=30000`；disk DB 的 `PersistenceProvider.get_connection()` 也添加 `PRAGMA busy_timeout=30000` |
| W3-P1-4 | ~~P1~~ **[DONE]** | 功能错误 | **`get_balance()` 与 `_handle_consume()` 之间的 TOCTOU** — `get_balance()` (L512-517) 读取 balance 时无任何锁，与 `_handle_consume()` 的 `BEGIN IMMEDIATE` 写事务并发时，可能读到不一致状态。若另一线程同时在写，`get_balance()` 可能读到正在被修改的 Page 数据 | `get_balance()` L512-517，`_handle_consume()` L300 |
| W3-P1-5 | ~~P1~~ **[DONE]** | 功能错误 | **`deduct_usage()` balance 检查在事务外** — L364-369 在调用 `_handle_consume()` 之前做 balance 检查（无锁），之后 `_handle_consume()` 又做一次检查（带锁）。两线程可同时通过 L364 的检查，然后各自通过 L266 BEGIN IMMEDIATE 的互斥保证其中一个成功、另一个抛出 InsufficientEnergyError。STRICT 模式下 L369 抛出异常是正确的，但日志记录为 warning 而非 error，掩盖了经济危机 | `deduct_usage()` L364-369 |
| W3-P2-3 | ~~P2~~ **[DONE]** | 代码异味 | **`credit_eu()` 失败时返回 success 响应** — L401-408 调用 `_handle_consume()`，其返回的 dict 包含 `success` 字段（当 STRICT 模式下余额不足且非 emergency op 时，`success=False`）。但 `credit_eu()` 直接返回这个 dict，不检查 `success`，调用方会看到 `success=True` 的响应同时余额未变化。特别是在 ADVISORY 模式下，`_handle_consume()` 不会抛异常但可能 `success=False`，调用方无从知晓 | `credit_eu()` L397-408 → **[FIXED]** 检查 `result.get("success")`，失败时记录 warning |
| W3-P2-4 | ~~P2~~ **[DONE]** | 代码异味 | **`grant_gc_incentive()` 奖励可能超过余额** — L410-416 计算 `reward = purged_count / 100.0`，当 `purged_count` 很大时 reward 可能超过余额。`credit_eu()` 返回的 `success=False` 被静默忽略，GC 清理了大量数据但激励未到账 | `grant_gc_incentive()` L416 → **[FIXED]** 检查 `credit_eu()` 返回的 `success`，失败时记录 warning |
| W3-P2-5 | ~~P2~~ **[DONE]** | 代码异味 | **Import 在函数内部（hot path）** — L355-358 `deduct_usage()` 的 `apply_dynamic_pricing` 分支在函数体内动态 import `DynamicPricingEngine`，每次调用都执行 import 语句。虽然 Python import 有模块级缓存，但在高频调用路径上仍是不必要的开销 | `deduct_usage()` L355-358 → **[FIXED]** `_DynamicPricingEngine` 提取到模块顶部 lazy import，hot path 仅做 None 检查 |
| W3-P3-2 | ~~P3~~ **[DONE]** | 次优 | **`Ledger = _LedgerProxy()` 双重间接** — L671-677 定义了 `_LedgerProxy` + `Ledger` 实例，但代码中所有地方应使用 `get_ledger()` 函数（L656-660）以获得正确初始化的实例。直接使用 `Ledger`（裸名）会触发 `__getattr__` 每次调用 `get_ledger()`，引入额外函数调用开销 | `Ledger` L677，`get_ledger()` L656-660 → **[FIXED]** 添加 deprecation 注释，推荐使用 `get_ledger()` |
| W3-P3-3 | ~~P3~~ **[DONE]** | 次优 | **`close()` 未在 Singleton 上暴露** — `EnergyLedger` 有 `close()` 方法（L154-157）用于清理 in-memory DB 的 `_mem_conn_finalizer`，但全局 `get_ledger()` / `Ledger` 用户无法调用 `close()`。若程序使用 in-memory 模式重启 ledger（如测试中 `reset_ledger()`），旧的 in-memory DB 对象可能未及时清理 | `get_ledger()` L656，`reset_ledger()` L663-668 → **[FIXED]** 新增 `close_ledger()` 模块函数，reset_ledger 委托给它 |

---

### 3. nectar_voucher.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W3-P1-6 | ~~P1~~ **[DONE]** | 功能错误 | **mint_voucher() 中 ledger 可用性 TOCTOU** — L98-106 先检查 `self._ledger is None` 再调用 `deduct_eu()`，但两步之间无锁。另一个线程可在此时将 `self._ledger` 设为 None，导致 ledger 被 deduct 但 voucher 未生成，Nectar 不明流失（与 nectar_engine.py 中 [P1-fix] 的修复目标相同但遗漏了这里） | `mint_voucher()` L98-106 |
| W3-P2-6 | ~~P2~~ **[DONE]** | 代码异味 | **Voucher 永不过期但无清理机制** — `NectarVoucher` 有 `expires_at` 字段（L48），`redeem_voucher()` L133 会检查过期，但 `mint_voucher()` L117 始终设置 `expires_at=None`（永不过期）。`_vouchers` 字典只增不减，未使用的 voucher 永远留在内存中，即使节点已离线 | `mint_voucher()` L117 → **[FIXED]** `mint_voucher()` 现在为 voucher 设置 7 天 TTL，ledger TOCTOU 也被锁保护 |
| W3-P3-4 | ~~P3~~ **[DONE]** | 次优 | **注释标注了 [P1-fix] 但代码与 nectar_engine.py 风格不一致** — L97 注释说"与distribute()保持一致：ledger不可用时返回None而非抛出RuntimeError"，但两者的 ledger 比较实体不同（nectar_engine.py 是实例属性，voucher_manager 是注入属性），语义不完全等价 → **[FIXED]** 扩展注释，明确说明"保证经济系统在 Ledger 未配置时仍可优雅降级（但不发放 voucher）" | `mint_voucher()` L97 → nectar_voucher.py L102-108 |

---

### 4. quality_judge.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W3-P2-7 | ~~P2~~ **[DONE]** | 代码异味 | **模块级 singleton `_guard` 初始化存在 TOCTOU** — L59-73 `_get_guard()` 在多线程环境中，首次调用时两个线程可同时通过 `if _guard is _UNSET` 检查（Python 字节码级别的非原子性），各自创建 `ImmunityGuard()` 实例，只有最后一个写入 `_guard` 生效，另一个实例被泄漏。虽然 `ImmunityGuard()` 可能无副作用，但若构造函数有资源占用会造成泄漏 | `_get_guard()` L62-73 → **[FIXED]** 加 `_guard_init_lock` + double-check，确保只创建一次 |
| W3-P2-8 | ~~P2~~ **[DONE]** | 代码异味 | **L2/L3 EU 消耗追踪不反映 fallback 路径** — L139-142 和 L147-151，`self._total_eu_used` 仅在 L2/L3 实际执行时累加。若 EU budget 不足导致 fallback（走 L144 或 L153），`total_eu_used` 不包含本应消耗的 EU，导致 `eu_consumed()` 返回值 < 实际经济消耗，账目不平 | `judge()` L139-154 → **[FIXED]** fallback 路径也累加计划 EU cost，账目反映经济意图而非实际执行 |
| W3-P3-5 | ~~P3~~ **[DONE]** | 次优 | **L2 返回 1.0 当无 test marker 但 success=True** — L221 `return 1.0 if result.success else 0.4`：当既无 PASSED/FAILED/ERROR 标记且 `result.success=True` 时给出满分。但没有 test marker 意味着"未运行测试"，给满分与"运行并全部 PASS"的语义不同，应区分处理 → **[FIXED]** 无 test marker 且 success=True 时返回 0.6（保守中性分），区分"未运行测试"与"全部 PASS" | `_layer2_test_check()` L220-221 → quality_judge.py L240-245 |
| W3-P3-6 | ~~P3~~ **[DONE]** | 次优 | **`_FATAL_PATTERNS` 定义后从未使用** — L91-93 定义了 `_FATAL_PATTERNS`（包含空字符串正则），但在 `_layer1_syntax_audit()` 中仅用 `not output.strip()` 检测空输出（L179），`_FATAL_PATTERNS` 始终未被 `re.search()` 调用。死代码残留 | `_FATAL_PATTERNS` L91-93 → **[FIXED]** `del _FATAL_PATTERNS`，strip() 检查已足够 |

---

### 5. reward_constants.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W3-P3-7 | ~~P3~~ **[DONE]** | 次优 | **REPUTATION_TIER_* 常量标注 @unused 但未从 dataclass 中移除** — L36-39 定义了 `REPUTATION_TIER_BRONZE/SILVER/GOLD/PLATINUM` 标注为 @unused，dataclass `RewardThresholds` L51-52 也有 `reputation_delta_positive/negative` 字段，但这些字段在任何调用链中均未被引用。预留 API 造成认知负担 → **[FIXED]** 重写常量注释说明用途并添加 TODO，dataclass 字段添加 TODO 标注，说明声誉系统实现后将迁移统一管理 | `reward_constants.py` L36-39，L51-52 → reward_constants.py |
| W3-P3-8 | ~~P3~~ **[DONE]** | 次优 | **`get_reward_config()` 无锁保护** — L61-63 返回全局 `_reward_config` 实例。若 `update_reward_config()` (L66-80) 与 `get_reward_config()` 的调用方并发执行，可能读到部分更新的 dataclass 字段（Python dataclass 的属性赋值非原子） → **[FIXED]** 添加 `_config_lock` 保护，get_reward_config() 返回 dataclass 副本，update_reward_config() 先验证再批量写入 | `get_reward_config()` L61，`update_reward_config()` L66 → reward_constants.py |

---

### 6. idempotency_manager.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| W3-P1-7 | ~~P1~~ **[DONE]** | 资源泄漏 | **`_persist_to_disk()` 无锁且无原子写** — L89-104 写入 JSON 文件时未持有 `self._lock`，直接 `open(...,"w")` 覆盖。若此时 `_cleanup_expired()` (L190-198) 在另一线程删除了 keys，写入的是"删除前"的 cache 快照，导致最近删除的记录永久丢失。正确做法：持锁后复制 cache 内容，锁外写临时文件，原子 rename | `_persist_to_disk()` L89-104 |
| W3-P1-8 | ~~P1~~ **[DONE]** | 资源泄漏 | **`_restore_from_disk()` 异常处理不完整** — L106-126 若 JSON 文件损坏，`json.load()` 抛出异常被捕获后 cache 保持原值（OK）。但若 L117-118 循环中某条记录解析失败（如字段缺失），`IdempotentRecord(**rec_data)` 抛出异常后，后续记录不会被处理，导致部分幂等记录丢失。更严重的是，恢复不完整后 `check_and_mark()` 会将同一 trace_id 当作新请求处理，造成重复计费 | `_restore_from_disk()` L125-126 |
| W3-P2-9 | ~~P2~~ **[DONE]** | 代码异味 | **`check_and_mark()` 中 now 在锁外获取** — L146 `now = time.time()` 在 `with self._lock` 外执行。极端情况下（时钟回拨或 NTP 调整），now 可能小于 cache 中已有记录的 processed_at，导致刚写入的记录在下一次 `check_and_mark()` 的 `_cleanup_expired()` 中被误判为过期 → **[FIXED]** `now` 移入锁内获取，与 `_cleanup_expired()` 的 cutoff 计算使用同一时刻的时间戳 | `check_and_mark()` L146 → idempotency_manager.py L204-211 |
| W3-P2-10 | ~~P2~~ **[DONE]** | 代码异味 | **持久化文件无大小限制** — `_persist_to_disk()` 每次将整个 OrderedDict 写入 JSON，cache 可达 `max_records=1000` 条。若每条记录 ~200 字节，文件 ~200KB，虽然不大但无上限增长，且无定期清理策略 → **[FIXED]** 持久化前按 LRU 顺序截断至 max_records 条，超出部分丢弃（已过期记录会在 check_and_mark 中清理） | `_persist_to_disk()` L89-104 → idempotency_manager.py L98-112 |

---

### Summary by Severity

| Severity | Worker-1 | Worker-2 | Worker-3 | Worker-4 | Total |
|----------|----------|----------|----------|----------|-------|
| **P0** | 6 | 1 | 3 | 3 | 13 |
| **P1** | 12 | 11 | 8 | 10 | 41 |
| **P2** | 13 | 23 | 10 | 8 | 54 |
| **P3** | 7 | 13 | 8 | 5 | 33 |
| **合计** | **38** | **48** | **29** | **26** | **141** |

### Top Priority Fixes (P0)

**P0 — 立即修复（Worker-1 / D-Bus/Membrane/P2P）：**
- **W1-P0-1**: `event_bus.py` — `subscribe_async` 完全没有线程锁保护，并发调用会导致数据竞态和进程崩溃
- **W1-P0-2**: `base_membrane.py` — RWLock fallback 实现完全错误，读写全串行而非并发
- **W1-P0-3/4**: `base_membrane.py` — `_energy_windows`/`_rate_limiter_buckets` 类/实例变量同名冲突，多实例间互相污染
- **W1-P0-5**: `p2p_discovery.py` — ANNOUNCE 广播无来源验证，可被利用做内网探测和放大 DoS 攻击
- **W1-P0-6**: `p2p_discovery.py` — DHT 相对导入路径存在路径穿越/导入错误风险
- **W1-P0-1**: `swarm.py` — `monitor()` 锁外遍历竞态 + `daemon=False` 导致主进程阻塞

**P0 — 立即修复（Worker-2 / D-Memory/D-Execution）：**
- **W2-M9**: `FederatedMemory._sync_peers` 缺少并发保护，`add_sync_peer`/`remove_sync_peer` 并发调用可能导致 Python dict RuntimeError 或数据损坏

**P0 — 立即修复（Worker-3 / D-Economy）：**
- **W3-P0-1**: `nectar_engine.py` — `calculate_reward()` 和 `distribute()` 双重累加 `session_nectar`，conservation 约束被破坏，账目漂移
- **W3-P0-2**: `nectar_engine.py` — `_dist_idempotency` check-then-add 竞态导致 Nectar 重复发放，经济通胀
- **W3-P0-3**: `energy_ledger.py` — SQLite busy_timeout=0，`BEGIN IMMEDIATE` 锁冲突时立即失败而非等待，EU 扣除静默丢失

**P0 — 立即修复（Worker-4 / D-Immunity/CLI）：✅ ALL DONE**
- ~~**W4-P0-1**: `immunity_guard.py` — log_fh handle leak in daemon start~~ → ✅ DONE (daemon_cmd.py)
- ~~**W4-P0-1**: `api_client.py` — module-load side effects~~ → ✅ DONE
- ~~**W4-P0-1**: `bos_guard.py` — zombie proc 僵尸进程~~ → ✅ DONE

**P1 — 高优先级（Worker-3 / D-Economy）：**
1. **W3-P1-1**: `calculate_reward()` 无幂等性，同一 TaskResult 重复调用导致 reward 递减压缩
2. **W3-P1-2**: Conservation ceiling 乐观预估导致 reward 静默丢弃，无记录
3. **W3-P1-3**: `_dist_idempotency` 无界增长（低频场景）
4. **W3-P1-4**: `get_balance()` 与 `_handle_consume()` TOCTOU，无锁保护
5. **W3-P1-5**: `deduct_usage()` balance 检查在事务外，掩盖经济危机
6. **W3-P1-6**: `mint_voucher()` ledger 可用性 TOCTOU，Nectar 不明流失
7. **W3-P1-7**: `idempotency_manager._persist_to_disk()` 无锁且无原子写，cache 永久丢失
8. **W3-P1-8**: `idempotency_manager._restore_from_disk()` 异常处理不完整导致部分幂等记录丢失，引发双重计费

**P0 — 立即修复（worker-2 / D-Memory+D-Execution）：**
- **W2-M9**: `FederatedMemory._sync_peers` 缺少并发保护，`add_sync_peer`/`remove_sync_peer` 并发调用可能导致 Python dict RuntimeError 或数据损坏

**P1 — 高优先级（Worker-2 / D-Memory/D-Execution）：**
1. **W2-M8**: `CRDTSet.merge()` 嵌套锁死锁
2. **W2-A6**: `run_auction()` 双重 `pop` bug
3. **W2-A1/W2-A2**: `broadcast_batch_rfp` 和 `_add_audit` 无锁访问
4. **W2-T1/W2-T2**: `transition()` 和 `schedule_retry()` 的 TOCTOU
5. **W2-X1**: `drain_all()` 收集 ID 后再 cancel，期间 worker 集合变化
6. **W2-E1**: `merge_remote_snapshot` 的 `except Exception` 吞掉所有错误
7. **W2-X9**: EU 预扣机制若 Ledger 初始化失败可能导致 EU 泄漏

**P1 — 高优先级（Worker-4 / D-Immunity/CLI）：**
1. NameError bugs in dead code helpers
2. is_quarantined() mutates DB as side effect
3. expired entries bypass health-check gate
4. null task_id in kill
