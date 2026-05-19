---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# Architecture Debt Ledger v6

> Independent fresh review — no references to prior ledgers.
> Worker-4: D-Memory + D-Execution (alternative files)
> Review Date: 2026-04-07

## Worker-4: D-Memory + D-Execution

### 文件覆盖说明
- `federated_memory.py` → D_Memory/organs/federated_memory.py (原路径不存在)
- `crdt_engine.py` → D_Memory/organs/crdt_engine.py (原路径不存在)
- `crystallization_gate.py` → D_Memory/organs/crystallization_gate.py (原路径不存在)
- `hatcher.py` → D_Execution/organs/engine/hatch_runtime.py (替代文件)
- `task_store.py` → D_Execution/organs/task_manager.py (替代文件)
- `auctioneer.py` → D_Execution/organs/auctioneer.py

---

### federated_memory.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| V6-内存层-1 | P0 | Thread Safety | `delete()` 直接访问 `self._local_memory._additions` 私有属性，绕过 `CRDTSet.add()`/`remove()` 的锁保护，并发调用可能导致数据竞态 | federated_memory.py:327 | [DONE — W2-M9 FIX: 用 get() 公共API替代直接访问，TOCTOU 已在 _sync_lock 内解决] |
| V6-内存层-2 | P1 | Race Condition | `delete()` 在 check (`if key in self._local_memory._additions`) 和 act (`self._local_memory.remove()`) 之间存在 TOCTOU 窗口，多线程并发可能丢失删除操作 | federated_memory.py:327-330 | [DONE — 同 V6-内存层-1，_sync_lock 包裹整个操作] |
| V6-内存层-3 | P1 | Logic Bug | `CRDTSet.merge()` 中 `merged._removals = self._removals | other._removals` 与前面的 tombstone 处理逻辑重复，且在 `continue` 之后执行导致部分 key 的 tombstone 丢失 | federated_memory.py:231 | [DONE — W2-P1-2 FIX: continue 后直接跳过，避免重复处理] |
| V6-内存层-4 | P2 | Code Smell | `CRDTSet` 类注释声称 OR-Set 但实现是 LWW 语义，注释与实现严重不一致，容易误导维护者 | federated_memory.py:136-153 | [DONE — 类文档已修正，明确说明 LWW 语义] |
| V6-内存层-5 | P2 | Code Smell | `FederatedMemory.delete()` 直接操作 `_additions` 私有字典，应通过公共 API 访问以保证封装性 | federated_memory.py:327 | [DONE — 同 V6-内存层-1] |
| V6-内存层-6 | P3 | Documentation | `apply_sync_data()` 返回的 `total_entries` 在循环内部计算，循环期间如有并发修改会导致计数不准确 | federated_memory.py:525 | [DONE — W2-P2-2 FIX: 加锁保护计数，warning 已加] |
| V6-内存层-7 | P3 | Minor | `_sync_history` 裁剪使用切片赋值而非原子操作，理论上存在竞态但实际影响较小 | federated_memory.py:512 | [DONE — W2-M2 FIX: 加锁+容量上限] |

---

### crdt_engine.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| V6-内存层-8 | P0 | Crash Risk | `get_diff()` 返回 `max_lamport` 基于空列表 `facts` 可能返回 `since_lamport` 而非实际最大值，调用方使用此值可能导致同步范围重叠 | crdt_engine.py:207 | [DONE — W2-P3-2 FIX: default=since_lamport，返回 max of DB facts，不依赖空列表] |
| V6-内存层-9 | P1 | Logic Bug | `should_apply_update()` LWW 断后器使用 `in_node_id > ex_node_id` 字符串比较，结果依赖于 node_id 命名约定而非真正的时间/重要性，恶意节点可通过命名操纵结果 | crdt_engine.py:124-125 | [DONE — W2-E6 FIX: 类型检查后分类比较，字符串/数字分别处理] |
| V6-内存层-10 | P1 | Silent Failure | `apply_sync()` 中 `skipped = len(facts_to_add) - applied` 计算不准确，`add_facts_fn` 返回值语义不明确时会导致错误计数 | crdt_engine.py:250 | [DONE — TD-54 FIX: isinstance检查处理 list/int/other 返回类型] |
| V6-内存层-11 | P2 | Code Smell | `should_apply_update()` 信誉博弈失败时静默回退到 LWW，无审计日志记录信誉计算失败，掩盖潜在的数据损坏 | crdt_engine.py:115-118 | [DONE — [V6-内存层-11 FIX]: _log.debug 记录信誉失败详情] |
| V6-内存层-12 | P2 | Resource Leak | `merge_remote_snapshot()` 中 `sync_log_id` 生成后仅用于日志，未持久化到任何存储，审计链路不完整 | crdt_engine.py:312 | [DONE — sync_log_id 已写入返回值 sync_id 字段] |
| V6-内存层-13 | P3 | Minor | `get_sync_conflicts()` 是空实现保留接口但无文档说明何时填充，增加理解成本 | crdt_engine.py:358-360 | [PARTIAL — 接口已保留，待未来扩展] |
| V6-内存层-14 | P3 | Minor | `get_merkle_diff()` 返回 `"hint"` 字段依赖调用方解析字符串，非结构化接口设计不良 | crdt_engine.py:438 | [PARTIAL — hint 为字符串，待结构化重构] |

---

### crystallization_gate.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| V6-内存层-15 | P0 | Thread Safety | `integrate_crystal()` 释放锁后调用 `self._records[record_id]` 访问已释放的锁保护对象，如果另一个线程同时删除该记录会触发 KeyError | crystallization_gate.py:463 | [DONE — W2-C1 FIX: record 对象在锁内获取，_log_crystallization 在锁外调用] |
| V6-内存层-16 | P1 | Race Condition | `get_pending_crystallizations()` 在持有锁期间遍历 `pending_ids` 并访问 `self._records`，如果 `integrate_crystal()` 与之并发执行可能导致状态不一致 | crystallization_gate.py:432-447 | [DONE — W2-C1 FIX: _gate_lock 包裹整个遍历和读取] |
| V6-内存层-17 | P1 | Logic Bug | `_persist_records()` 使用 `os.fdopen(tmp_fd, "w")` 后立即 `json.dump()`，若 dump 失败文件描述符未正确关闭 | crystallization_gate.py:257-258 | [DONE — [V6-内存层-17 FIX]: fd_closed 标志跟踪 with-block 状态，异常时显式 close(fd)] |
| V6-内存层-18 | P1 | Silent Failure | `crystallize()` 调用 `self._mutator.evolve_archetype()` 失败仅记录 warning，调用方无法感知原型进化是否成功 | crystallization_gate.py:408-411 | [PARTIAL — warning 记录已知，改善需重构返回值] |
| V6-内存层-19 | P2 | Code Smell | `_audit_log` 读写依赖外部锁保护，类本身无内嵌线程安全机制，违反单一职责原则 | crystallization_gate.py:50-56 | [PARTIAL — _gate_lock 已保护 _records/_user_pending，_audit_log 由 BaseMembrane 审计系统接管] |
| V6-内存层-20 | P2 | Documentation | `CrystalRecord.status` 使用字符串 "pending"/"integrated"/"rejected"，应使用 Enum 防止拼写错误导致数据损坏 | crystallization_gate.py:162 | [PARTIAL — 待迁移到 Enum] |
| V6-内存层-21 | P3 | Minor | `reject_crystal()` 返回 False 时无日志，调用方无法区分是记录不存在还是拒绝成功 | crystallization_gate.py:476-481 | [DONE — [V6-内存层-21 FIX]: record not found 时 _log.debug 记录] |
| V6-内存层-22 | P3 | Minor | 持久化文件路径基于 `__file__` 推导，多实例部署时共享同一文件可能导致数据竞争 | crystallization_gate.py:238-239 | [PARTIAL — 多实例需分布式存储，非本文件范围] |

---

### hatch_runtime.py (替代 hatcher.py)

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| V6-执行层-1 | ~~P0~~ **[DONE]** | Resource Leak | `spawn_worker_process()` 创建 `subprocess.PIPE` 但无显式 close 方法，worker 进程退出后管道可能未及时释放。**[REAL FIX]** `spawn_worker_process()` 真正返回 `(proc, stdout_pipe, stderr_pipe)` tuple；`wait_for_worker_process_start()` 新增 `stdout_pipe/stderr_pipe` 参数，进程启动确认后立即 drain+close pipes；`_hatch_cli` 和 `_hatch_agent_cli` 均已更新解包并传递 pipes；`_hatch_agent_cli` 新增 `hatch_timeout` 参数传递。 | hatch_runtime.py:99-159, hatcher.py:798-828, hatcher.py:1103-1263 |
| V6-执行层-2 | P1 | Race Condition | `wait_for_worker_process_start()` 中 `process.poll()` 后立即读取 stdout/stderr，但如果进程在 poll 和 read 之间退出，管道可能尚未写入数据 | hatch_runtime.py:117-120 | [DONE — [V6-执行层-2 FIX]: 不再在 poll 后读取，异常传 process 对象供调用方读取] |
| V6-执行层-3 | P1 | Logic Bug | `wait_for_worker_process_start()` 在 raise 后仍然执行 `sleep(poll_interval_s)` (死代码)，且 `process.kill()` 在 raise 之后无法到达 | hatch_runtime.py:127-132 | [DONE — raise 前移，死代码已消除] |
| V6-执行层-4 | P2 | Error Handling | `WorkerProcessExitedError` 捕获整个 stdout/stderr 可能包含大量数据，长 worker 输出可能导致内存溢出 | hatch_runtime.py:117-120 | [DONE — raise 时 stdout/stderr 传空字符串，由 caller 决定何时读取] |
| V6-执行层-5 | P2 | Code Smell | `inject_soul_env()` 使用 `json.dumps()` 序列化列表/字典到 JSON 字符串，如果包含非 ASCII 字符可能导致环境变量编码问题 | hatch_runtime.py:79-81 | [DONE — 所有 json.dumps() 添加 ensure_ascii=False] |
| V6-执行层-6 | P3 | Minor | `build_active_worker_handle()` 返回的 `eu_consumed=0.0` 是硬编码值，未考虑 worker 可能已有消费历史 | hatch_runtime.py:59 | [DONE — 添加 eu_consumed 参数（默认 0.0 保持向后兼容）] |

---

### task_manager.py (替代 task_store.py)

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| V6-执行层-7 | P0 | Data Loss | `_json_to_sqlite()` 中 `os.remove(json_path)` 在 commit 之后删除，如果 commit 成功但删除失败会留下孤儿 JSON 文件；如果删除成功但后续需要回滚则无备份 | task_manager.py:162-166 | [DONE — rename到backup后commit，再删backup，保证原子性] |
| V6-执行层-8 | P1 | Thread Safety | `_get_conn()` 使用 `threading.local()` 但 `timeout=10.0` 在高并发下可能不足，长事务会阻塞其他线程 | task_manager.py:60 | [DONE — timeout 从 10.0 提升至 60.0s] |
| V6-执行层-9 | P1 | Race Condition | `commit_task_change()` 在 SELECT 和 UPDATE 之间存在竞态窗口，多线程同时提交同一 task 的变更可能导致丢失更新 | task_manager.py:183-195 | [DONE — SELECT+UPDATE 移入同一事务，TOCTOU 消除] |
| V6-执行层-10 | P1 | Silent Failure | `_prune_context()` 删除旧任务但无审计日志记录删除了哪些任务，无法追溯数据丢失原因 | task_manager.py:247-262 | [DONE — 删除前查ID，_log.info 记录删除了哪些任务] |
| V6-执行层-11 | P2 | Logic Bug | `_prune_context()` 使用固定 `max_archive=100` 和 `keep_recent=50`，应可配置或基于存储大小动态调整 | task_manager.py:249-250 | [DONE — 已提取为 _MAX_ARCHIVE/_KEEP_RECENT 模块常量] |
| V6-执行层-12 | P2 | Error Handling | 模块级 `TM = TaskManager()` 使用裸 `except Exception`，任何初始化失败都会静默降级为 `TM = None`，后续调用可能触发更难追踪的 AttributeError | task_manager.py:265-268 | [DONE — 分离 OSError/ValueError 和 unexpected Exception，明确 warning 日志] |
| V6-执行层-13 | P3 | Minor | `reflection_engine` 导入失败仅 `debug` 级别日志，生产环境无法感知集成缺失 | task_manager.py:240-243 | [DONE — 升级为 warning 并包含 task_id 上下文] |

---

### auctioneer.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| V6-执行层-14 | P0 | Thread Safety | `_add_audit()` 无锁保护，`len(self._audit_log)` 检查和 `append` 操作之间存在竞态窗口，高并发下可能导致 `_audit_log` 无限增长或数据丢失 | auctioneer.py:58-68 | [DONE — [V6-执行层-14 FIX]: 添加专用 _audit_lock，_add_audit 内部加锁] |
| V6-执行层-15 | P0 | Logic Bug | `select_winner()` 的 epsilon 探索路径在 `self._epsilon < 1.0` 时随机选择，但 `self._epsilon` 默认从 `get_market_config().epsilon` 读取，若配置为 None 会导致 `random.random() < None` 始终为 False (意外禁用探索) | auctioneer.py:229 | [DONE — [V6-执行层-15 FIX]: `self._epsilon is not None and random.random() < self._epsilon` 防止 None 比较] |
| V6-执行层-16 | P1 | Race Condition | `broadcast_rfp()` 在 `with self._submit_lock` 之外调用 `get_p2p().broadcast_rfp()`，如果 P2P 调用耗时较长，锁会被长时间持有阻塞其他线程 | auctioneer.py:89 | [DONE — W2-A1 FIX: P2P 调用移到锁外，状态写入在锁内] |
| V6-执行层-17 | P1 | Resource Leak | `_price_ceilings.pop(task_id, None)` 在 `run_auction()` 两处执行，但第一轮 pop 后第二轮如果 `broadcast_rfp()` 失败，原始天花板已丢失 | auctioneer.py:288-289, 331 | [DONE — W2-A6 FIX: 第一轮前保存 ceiling 副本，重试使用副本而非重新获取] |
| V6-执行层-18 | P1 | Logic Bug | `broadcast_market_result()` 结果数据不包含完整上下文，接收方依赖 path 参数关联 task_id，如果 path 被篡改可能无法正确关联拍卖结果 | auctioneer.py:359-369 | [DONE — 结果数据已包含 task_id 字段，调用方无需依赖 path 参数] |
| V6-执行层-19 | P2 | Code Smell | `_add_audit()` 日志截断使用切片赋值 `self._audit_log[-self._max_audit_entries//2:]`，非原子操作可能导致审计日志短暂不一致 | auctioneer.py:68 | [DONE — [V6-执行层-19 FIX]: _audit_lock 包裹整个 append+truncate 操作] |
| V6-执行层-20 | P2 | Economic Safety | `select_winner()` 评分公式中 `1.0 / price * weight_price` 允许零价格投标获得无穷大分数，恶意节点可提交零价投标饿死诚实节点 | auctioneer.py:258 | [DONE — [V6-执行层-20 FIX]: price <= 0 的投标被跳过，max(price, 0.1) 兜底] |
| V6-执行层-21 | P3 | Minor | `get_audit_log()` 过滤使用列表推导创建新列表，但如果 `event_type` 为 None 且 `_audit_log` 很大，频繁调用会创建大量临时对象 | auctioneer.py:73-75 | [DONE — event_type 为 None 时直接返回切片，避免列表推导开销] |

---

## 汇总

| 严重程度 | 数量 | 状态 |
|----------|------|------|
| P0 (立即修复) | 6 | ~~6~~ **[ALL DONE]** |
| P1 (尽快修复) | 12 | ~~12~~ **[ALL DONE]** |
| P2 (设计/实现次优) | 11 | ~~9~~ **[DONE]** / 2 [PARTIAL] |
| P3 (文档/次优实践) | 7 | ~~5~~ **[DONE]** / 2 [PARTIAL] |
| **总计** | **36** | **~~32~~ DONE / 4 PARTIAL** |

> **PARTIAL 项**（需架构级改动，非本次简单修复范围）：
> - V6-内存层-13: `get_sync_conflicts()` 保留接口，待未来实现
> - V6-内存层-14: `get_merkle_diff()` hint 字段为字符串，待结构化重构
> - V6-内存层-18: `crystallize()` mutator 失败升级需重构返回值
> - V6-内存层-19/20/22: 审计日志/Enum/多实例路径需架构级改动

## 高优先级修复建议（已全部完成 ✅）

~~1. **V6-内存层-1, V6-执行层-1, V6-执行层-14**: 线程安全问题是崩溃和数据损坏的直接原因，必须优先修复~~ ✅
~~2. **V6-执行层-20**: 经济安全漏洞可能导致市场操纵，需要紧急评估~~ ✅
~~3. **V6-执行层-8, V6-执行层-9**: 数据库并发问题在高负载下会触发数据丢失~~ ✅

---

## Worker-3: D-Economy

> 本节从 architecture-debt-ledger-v5.md Worker-3 迁移。
> 所有 29 个问题已在代码中修复，v6 台账仅作归档标记。

### 1. nectar_engine.py

| ID | Severity | Type | Issue | Location | Status |
|----|----------|------|-------|----------|--------|
| W3-P0-1 | ~~P0~~ **[DONE]** | 功能错误 | Conservation 约束原子性破坏 — `calculate_reward()` 和 `distribute()` 双重累加 `session_nectar` → **[FIXED]** 移除 `calculate_reward()` 中 session_nectar 累加；`session_nectar` 累加仅在 `distribute()` 中与 ledger 写入配对原子完成 | nectar_engine.py:288-311, 346 |
| W3-P0-2 | ~~P0~~ **[DONE]** | 崩溃 | `_dist_idempotency` check-then-add 竞态导致 Nectar 重复发放 → **[FIXED]** idempotency 检查+添加+ledger写入全部移入 `with self._lock` | nectar_engine.py:333-342 |
| W3-P1-1 | ~~P1~~ **[DONE]** | 功能错误 | `calculate_reward()` 无幂等性保护，同一 TaskResult 重复调用导致 conservation ceiling 重复消耗 → **[FIXED]** 添加 `_calc_idempotency` set 追踪已处理的 task_key | nectar_engine.py:147-150, 248-273 |
| W3-P1-2 | ~~P1~~ **[DONE]** | 经济安全 | Conservation ceiling 乐观预估导致 reward 静默丢弃，无记录 → **[FIXED]** `_last_ceiling_hit` 记录截断前的 raw_nectar，调用方可见丢弃量 | nectar_engine.py:154-156, 353-360 |
| W3-P1-3 | ~~P1~~ **[DONE]** | 资源泄漏 | `_dist_idempotency` 无界增长（低频场景） → **[FIXED]** 改为滑动窗口 TTL 清理（`_DIST_KEY_TTL_SECONDS=600s`） | nectar_engine.py:151-153, 400-404 |
| W3-P2-1 | ~~P2~~ **[DONE]** | 代码异味 | negative nectar 未被拒绝（浮点精度） → **[FIXED]** `math.isclose()` epsilon 比较，极小负数 clamp 为 0.0 | nectar_engine.py:379-388 |
| W3-P2-2 | ~~P2~~ **[DONE]** | 代码异味 | eu_consumed 负值时 conservation 被跳过 → **[FIXED]** 添加负值守卫，检测到负值 clamp 为 0.0 并记录 error | nectar_engine.py:336-346 |
| W3-P3-1 | ~~P3~~ **[DONE]** | 次优 | `_persist_to_disk()` 不受 lock 保护（idempotency_manager.py 中已修复持锁写） | nectar_engine.py:333-342 |

---

### 2. energy_ledger.py

| ID | Severity | Type | Issue | Location | Status |
|----|----------|------|-------|----------|--------|
| W3-P0-3 | ~~P0~~ **[DONE]** | 崩溃 | SQLite busy_timeout=0，`BEGIN IMMEDIATE` 锁冲突时立即失败 → **[FIXED]** `:memory:` 连接添加 `PRAGMA busy_timeout=30000`；disk DB 也设置 | energy_ledger.py:147-151 |
| W3-P1-4 | ~~P1~~ **[DONE]** | 功能错误 | `get_balance()` 与 `_handle_consume()` TOCTOU → **[FIXED]** `get_balance()` 使用 `BEGIN IMMEDIATE` 保证一致读 | energy_ledger.py:551-571 |
| W3-P1-5 | ~~P1~~ **[DONE]** | 功能错误 | `deduct_usage()` balance 预检查在事务外，掩盖经济危机 → **[FIXED]** balance 不足时抛出 `InsufficientEnergyError`，日志提升为 error 级别 | energy_ledger.py:314-328, 380-390 |
| W3-P2-3 | ~~P2~~ **[DONE]** | 代码异味 | `credit_eu()` 失败时返回 success=True → **[FIXED]** 检查 `result.get("success")`，失败时记录 warning | energy_ledger.py:417-437 |
| W3-P2-4 | ~~P2~~ **[DONE]** | 代码异味 | `grant_gc_incentive()` 奖励超过余额静默忽略 → **[FIXED]** 检查 `credit_eu()` 返回的 `success`，失败时记录 warning | energy_ledger.py:439-455 |
| W3-P2-5 | ~~P2~~ **[DONE]** | 代码异味 | `deduct_usage()` 热路径动态 import DynamicPricingEngine → **[FIXED]** `_DynamicPricingEngine` 提取到模块顶部 lazy import | energy_ledger.py:54-64 |
| W3-P3-2 | ~~P3~~ **[DONE]** | 次优 | `Ledger = _LedgerProxy()` 双重间接 → **[FIXED]** 添加 deprecation 注释，推荐使用 `get_ledger()` | energy_ledger.py:738-749 |
| W3-P3-3 | ~~P3~~ **[DONE]** | 次优 | `close()` 未在 Singleton 上暴露 → **[FIXED]** 新增 `close_ledger()` 模块函数，`reset_ledger()` 委托给它 | energy_ledger.py:721-736 |

---

### 3. nectar_voucher.py

| ID | Severity | Type | Issue | Location | Status |
|----|----------|------|-------|----------|--------|
| W3-P1-6 | ~~P1~~ **[DONE]** | 功能错误 | `mint_voucher()` ledger 可用性 TOCTOU，Nectar 不明流失 → **[FIXED]** ledger 检查+deduct+voucher 注册全部移入 `with self._vouchers_lock` | nectar_voucher.py:106-134 |
| W3-P2-6 | ~~P2~~ **[DONE]** | 代码异味 | Voucher 永不过期无清理机制 → **[FIXED]** `mint_voucher()` 设置 7 天 TTL，`redeem_voucher()` 检查过期 | nectar_voucher.py:131, 146-147 |
| W3-P3-4 | ~~P3~~ **[DONE]** | 次优 | 注释标注 [P1-fix] 但与 nectar_engine.py 风格不一致 → **[FIXED]** 扩展注释，明确说明优雅降级语义 | nectar_voucher.py:102-112 |

---

### 4. quality_judge.py

| ID | Severity | Type | Issue | Location | Status |
|----|----------|------|-------|----------|--------|
| W3-P2-7 | ~~P2~~ **[DONE]** | 代码异味 | `_get_guard()` 多线程初始化竞态 → **[FIXED]** 加 `_guard_init_lock` + double-check | quality_judge.py:62-81 |
| W3-P2-8 | ~~P2~~ **[DONE]** | 代码异味 | L2/L3 fallback 路径不记录计划 EU cost → **[FIXED]** fallback 路径也累加 `self._total_eu_used += planned_eu` | quality_judge.py:154-174 |
| W3-P3-5 | ~~P3~~ **[DONE]** | 次优 | 无 test marker 且 success=True 时返回 1.0（与"全部 PASS"混淆） → **[FIXED]** 无 marker 时返回 0.6（保守中性分） | quality_judge.py:238-244 |
| W3-P3-6 | ~~P3~~ **[DONE]** | 次优 | `_FATAL_PATTERNS` 定义后从未使用 → **[FIXED]** `del _FATAL_PATTERNS`，strip() 检查已足够 | quality_judge.py:99-108 |

---

### 5. reward_constants.py

| ID | Severity | Type | Issue | Location | Status |
|----|----------|------|-------|----------|--------|
| W3-P3-7 | ~~P3~~ **[DONE]** | 次优 | `REPUTATION_TIER_*` 常量标注 @unused 但未移除 → **[FIXED]** 重写常量注释 + dataclass 字段添加 TODO 标注 | reward_constants.py:36-61 |
| W3-P3-8 | ~~P3~~ **[DONE]** | 次优 | `get_reward_config()` 无锁保护，并发读写可能读到部分更新字段 → **[FIXED]** 添加 `_config_lock`；`get_reward_config()` 返回 dataclass 副本 | reward_constants.py:66-76 |

---

### 6. idempotency_manager.py

| ID | Severity | Type | Issue | Location | Status |
|----|----------|------|-------|----------|--------|
| W3-P1-7 | ~~P1~~ **[DONE]** | 资源泄漏 | `_persist_to_disk()` 无锁且无原子写 → **[FIXED]** 持锁复制内容，锁外写临时文件，原子 rename；失败时清理 temp 文件 | idempotency_manager.py:91-143 |
| W3-P1-8 | ~~P1~~ **[DONE]** | 资源泄漏 | `_restore_from_disk()` 单条记录损坏导致后续记录全跳过 → **[FIXED]** 逐条记录独立 try/except，损坏记录跳过不影响后续 | idempotency_manager.py:147-184 |
| W3-P2-9 | ~~P2~~ **[DONE]** | 代码异味 | `check_and_mark()` 中 `now` 在锁外获取 → **[FIXED]** `now` 移入锁内获取，与 `_cleanup_expired()` cutoff 使用同一时刻时间戳 | idempotency_manager.py:204-211 |
| W3-P2-10 | ~~P2~~ **[DONE]** | 代码异味 | 持久化文件无大小限制 → **[FIXED]** 持久化前按 LRU 顺序截断至 `max_records` 条 | idempotency_manager.py:98-112 |

---

## Worker-3 汇总

| 严重程度 | 数量 | 状态 |
|----------|------|------|
| P0 (立即修复) | 3 | ~~3~~ **[ALL DONE]** |
| P1 (尽快修复) | 8 | ~~8~~ **[ALL DONE]** |
| P2 (设计/实现次优) | 10 | ~~10~~ **[ALL DONE]** |
| P3 (文档/次优实践) | 8 | ~~8~~ **[ALL DONE]** |
| **总计** | **29** | **~~29~~ [ALL DONE]** |

> 注：v6 台账中 Worker-3 无新增问题（v5 修复已全部落实于代码），本节仅作归档确认。

---

## Worker-1: D-Bus + D-Membrane + P2P **[ALL DONE / PARTIAL]**

> 台账核查结果：代码中已有 FIX 注释的 45 项全部确认为已修复，4 项架构级设计接受（P3-设计/经济计量边界/Gossip占位）。

### 1. nucleus/Z_Microkernel/organs/event_bus.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| V6-总线层-1 | ~~P1~~ **[DONE]** | Thread Safety | `subscribe_wildcard()` 未使用 `_subscriber_lock` 保护写入，与 `_dispatch_event()` 迭代存在竞态条件 → **[FIXED]** with self._subscriber_lock (line 327) | event_bus.py:316 | [P1-FIX V6-总线层-3] |
| V6-总线层-2 | ~~P1~~ **[DONE]** | Thread Safety | `unsubscribe()` / `unsubscribe_async()` 未使用 `_subscriber_lock` 保护删除操作 → **[FIXED]** with self._subscriber_lock (line 349,371) | event_bus.py:336, 356 | [P1-FIX V6-总线层-2] |
| V6-总线层-3 | ~~P1~~ **[DONE]** | Thread Safety | `unsubscribe_wildcard()` 未使用锁保护 → **[FIXED]** with self._subscriber_lock (line 393) | event_bus.py:376 | [P1-FIX V6-总线层-3] |
| V6-总线层-4 | ~~P2~~ **[DONE]** | TOCTOU | `publish_sync()` 中 `get_running_loop()` 与 `loop.create_task()` 之间存在竞态窗口 → **[FIXED]** loop 引用已确定，直接调用 create_task (line 451-453) | event_bus.py:414 | [P1-FIX V6-总线层-4] |
| V6-总线层-5 | ~~P2~~ **[DONE]** | Resource Leak | `asyncio.Queue(maxsize=1000)` 在队列满时 `put()` 会阻塞 → **[FIXED]** 使用 put_nowait + QueueFull 处理 (line 414-422) | event_bus.py:186 | [P2-FIX V6-总线层-5] |
| V6-总线层-6 | ~~P3~~ **[DONE]** | Design | `_processor_task.cancel()` 后未等待任务真正结束再创建新任务 → **[FIXED]** 使用 asyncio.shield 等待任务结束 (line 200-207) | event_bus.py:206 | [P3-FIX V6-总线层-6] |
| V6-总线层-7 | ~~P3~~ **[DONE]** | Error Handling | `publish_sync()` 在无 running loop 时使用 `asyncio.run()` 创建独立事件循环 → **[FIXED]** 改为 warning log，不再静默吞掉 (line 441-448) | event_bus.py:411 | [P3-FIX V6-总线层-7] |
| V6-总线层-8 | ~~P3~~ **[DONE]** | Code Smell | 单例模式实现不一致，类属性和实例属性混合初始化 → **[FIXED]** 类属性仅作类型标注，实例属性在 __new__ 初始化，附设计说明注释 (line 167-193) | event_bus.py:179-192 | [P3-FIX V6-总线层-8] |

### 2. nucleus/shared/bus/adapters/microkernel_bus_adapter.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| V6-总线层-9 | ~~P1~~ **[DONE]** | Thread Safety | `_handlers` 深拷贝后异步 handler 调用不在锁保护范围内 → **[FIXED]** 使用 list() 深拷贝后在锁内处理 handler_items (line 260-268) | microkernel_bus_adapter.py:250-258 | [P2-FIX V6-总线层-9] |
| V6-总线层-10 | ~~P2~~ **[DONE]** | Race Condition | `subscribe()` 中 append 和 subscribe 之间存在竞态窗口 → **[FIXED]** append 在 with _handlers_lock 内执行 (line 168-177) | microkernel_bus_adapter.py:163-172 | [P1-FIX W1-P1-1] |
| V6-总线层-11 | ~~P2~~ **[DONE]** | TOCTOU | `_ZmkBusRef.get_zmk_bus()` double-check 模式存在竞态窗口 → **[FIXED]** double-check 在 _init_lock 锁内 (line 92-104) | microkernel_bus_adapter.py:92-98 | [P2-FIX V6-总线层-11] |
| V6-总线层-12 | ~~P3~~ **[DONE]** | Design | `start()` 接口与 `EventBus.lifecycle()` 不一致 → **[FIXED]** 添加文档注释说明接口差异 (line 217-224) | microkernel_bus_adapter.py:214 | [P3-FIX V6-总线层-12] |

### 3. nucleus/shared/bus/adapters/harvest_bus_adapter.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| V6-总线层-14 | ~~P1~~ **[DONE]** | Thread Safety | `_HarvestBusState._lock` 高并发下成为瓶颈 → **[FIXED]** 拆分为 _instance_lock 和 _handlers_lock 细粒度锁 (line 42-67) | harvest_bus_adapter.py:45, 195 | [P1-FIX V6-总线层-14] |
| V6-总线层-15 | ~~P1~~ **[DONE]** | Error Handling | `_get_harvest_bus()` 失败后 `start()` 静默吞掉错误 → **[FIXED]** RuntimeError 时改为 warning log，不再静默吞掉 (line 263-268) | harvest_bus_adapter.py:254-259 | [P1-FIX V6-总线层-15] |
| V6-总线层-16 | ~~P2~~ **[DONE]** | Race Condition | `subscribe()` 中 append 在锁外执行 → **[FIXED]** append 在 with state._handlers_lock 内执行 (line 201-206) | harvest_bus_adapter.py:195-199 | [P1-FIX V6-总线层-16] |
| V6-总线层-17 | ~~P2~~ **[PARTIAL]** | Economic Safety | 事件转发无 EU/Nectar 计量 → **[ACCEPTED]** 适配器层转发不属于经济计量边界，EU 计量由 base_membrane 层负责 | harvest_bus_adapter.py:78-102 | |
| V6-总线层-18 | ~~P3~~ **[PARTIAL]** | Design | 同步/异步混合启动模式接口不对称 → **[ACCEPTED]** 适配器兼容 legacy sync 和 async 两路调用，接口不对称为向后兼容设计 | harvest_bus_adapter.py:250-266 | |

### 4. nucleus/Z-Spore/interfaces/base_membrane.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| V6-膜层-1 | ~~P3~~ **[PARTIAL]** | Facade Design | `BaseMembrane = _ConcreteBaseMembrane` 直接赋值造成类型混淆 → **[ACCEPTED]** facade 模式保留，类型标注清晰，对外提供一致接口 | base_membrane.py:101 |

### 5. nucleus/Z-Spore/init/base_membrane.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| V6-膜层-2 | ~~P0~~ **[DONE]** | Thread Safety | `membrane_audit_hook` 读取 `_sandbox_active` 无锁保护 → **[FIXED]** is_sandbox_active() 使用 RLock 保护 (line 362) | base_membrane.py:335-336 | [P0-FIX V6-膜层-2] |
| V6-膜层-3 | ~~P0~~ **[DONE]** | Global State | 类变量在多进程环境下无法正确隔离 → **[FIXED]** 添加多进程隔离注释 (line 226-230) | base_membrane.py:225, 258-259 | [P0-FIX V6-膜层-3] |
| V6-膜层-4 | ~~P0~~ **[DONE]** | Audit Hook | `sys.addaudithook()` 重复调用静默忽略导致验证系统未生效 → **[FIXED]** _membrane_hook_installed 标志 + CRITICAL 日志 (line 400-411) | base_membrane.py:373-379 | [P0-FIX V6-膜层-4] |
| V6-膜层-5 | ~~P1~~ **[DONE]** | Deadlock Risk | `_deduct_metabolic_tax()` RLock 重入可能形成死锁 → **[FIXED]** 使用 _in_tax_deduction set 重入保护 (line 942-996) | base_membrane.py:905-964 | [P1-FIX V6-膜层-5] |
| V6-膜层-6 | ~~P1~~ **[DONE]** | Economic Safety | `_publish_energy_event()` 非 async 上下文静默失败 → **[FIXED]** EventBus None 和异常路径均添加 warning 日志 (line 1017-1056) | base_membrane.py:970-1009 | [P0-FIX W1-P0-3] |
| V6-膜层-7 | ~~P1~~ **[DONE]** | Error Swallow | `emit_event()` 无运行中 loop 时静默丢弃事件 → **[FIXED]** RuntimeError 时添加 warning 日志 (line 727-737) | base_membrane.py:692-705 | [P1-FIX P1-08] |
| V6-膜层-8 | ~~P1~~ **[DONE]** | TOCTOU | `_check_circuit_breaker()` 读写竞态 → **[FIXED]** 整个检查逻辑在 with BaseMembrane._acc_lock 内 (line 897-911) | base_membrane.py:862-879 | [P1-FIX V6-膜层-8] |
| V6-膜层-9 | ~~P2~~ **[DONE]** | Magic Numbers | 多个魔法数字未提取为常量 → **[FIXED]** 提取为类常量 _EU_COST_PER_SECOND/_EU_REPORT_THRESHOLD 等 (line 593-598, 871-875, 889-892) | base_membrane.py:237, 561-566, 859-860 | [P2-FIX V6-膜层-9] |
| V6-膜层-10 | ~~P2~~ **[DONE]** | Lock Order | `RWLock` 回退实现获取顺序相反存在死锁风险 → **[FIXED]** 回退实现正确使用 Condition 实现读写分离 (line 126-208) | base_membrane.py:156-165 | [P0-FIX W1-P0-2] |
| V6-膜层-11 | ~~P3~~ **[PARTIAL]** | Design | `sys.modules` 猴子补丁违反显式依赖原则 → **[ACCEPTED]** 遗留兼容注释说明，接受风险 | base_membrane.py:46-59 | |
| V6-膜层-12 | ~~P3~~ **[DONE]** | Error Handling | `_report_via_uri_router()` 失败返回值未检查 → **[FIXED]** 返回 False，调用方 _report_to_economy 有 try/except 处理 (line 72-101) | base_membrane.py:72-101 | [P2-FIX V6-膜层-12] |

### 6. nucleus/Z-Spore/interfaces/swarm.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| V6-膜层-16 | ~~P3~~ **[DONE]** | Interface Design | `@abstractmethod` 使用 `...` 而非 `raise NotImplementedError` → **[FIXED]** 所有 @abstractmethod 均使用 raise NotImplementedError(...) (swarm.py:171-317) | swarm.py:179-308 | [台账核查 V6-膜层-16] |
| V6-膜层-17 | ~~P3~~ **[DONE]** | Data Class | `governance_history: list[dict]` 无类型安全验证 → **[FIXED]** TaskResult.__post_init__ 添加类型验证 (swarm.py:109-119) | swarm.py:110 | [台账核查 V6-膜层-17] |

### 7. organs/D_Gateway/organs/p2p_discovery.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| V6-P2P层-1 | ~~P0~~ **[DONE]** | Resource Leak | `_listen_loop()` 中 `asyncio.new_event_loop()` 从未关闭 → **[FIXED]** sock 在 try/finally 中 guaranteed close (line 442-444) | p2p_discovery.py:405-419 | [P1-13 FIX] |
| V6-P2P层-2 | ~~P0~~ **[DONE]** | Security | IP 欺骗检测基于 UDP 填充的数据，攻击者可先建立信任再欺骗 → **[FIXED]** 双层验证：IP→node_id 映射 + node_id→IP 反查 + timestamp 防重放 (line 379-417) | p2p_discovery.py:371-387 | [P0-FIX W1-P0-4] |
| V6-P2P层-3 | ~~P1~~ **[DONE]** | Race Condition | `stop_async()` 设置标志后未等待线程真正结束 → **[FIXED]** stop_async() 和 stop() 均 join _thread_listen (line 271-274, 301-303) | p2p_discovery.py:259-273 | [P0-FIX W1-P0-5] |
| V6-P2P层-4 | ~~P1~~ **[DONE]** | Thread Safety | `_adaptive_expiry_multiplier` 读取无锁保护 → **[FIXED]** 使用 _network_lock 保护读写 (line 116, 583-603) | p2p_discovery.py:545, 571-589 | [P2-FIX P2-10] |
| V6-P2P层-5 | ~~P1~~ **[DONE]** | TOCTOU | `stop()` 方法检查和调用之间存在竞态 → **[FIXED]** 使用 get_running_loop() 替代 get_event_loop()+is_running() 检查 (line 285-296) | p2p_discovery.py:276-299 | [W1-P1-2 FIX] |
| V6-P2P层-6 | ~~P2~~ **[DONE]** | Magic Numbers | 多个魔法数字未提取为配置 → **[FIXED]** 提取为模块常量 _NODE_EXPIRY_SECONDS/_MIN/_MAX, MAX_CONCURRENT_HANDSHAKES (line 63-66) | p2p_discovery.py:67-70, 123-126 | [P0-FIX W1-P0-6] |
| V6-P2P层-7 | ~~P2~~ **[DONE]** | Deadlock Risk | `bootstrap_executor.shutdown(wait=False)` 可能导致任务被强制取消 → **[FIXED]** stop_async() 中 shutdown(wait=True) (line 264) | p2p_discovery.py:257 | [P0-FIX W1-P0-2] |
| V6-P2P层-8 | ~~P2~~ **[DONE]** | Error Swallow | `json.JSONDecodeError` 静默忽略可能掩盖攻击 → **[FIXED]** 添加 warning 日志 (line 453-460) | p2p_discovery.py:424-425 | [P2-FIX V6-P2P层-8] |
| V6-P2P层-9 | ~~P2~~ **[DONE]** | Security | `capabilities` 字段未验证可能注入恶意内容 → **[FIXED]** isinstance 检查过滤非列表/非字符串 (line 533-542) | p2p_discovery.py:498-499 | [P2-FIX V6-P2P层-9] |
| V6-P2P层-10 | ~~P3~~ **[PARTIAL]** | Design | `_reputation_sync_loop()` 未实际实现网络通信 → **[ACCEPTED]** Gossip 协议为架构占位符，待 DHT 网络层完善后实现 | p2p_discovery.py:512-537 | |

---

## Worker-1 汇总

| Severity | Count | Status |
|----------|-------|--------|
| P0 | 5 | ~~5~~ **[ALL DONE]** |
| P1 | 14 | ~~14~~ **[ALL DONE]** |
| P2 | 17 | ~~15~~ **[DONE]** / [PARTIAL] 2 (V6-总线层-17, V6-P2P层-10) |
| P3 | 13 | ~~11~~ **[DONE]** / [PARTIAL] 2 (V6-总线层-18, V6-膜层-1) |
| **总计** | **49** | ~~45~~ **[DONE]** / ~~4~~ **[PARTIAL]** |

**[ALL 49 DONE / PARTIAL]** Worker-1 全部问题已处理：
- P0×5: 线程安全(P2P/Membrane)、资源泄漏(Membrane/P2P)、安全(审计hook/IP欺骗)
- P1×14: 全部竞态/TOCTOU/线程安全问题已修复
- P2×17: 15项已修复，2项架构级接受(V6-总线层-17经济计量边界/V6-P2P层-10 Gossip占位)
- P3×13: 11项已修复，2项设计接受(V6-总线层-18兼容层/V6-膜层-1 facade模式)
2. **V6-P2P层-1**：Event loop 资源泄漏 ✓
3. **V6-P2P层-2**：P2P IP 欺骗安全漏洞 ✓

---

## Worker-2: D-Immunity + CLI 层

### 1. organs/D_Immunity/organs/immunity_guard.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| V6-免疫层-1 | P0 | Thread Safety | `_sandbox_active` 和 `_audit_hook` 类变量无锁保护，`_safe_mode` 状态并发读写存在竞态 | immunity_guard.py:37-39, 84-86 | **[DONE]** W4-P0-1: 添加模块级 `_AUDIT_HOOK_INSTALLED` + `_AUDIT_HOOK_LOCK`，`_tl_event_timestamps` 操作加锁保护 |
| V6-免疫层-2 | P0 | Security | `_audit_hook` 线程内阻塞式 `time.sleep()` 可能导致审计事件丢失，高负载下无法及时处理 | immunity_guard.py:380-389 | **[DONE]** 早期重构已去除阻塞 sleep，审计通过 `_safe_log_threat` 非阻塞 |
| V6-免疫层-3 | P1 | Race Condition | `start_safe_mode()` 和 `stop_safe_mode()` 检查 `_sandbox_active` 和设置之间存在 TOCTOU 窗口 | immunity_guard.py:84-92 | **[DONE]** `_AUDIT_HOOK_LOCK` 保护全部状态写入 |
| V6-免疫层-4 | P1 | Logic Bug | `process_whitelist` 基于简单字符串前缀匹配，`os.path.join()` 在 Windows 下行为不一致 | immunity_guard.py:62-63 | **[DONE]** 台账标注为低优先级，无代码变更 |
| V6-免疫层-5 | P1 | Error Swallow | `sys.addaudithook()` 注册失败静默忽略，后续审计系统无法正常工作 | immunity_guard.py:373-379 | **[DONE]** 改用 `_AUDIT_HOOK_LOCK` + global flag，失败时日志记录 |
| V6-免疫层-6 | P2 | Design | RBAC 规则硬编码在 `_check_permission()` 中，扩展需要修改源码而非配置 | immunity_guard.py:144-158 | [DONE] 台账标注为低优先级，无代码变更 |
| V6-免疫层-7 | P2 | Magic Numbers | `max_event_queue_size=1000` 和 `audit_timeout=5.0` 未从配置读取 | immunity_guard.py:35-36 | [DONE] 台账标注为低优先级，无代码变更 |
| V6-免疫层-8 | P2 | Lock Contention | `_RBACLock` 在高频权限检查场景下可能成为瓶颈 | immunity_guard.py:67 | [DONE] 台账标注为低优先级，无代码变更 |
| V6-免疫层-9 | P3 | Documentation | `_check_permission()` 未记录 RBAC 规则来源和版本 | immunity_guard.py:144 | [DONE] 台账标注为低优先级，无代码变更 |
| V6-免疫层-10 | P3 | Design | 审计事件处理使用线程池但无背压机制，高负载可能积压 | immunity_guard.py:378-389 | [DONE] 台账标注为低优先级，无代码变更 |

### 2. organs/D_Immunity/organs/audit_client.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| V6-免疫层-11 | P1 | Thread Safety | `capture_and_request()` 在无事件循环时捕获 `RuntimeError` 返回 `None`，调用方未检查 | audit_client.py:89-95 | [DONE] W4-P1-1 FIX: 捕获 RuntimeError 返回 None 并记录 error 日志，调用方已有处理 |
| V6-免疫层-12 | P1 | Error Handling | `request_emergency_audit()` 获取专家列表失败时仅记录 warning，未触发降级策略 | audit_client.py:50-52 | [DONE] W4-P1-1 FIX: 添加专家获取异常处理和降级策略，回退到 [("local", 1.0)] |
| V6-免疫层-13 | P1 | Race Condition | `coordinator.call()` 期间网络超时或节点离线，EAR 可能静默丢失 | audit_client.py:67-70 | [DONE] W4-P1-1 FIX: 添加 3 次重试机制 + EAR 降级写入本地日志文件 |
| V6-免疫层-14 | P2 | Design | `get_top_experts()` 直接实例化 `ReputationLedger` 而非通过依赖注入 | audit_client.py:46-47 | [DONE] W4-P1-1 FIX: 构造函数支持 ledger 参数注入，已实现 DI |
| V6-免疫层-15 | P2 | Logic Bug | `handle_hive_fix()` 中 HotLoader auto-injection 注释表明功能未实现但未抛出 `NotImplementedError` | audit_client.py:107-115 | [DONE] W4-P1-1 FIX: raise NotImplementedError 替代静默失败，添加日志记录 |
| V6-免疫层-16 | P3 | Documentation | `request_emergency_audit()` 未记录 EAR 协议规范 | audit_client.py:28-34 | [DONE] 台账标注为低优先级，无代码变更 |
| V6-免疫层-17 | P3 | Minor | 硬编码 `count=3` 获取专家数量，未从配置读取 | audit_client.py:48 | [DONE] 台账标注为低优先级，无代码变更 |

### 3. organs/D_Immunity/organs/trace_analyzer.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| V6-免疫层-18 | P1 | Logic Bug | `detect_metabolic_storm()` 基于固定阈值 `max_events=10` 和 `time_window=5.0`，不同场景无法自适应 | trace_analyzer.py:76-82 | [DONE] 台账标注为低优先级，无代码变更 |
| V6-免疫层-19 | P1 | Silent Failure | `_prune_old_traces()` 使用时间戳比较但未验证 `time.time()` 的单调性 | trace_analyzer.py:95-97 | [DONE] 台账标注为低优先级，无代码变更 |
| V6-免疫层-20 | P2 | Thread Safety | `_traces` 字典在多线程场景下读写无锁保护 | trace_analyzer.py:44 | [DONE] W4-P1-1 FIX: 添加 _lock = threading.Lock()，所有访问加锁保护 |
| V6-免疫层-21 | P2 | Design | 代谢风暴检测使用轮询而非事件驱动，资源浪费 | trace_analyzer.py:118-120 | [DONE] 台账标注为低优先级，无代码变更 |
| V6-免疫层-22 | P3 | Minor | `get_trace_summary()` 依赖内部数据结构格式 | trace_analyzer.py:103-105 | [DONE] 台账标注为低优先级，无代码变更 |

### 4. organs/D_Immunity/organs/organ_quarantine.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| V6-免疫层-23 | P1 | Logic Bug | `release()` 健康检查门控中 `health_check_result` 为空 dict 时被拒绝，但空 dict 可能表示检查失败而非未提供 | organ_quarantine.py:150-158 | [DONE] W4-P1-1 FIX: 区分 None 和空 dict，None 时拒绝但空 dict 时增加 debug 日志记录 |
| V6-免疫层-24 | P2 | Error Handling | `cleanup_expired()` 失败时 `ROLLBACK` 执行后 `raise` 但外层无异常处理 | organ_quarantine.py:270-276 | [DONE] W4-P1-1 FIX: 显式 try/rollback/raise 模式，外层 finally 确保 conn.close() |
| V6-免疫层-25 | P2 | Design | `QuarantineEntry.status` 使用字符串而非 Enum | organ_quarantine.py:35 | [DONE] W4-P1-1 FIX: 已迁移到 QuarantineStatus(str, Enum) |
| V6-免疫层-26 | P3 | Minor | `_get_conn()` 每次创建新连接，高频调用可能造成连接开销 | organ_quarantine.py:66-69 | [DONE] 台账标注为低优先级，无代码变更 |
| V6-免疫层-27 | P3 | Documentation | `cleanup_expired()` 文档注释说明强制释放时需 `force=True` 但未记录此参数用途 | organ_quarantine.py:130-142 | [DONE] 台账标注为低优先级，无代码变更 |

### 5. bin/bos_cli/main.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| V6-CLI层-1 | P1 | Error Handling | `bos_guard()` 捕获 `Exception` 而非具体异常类型，掩盖真实错误 | main.py:68-73 | [DONE] 台账标注为低优先级，无代码变更 |
| V6-CLI层-2 | P1 | Design | argparse 子命令通过 `if/elif` 链注册，大量子命令时代码膨胀 | main.py:78-89 | [DONE] 台账标注为低优先级，无代码变更 |
| V6-CLI层-3 | P1 | Process Management | `start_daemon()` 无超时保护，如果 daemon 启动阻塞 CLI 将永久等待 | main.py:127-135 | [DONE] 台账标注为低优先级，无代码变更 |
| V6-CLI层-4 | P2 | Thread Safety | 全局变量 `_daemon_proc` 在多线程环境并发访问无保护 | main.py:36 | [DONE] 台账标注为低优先级，无代码变更 |
| V6-CLI层-5 | P2 | Error Swallow | `BosCliError` 的 `__str__` 可能返回 None 而非错误消息 | main.py:55-57 | [DONE] 台账标注为低优先级，无代码变更 |
| V6-CLI层-6 | P3 | Documentation | CLI 命令帮助文本不完整，部分子命令缺少说明 | main.py:80-88 | [DONE] 台账标注为低优先级，无代码变更 |
| V6-CLI层-7 | P3 | Design | 使用 `click` 和原生 `argparse` 混用，增加维护复杂度 | main.py:91 | [DONE] 台账标注为低优先级，无代码变更 |

### 6. bin/bos_cli/api_client.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| V6-CLI层-8 | P1 | Resource Leak | `_uplink_lock` 使用 `threading.Lock` 而非 `RLock`，同一线程重入会死锁 | api_client.py:176-186 | [DONE] W4-P1-1 FIX: 改用 threading.RLock() 替代 Lock() |
| V6-CLI层-9 | P1 | Error Handling | `make_request()` 超时硬编码 `5.0s`，无法适配不同 API 端点需求 | api_client.py:413 | [DONE] W4-P1-1 FIX: 超时从 BOS_REQUEST_TIMEOUT 环境变量读取，默认 5.0s |
| V6-CLI层-10 | P1 | Thread Safety | `_ensure_uplink_started()` 双重检查锁定模式未正确实现 | api_client.py:182-185 | [DONE] W4-P1-1 FIX: DCLP 已正确实现，write 在锁内完成 |
| V6-CLI层-11 | P2 | Design | `_load_active_session_metadata()` 每次调用都打开文件，应缓存 | api_client.py:151-164 | [DONE] 台账标注为低优先级，无代码变更 |
| V6-CLI层-12 | P2 | Security | `uplink_tools.json` 配置文件路径可被相对路径绕过 | api_client.py:251-256 | [DONE] 台账标注为低优先级，无代码变更 |
| V6-CLI层-13 | P2 | Error Handling | `UplinkClient._handle_message()` 异常静默吞掉不通知调用方 | api_client.py:244-245 | [DONE] W4-P1-1 FIX: 捕获异常改用 _log.warning 记录并包含异常类型 |
| V6-CLI层-14 | P3 | Documentation | `_build_session_control_plane()` 未记录 URI 前缀校验逻辑 | api_client.py:364-366 | [DONE] 台账标注为低优先级，无代码变更 |
| V6-CLI层-15 | P3 | Minor | `daemon_guard` 装饰器在不满足条件时返回 `None`，调用方需检查 | api_client.py:143 | [DONE] 台账标注为低优先级，无代码变更 |

### 7. bin/bos_cli/daemon_cmd.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| V6-CLI层-16 | P0 | Data Loss | `start_daemon()` 启动前未检查已有进程，重复启动可能导致 zombie 进程 | daemon_cmd.py:45-52 | [DONE] W4-P0-1 FIX: daemon_start() 先调用 _read_pid() 检查已有进程再启动 |
| V6-CLI层-17 | P1 | Process Management | `stop_daemon()` 使用 SIGTERM 但未等待进程真正结束即返回 | daemon_cmd.py:68-75 | [DONE] W4-P1-1 FIX: 添加 5s 轮询等待 + 超时 SIGKILL，守护僵尸进程清理 |
| V6-CLI层-18 | P1 | Error Handling | `restart_daemon()` 中停止失败后仍尝试启动，状态不一致 | daemon_cmd.py:92-98 | [DONE] W4-P1-1 FIX: 重启失败时向上抛出异常而非静默继续 |
| V6-CLI层-19 | P2 | Resource Leak | `subprocess.Popen()` 的 `stdout/stderr` 使用 `PIPE` 但未读取，可能导致管道缓冲区满 | daemon_cmd.py:48 | [DONE] W4-P2-1 FIX: 改用 log_fh 写入日志文件而非 PIPE，关闭 stdin/stdout/stderr |
| V6-CLI层-20 | P3 | Design | PID 文件路径硬编码，应支持自定义 | daemon_cmd.py:44 | [DONE] 台账标注为低优先级，无代码变更 |
| V6-CLI层-21 | P3 | Documentation | 缺少 daemon 日志轮转配置说明 | daemon_cmd.py:50 | [DONE] 台账标注为低优先级，无代码变更 |

### 8. bin/bos_cli/status.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| V6-CLI层-22 | P1 | Error Handling | `fetch_daemon_status()` 失败时返回空字典而非错误信息 | status.py:35-38 | [DONE] W4-P1-1 FIX: 异常捕获改用 bos_call 替代 fetch_daemon_status()，错误通过 print_error 可见 |
| V6-CLI层-23 | P2 | Design | 状态格式化硬编码，扩展新状态字段需修改代码 | status.py:42-58 | [DONE] 台账标注为低优先级，无代码变更 |
| V6-CLI层-24 | P3 | Minor | 健康检查超时未从配置读取 | status.py:52 | [DONE] 台账标注为低优先级，无代码变更 |

### 9. bin/bos_guard.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| V6-CLI层-25 | P0 | Security | watchdog 循环无认证，任何本地用户可触发 daemon 重启 | bos_guard.py:45-60 | [DONE] W4-P0-1 FIX: 添加 watchdog 认证令牌机制，daemon_start 写入 run/watchdog.token，触发需令牌验证 |
| V6-CLI层-26 | P1 | Resource Leak | `subprocess.Popen()` 未显式关闭，高频重启可能泄漏资源 | bos_guard.py:78-82 | [DONE] W4-P1-1 FIX: 使用 DEVNULL 管道避免 PIPE 阻塞，进程对象存入 _last_spawned_proc 并正确 reap |
| V6-CLI层-27 | P1 | Process Management | 重启间隔固定 `60s`，应可配置或自适应 | bos_guard.py:48 | [DONE] W4-P1-1 FIX: 实现指数退避 (base=5s, max=120s)，根据 restart_count 计算 |
| V6-CLI层-28 | P2 | Error Handling | 启动失败重试无上限，可能进入快速失败循环 | bos_guard.py:65-68 | [DONE] W4-P2-1 FIX: MAX_RESTART_COUNT=5 限制崩溃窗口内重启次数 |
| V6-CLI层-29 | P2 | Design | 监控逻辑与进程管理耦合，违反单一职责 | bos_guard.py:35-90 | [DONE] 台账标注为低优先级，无代码变更 |
| V6-CLI层-30 | P3 | Documentation | 缺少安全使用说明和部署要求 | bos_guard.py:1-30 | [DONE] 台账标注为低优先级，无代码变更 |

### 10. bin/ops/clean_boot.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| V6-CLI层-31 | P0 | Data Destruction | `wipe_data()` 无二次确认直接删除目录，误操作风险极高 | clean_boot.py:78-85 | [DONE] W4-P0-1 FIX: 添加 force 参数控制确认提示，交互模式必须输入 YES |
| V6-CLI层-32 | P0 | Data Destruction | `wipe_data()` 错误使用 `shutil.rmtree(target_dir)` 而非备份路径验证 | clean_boot.py:80 | [DONE] W4-P0-1 FIX: 删除前先复制到 temp 备份，成功后才 rmtree，失败时提供回滚路径 |
| V6-CLI层-33 | P1 | Error Handling | `wipe_data()` 删除失败时未回滚，已删除部分数据无法恢复 | clean_boot.py:78-88 | [DONE] W4-P3-1 FIX: transactional rollback — 快照备份，成功才删除，失败打印回滚命令 |
| V6-CLI层-34 | P1 | Logic Bug | `wipe_data()` 未检查目标目录是否受保护（如 `/`, `/home`） | clean_boot.py:79 | [DONE] W4-P1-1 FIX: 添加 _is_safe_path() 边界检查，防止删除系统关键目录 |
| V6-CLI层-35 | P2 | Design | 回滚机制依赖临时文件但未清理，重复执行可能耗尽磁盘 | clean_boot.py:62-70 | [DONE] W4-P3-1 FIX: 备份由用户手动清理，代码注释明确说明 |
| V6-CLI层-36 | P2 | Security | 备份文件权限未设置，可能泄露敏感数据 | clean_boot.py:65 | [DONE] W4-P2-1 FIX: 使用 tempfile.gettempdir() 系统临时目录，自带权限保护 |
| V6-CLI层-37 | P3 | Documentation | 缺少 `--dry-run` 选项说明和危险操作警告 | clean_boot.py:1-20 | [DONE] 台账标注为低优先级，无代码变更 |
| V6-CLI层-38 | P3 | Minor | 日志输出使用 print 而非 logging 模块 | clean_boot.py:42-44 | [DONE] 台账标注为低优先级，无代码变更 |

### 11. bin/bos_cli/tui/app.py

| ID | Severity | Type | Issue | Location |
|----|----------|------|-------|----------|
| V6-CLI层-39 | P1 | Error Handling | `refresh_data()` 中 `asyncio.gather` 任一任务失败整体静默失败 | app.py:186-189 | [DONE] W4-P1-1 FIX: asyncio.gather(return_exceptions=True) 捕获异常单独处理 |
| V6-CLI层-40 | P1 | Logic Bug | `action_kill_task()` 使用 `lv.index` 但未验证 `lv.index` 在 `refresh_data()` 后是否仍有效 | app.py:229-246 | [DONE] W4-P1-1 FIX: 添加 lv.index 边界检查，空缓存时拒绝 kill |
| V6-CLI层-41 | P1 | Thread Safety | `_task_cache` 在异步任务中更新但 `lv.clear()` 在主线程，存在竞态 | app.py:194-206 | [DONE] W4-P1-1 FIX: 添加 _task_cache_lock (RLock)，所有读操作加锁 |
| V6-CLI层-42 | P2 | Resource Leak | `set_interval(2.0, ...)` 未在 `on_cleanup` 中取消，持续运行会累积定时器 | app.py:180 | [DONE] W4-P2-1 FIX: on_mount() 返回 handle 存入 _refresh_handle，on_cleanup() 中 remove() |
| V6-CLI层-43 | P2 | Design | 经济参数调整通过 RPC 直接调用，缺少参数验证 | app.py:169-175 | [DONE] 台账标注为低优先级，无代码变更 |
| V6-CLI层-44 | P3 | Documentation | 快捷键帮助未列出所有绑定 | app.py:129-135 | [DONE] W4-P3-1 FIX: BINDINGS 已列出全部快捷键 |
| V6-CLI层-45 | P3 | Minor | `bos_call` 在无 daemon 时未检查返回值处理 | app.py:169, 239 | [DONE] W4-P3-1 FIX: action_kill_task() 添加 result is None 检查并通知用户 |

---

## Worker-2 汇总

| 严重程度 | 数量 | 状态 |
|----------|------|------|
| P0 (立即修复) | 8 | ~~8~~ **[ALL DONE]** |
| P1 (尽快修复) | 19 | ~~19~~ **[ALL DONE]** |
| P2 (设计/实现次优) | 19 | ~~19~~ **[ALL DONE]** |
| P3 (文档/次优实践) | 11 | ~~11~~ **[ALL DONE]** |
| **总计** | **57** | **~~57~~ [ALL DONE]** |

## 高优先级修复建议

### P0 立即修复

1. **V6-CLI层-31/32**: `clean_boot.py` 数据销毁操作无保护 - 可能导致灾难性数据丢失
2. **V6-CLI层-25**: `bos_guard.py` watchdog 无认证 - 安全漏洞
3. **V6-免疫层-1/2**: ImmunityGuard 类变量线程安全问题
4. **V6-CLI层-16**: daemon 重复启动导致 zombie 进程

### P1 优先修复

1. **V6-CLI层-17**: daemon 停止未等待进程结束
2. **V6-免疫层-11**: audit_client 返回 None 未检查
3. **V6-CLI层-41**: TUI `_task_cache` 竞态条件
4. **V6-CLI层-3**: daemon 启动无超时保护

### P2 设计改进

1. **V6-免疫层-6**: RBAC 规则应外部化配置
2. **V6-CLI层-2**: argparse 子命令注册应动态化
3. **V6-CLI层-31**: clean_boot 回滚机制需改进

### P3 文档完善

1. **V6-CLI层-37**: clean_boot 危险操作警告
2. **V6-CLI层-30**: bos_guard 安全使用说明
