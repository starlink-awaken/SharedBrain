---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# 架构技术债务台账 V7（深度并行审查版）
Generated: 2026-04-07
Status: RALPH ITERATION 3 — 审查完成，93个问题全部处理（70已修复/23接受/0待修复）
Source: 6 parallel agents — Memory/Execution, Immunity, Bus/Membrane/P2P, Economy, CLI

---

## P0 — 崩溃/数据销毁/经济安全（立即修复）

| ID | 领域 | 文件 | 问题 | 状态 |
|----|------|------|------|--------|
| P0-01 | CLI | `bin/bos_cli/api_client.py:271` | `SAFE_TOOLS`从JSON加载无hardcoded fallback；JSON缺失时RuntimeError硬崩溃 | [DONE] |
| P0-02 | CLI | `bin/bos_guard.py:109` | `revive_daemon()`直接调用绕过fork-bomb守卫；MAX_RESTART_COUNT检查仅在main_loop中 | [DONE] |
| P0-03 | CLI | `bin/bos_guard.py:98` | `import psutil`在函数内部而非模块级；每次健康检查都重新加载模块 | [DONE] |
| P0-04 | CLI | `bin/ops/clean_boot.py:117` | `shutil.rmtree`不在try/except内；rollback状态可能不一致 | [DONE] |
| P0-05 | Bus | `swarm.py:88,109-123` | `daemon=True`+SIGTERM时子进程被强制终止无优雅退出；in-flight任务丢失 | [ACCEPTED] |
| P0-06 | Bus | `p2p_discovery.py:366-377` | `_listen_loop` socket在try外创建；setsockopt/bind异常时FD泄漏 | [DONE] |
| P0-07 | Bus | `base_membrane.py:51-59` | `sys.modules` monkey-patch在导入时；进程级副作用跨进程状态污染 | [ACCEPTED] |
| P0-08 | Economy | `nectar_engine.py:365` | `_session_eu`更新无配对`_session_nectar`；crash后Conservation ceiling永久漂移 | [ACCEPTED] |
| P0-09 | Economy | `nectar_voucher.py:118-141` | `deduct_eu`在锁外执行；nectar扣费后process crash则voucher永不注册，nectar永久丢失 | [DONE] |
| P0-10 | Economy | `energy_ledger.py:525` | `adjust_worker_leverage`用隐式事务而非BEGIN IMMEDIATE；与deduct_usage/credit_eu锁语义不一致 | [DONE] |
| P0-11 | Economy | `reputation_ledger.py:305-319` | 硬编码"valid-sig"签名验证；生产环境无BOS_DEV_MODE则所有handshake永久失败 | [DONE] |

---

## P1 — 功能错误/数据竞争/经济安全（尽快修复）

| ID | 领域 | 文件 | 问题 | 状态 |
|----|------|------|------|--------|
| P1-01 | Bus | `event_bus.py:267,287` | `_dispatch_event`读`_wildcard_subscribers`无锁；`subscribe_wildcard`写持有锁——读写竞态 | [DONE] |
| P1-02 | Bus | `event_bus.py:178,191` | `_rlock`在async上下文可能死锁（当前仅sync持有，但设计脆弱） | [DONE] |
| P1-03 | Bus | `harvest_bus_adapter.py:34-67` | `_HarvestBusState`单例process全局；fork/多tenant场景handler状态渗透 | [DONE] |
| P1-04 | Bus | `swarm.py:96-107` | `monitor()`持有`_processes_lock`调用`_spawn_worker()`；非重入Lock二次acquire必然死锁 | [DONE] |
| P1-05 | Bus | `synapse_router.py:235,326-350` | `_pending` dict无锁；`_cleanup_stale_pending`迭代+pop无同步；并发route()导致RuntimeError | [DONE] |
| P1-06 | Bus | `base_membrane.py:72-101` | `_report_via_uri_router`每次调用创建新URIRouter实例；无锁导致连接耗尽 | [DONE] |
| P1-07 | Bus | `base_membrane.py:91-97` | `loop.create_task()` fire-and-forget无await；loop关闭前EU报告可能永久丢失 | [DONE] |
| P1-08 | Bus | `p2p_discovery.py:323-362` | `_broadcast_loop`每次方法调用创建新socket+event loop；restart时旧资源未关闭 | [DONE] |
| P1-09 | Execution | `hatcher.py:864-908` | EU预扣费仅在cli_subprocess路径；internal_thread和agent_cli完全跳过 | [DONE] |
| P1-10 | Execution | `hatcher.py:911-1035` | `_hatch_internal_thread`不调用deduct_eu；EU预算不记账 | [DONE] |
| P1-11 | Execution | `hatcher.py:1113-1301` | `_hatch_agent_cli`不调用deduct_eu；EU预算不记账 | [DONE] |
| P1-12 | Execution | `hatcher.py:853-908` | EU扣费与进程启动非原子；except块吞掉所有异常且不告知调用方 | [DONE] |
| P1-13 | Execution | `bid_validator.py:51,72-78,103-105` | `_recent_prices`读写无锁；多线程validate_bid导致数据竞争 | [DONE] |
| P1-14 | Execution | `bid_validator.py:49,93-100` | `_bid_timestamps`读写无锁；同上数据竞争 | [DONE] |
| P1-15 | Memory | `role_runtime_state_sqlite.py:142-148` | `update_state()` TOCTOU——load_state在锁外读取，save_state在锁内写入；并发更新丢失 | [DONE] |
| P1-16 | Memory | `cell_coordinator.py:1248-1253` | `get_cell_coordinator()`单例检查无锁；两线程同时调用创建两个实例 | [DONE] |
| P1-17 | Memory | `cell_coordinator.py:850-861` | `_get_write_lock()`返回no-op async context manager；`query_with_consistency_check`无实际互斥 | [DONE] |
| P1-18 | Memory | `crystallization_gate.py:537,549` | `_check_repetition`和`_check_repetition_by_key`种子值不一致；相同事件不同计数 | [DONE] |
| P1-19 | Memory | `crdt_engine.py:173` | `get_diff()`的limit参数用户可控无上限；`_DEFAULT_DIFF_LIMIT`仅是默认值非 ceiling | [DONE] |
| P1-20 | Memory | `crdt_engine.py:239-258` | `apply_sync()`的skipped_count混杂CRDT拒绝/visibility过滤/重复跳过；调用方无法区分 | [DONE] |
| P1-21 | Immunity | `immunity_guard.py:315-327` | RBAC cache TOCTOU——锁在DB查询前释放；两线程同时查空缓存都写入 | [DONE] |
| P1-22 | Immunity | `audit_client.py:96-108` | `os.remove`在bare except内；MemoryError被静默吞掉 | [DONE] |
| P1-23 | Immunity | `organ_quarantine.py:274,294` | `cleanup_expired`关闭持久_conn；所有后续操作收到"Cannot operate on closed database" | [DONE] |
| P1-24 | Immunity | `permission_checker.py:60-77` | `_init_db`非sqlite3异常时连接泄漏 | [DONE] |
| P1-25 | Immunity | `permission_guard.py:285-311` | `_permission_cache` dict完全没有锁保护 | [DONE] |
| P1-26 | Economy | `nectar_engine.py:329-367` | Conservation constraint返回值在锁外；并发distribute()可在返回前修改session_nectar | [DONE] |
| P1-27 | Economy | `nectar_engine.py:340-346` | 无eu_consumed上限；恶意值完全绕过conservation ceiling | [DONE] |
| P1-28 | Economy | `nectar_voucher.py:109-115` | ledger null-check在锁内但deduct_eu在锁外——不一致状态窗口 | [DONE] |
| P1-29 | Economy | `energy_ledger.py:525-541` | `_PersistentConn.__exit__`在success时commit两次——脆弱，依赖SQLite容忍 | [DONE] |
| P1-30 | Economy | `energy_ledger.py:515-545` | `adjust_worker_leverage`失败被RewardEngine静默忽略 | [DONE] |
| P1-31 | Economy | `quality_judge.py:203-216` | `guard.check_permission`接口可能与Z-Spore archetype漂移；无运行时类型检查 | [DONE] |
| P1-32 | Economy | `reputation_ledger.py:196-208` | `get_reputation`衰减计算可读取并发report_outcome的torn last_updated | [DONE] |
| P1-33 | Economy | `reputation_ledger.py:93-139` | `report_outcome`无行级锁；并发调用last-writer-wins，中间更新丢失 | [DONE] |
| P1-34 | Economy | `reward_engine.py:1-13` | docstring内含`import logging`字符串字面量；`_log`在module scope定义前被引用 | [DONE] |
| P1-35 | CLI | `bin/bos_cli/main.py:98` | `__version__`回退hardcoded为"11.0.0"——VERSION文件缺失时静默掩盖 | [DONE] |
| P1-36 | CLI | `bin/bos_cli/main.py:925` | `pm._session = None`直接修改私有属性；类型被忽略，类重构必坏 | [DONE] |
| P1-37 | CLI | `bin/bos_cli/daemon_cmd.py:617-647` | `_run_monitor_loop`仅写api_pid到PID文件；health/mcp PID在restart时丢失 | [DONE] |
| P1-38 | CLI | `bin/bos_guard.py:33-34` | `MAX_RESTART_COUNT = 5`不可配置；无法通过环境变量调整fork-bomb阈值 | [DONE] |

---

## P2 — 代码异味（计划修复）

| ID | 领域 | 文件 | 问题 | 状态 |
|----|------|------|------|--------|
| P2-01 | Bus | `event_bus.py:203-207` | `_distribute_loop`在锁外调用callback；并发subscribe()可导致漏调或重复 | [DONE] |
| P2-02 | Bus | `microkernel_bus_adapter.py:82-178` | 两个独立单例模式混用（_ZmkBusRef vs MicrokernelBusAdapter）；_wildcard_registered跨实例不一致 | [ACCEPTED] |
| P2-03 | Bus | `swarm.py:326-339` | 内部异常处理器仅捕获KeyError/AttributeError；StopIteration/RuntimeError杀死worker；无finally清理 | [DONE] |
| P2-04 | Bus | `p2p_discovery.py:213,258` | `_bootstrap_loop` executor在异常路径未关闭 | [DONE] |
| P2-05 | Bus | `base_membrane.py:223-326` | _SandboxManager/_AuditCacheManager类级可变全局；fork后子进程状态分歧 | [ACCEPTED] |
| P2-06 | Bus | `gateway_router.py:61-80` | Route.__post_init__通配符折叠语义错误；`/**/**`折叠为`/**`仅匹配一层；5+通配符ReDoS风险 | [DONE] |
| P2-07 | Execution | `auctioneer.py:68-76` | `_audit_log`切片赋值非原子（list引用TOCTOU） | [DONE] |
| P2-08 | Execution | `auctioneer.py:49-54` | 旧注释仍描述修复前无锁契约（代码已正确，注释过时） | [DONE] |
| P2-09 | Execution | `task_manager.py:204-215` | `commit_task_change` SELECT和UPDATE无行级锁；last-write-wins | [DONE] |
| P2-10 | Execution | `task_manager.py:253,272-301` | `_prune_context`无内部锁；依赖调用方事务上下文 | [DONE] |
| P2-11 | Execution | `eu_budget_checker.py:103,136-139,280-287` | `_history` dict+list并发读写无锁 | [DONE] |
| P2-12 | Memory | `holo_memory.py:29-37` | `_get_event_bus()` lazy init无锁；并发调用双重赋值_event_bus | [DONE] |
| P2-13 | Memory | `holo_memory.py:40-55` | `_publish_memory_forgotten`静默吞掉所有异常；D-Excretion账本可能静默分歧 | [ACCEPTED] |
| P2-14 | Memory | `federated_memory.py:231` | tombstone union注释有误导性；真正防止复活的是line 210的per-key tombstone | [DONE] |
| P2-15 | Memory | `federated_memory.py:517-525` | `_sync_history`追加聚合计数而非per-entry；冲突归因信息丢失 | [ACCEPTED] |
| P2-16 | Memory | `fact_graph.py:390-407` | `compute_freshness_score` TOCTOU——timestamp读取在require_ownership检查前 | [DONE] |
| P2-17 | Memory | `fact_graph.py:412-420` | `apply_freshness_decay`重试无backoff；持续失败会刷屏日志 | [DONE] |
| P2-18 | Immunity | `immunity_guard.py:302-305` | SystemError可被sqlite3.OperationalError处理器捕获（SystemError是OSError子类） | [DONE] |
| P2-19 | Immunity | `audit_client.py:128-134` | create_task异常被吞；调用方无法知道任务失败 | [ACCEPTED] |
| P2-20 | Immunity | `organ_quarantine.py:136-139,235,255` | metadata JSON序列化不一致；DB存string但dataclass类型为dict | [DONE] |
| P2-21 | Immunity | `permission_checker.py:81-95,109` | `_cache` dict读写无锁；并发save_policy导致RuntimeError | [DONE] |
| P2-22 | Immunity | `persistent_rate_limiter.py:341-344` | `__del__`关闭_memory_keeper不安全；与存活线程竞争 | [DONE] |
| P2-23 | Economy | `nectar_voucher.py:66` | `self._ledger`类型标注`EnergyLedger | None`但无锁保护 | [ACCEPTED] |
| P2-24 | Economy | `energy_ledger.py:148-156` | `:memory:` DB用`check_same_thread=False`+30s busy_timeout；依赖SQLite线程安全非应用锁 | [ACCEPTED] |
| P2-25 | Economy | `quality_judge.py:66-81` | `_get_guard()`无重验证路径；guard首次加载失败后永久降级 | [DONE] |
| P2-26 | Economy | `reputation_ledger.py:117` | `completed/attempted`模式脆弱；future caller若未初始化attempted=1会除零 | [ACCEPTED] |
| P2-27 | CLI | `bin/bos_cli/api_client.py:409` | `make_request`的`_payload = payload`仍是别名而非深拷贝；调用者dict仍可被修改 | [DONE] |
| P2-28 | CLI | `bin/bos_cli/daemon_cmd.py:312-351` | `subprocess.Popen`返回值未检查；health_proc/mcp_proc无等效FileNotFoundError guard | [ACCEPTED] |
| P2-29 | CLI | `bin/bos_cli/tui/app.py:195,185` | `asyncio.get_running_loop()`不必要；bos_call在async handler未await也未wrap——阻塞event loop | [ACCEPTED] |

---

## P3 — 次优/文档（接受或文档澄清）

| ID | 领域 | 文件 | 问题 | 状态 |
|----|------|------|------|--------|
| P3-01 | Bus | `microkernel_bus_adapter.py:65-77` | ImportError时_URI_TO_EVENTTYPE_CACHE清空后重建；静默性能降级至O(n) | [DONE] |
| P3-02 | Bus | `synapse_router.py:270,36-41` | `_validate_worker_capabilities`用字符串前向引用`"AgentCard"`；运行时类型未验证 | [ACCEPTED] |
| P3-03 | Execution | `swarm_lifecycle_manager.py:558-560` | 瘦代理模式——所有逻辑委托hatcher；无独立问题（设计如此） | [ACCEPTED] |
| P3-04 | Memory | `crystallization_gate.py:143-149` | CrystallizationCriteria默认值未在构造时强制；可创建反向阈值 | [ACCEPTED] |
| P3-05 | Memory | `role_runtime_state_sqlite.py:70` | 类级`_lock`跨所有SQLiteRoleStateStore实例共享；tenant隔离不保证 | [ACCEPTED] |
| P3-06 | Immunity | `immunity_guard.py:88,509,515` | WHITELIST模块级可变全局，读无同步（写有_AUDIT_HOOK_LOCK保护） | [ACCEPTED] |
| P3-07 | Immunity | `persistent_rate_limiter.py:112-117` | `_memory_keeper`创建无锁；与`__del__`的lock ordering问题 | [ACCEPTED] |
| P3-08 | Economy | `reward_engine.py:55-58` | `reputation_delta_*`是未解决占位符；两套独立reputation系统无协调 | [ACCEPTED] |
| P3-09 | Economy | `quality_judge.py:108` | `_FATAL_PATTERNS`删除后`"\n"`-only输出不再被明确标记 | [DONE] |
| P3-10 | CLI | `bin/bos_cli/status.py:620-654` | ASCII art用双MD5种子——相同--verbose运行每天不同；非确定性输出 | [DONE] |
| P3-11 | CLI | `bin/bos_cli/status.py:677-691` | TODO扫描每次`bos status`都读入所有.py文件文本；无缓存 | [ACCEPTED] |
| P3-12 | CLI | `bin/bos_cli/status.py:69,381` | `_API_PORT`在模块级和函数内重复定义 | [ACCEPTED] |
| P3-13 | CLI | `bin/ops/tune_market.py:19-35,68-70` | `calculate_gini`两个实现都存在；类方法委托后是死代码 | [DONE] |
| P3-14 | CLI | `bin/ops/tune_market.py:90-94` | 仅3个hardcoded探索点；iterations cap无自动网格扩展 | [ACCEPTED] |
| P3-15 | CLI | `bin/bos_cli/main.py:1755` | 全局`except Exception`默认隐藏traceback（需--verbose才显示完整） | [DONE] |

---

## 汇总

| 级别 | 总数 | 已修复 | 接受 | 待修复 |
|------|------|--------|--------|--------|
| P0 | 11 | 8 | 3 | 0 |
| P1 | 38 | 38 | 0 | 0 |
| P2 | 29 | 19 | 10 | 0 |
| P3 | 15 | 5 | 10 | 0 |
| **合计** | **93** | **70** | **23** | **0** |

---

## 修复优先级指引

**立即修复（P0）：**
1. `api_client.py:271` — SAFE_TOOLS无fallback硬崩溃
2. `bos_guard.py:109` — revive_daemon绕过fork-bomb守卫
3. `bos_guard.py:98` — import psutil在函数内
4. `clean_boot.py:117` — rmtree无try/except
5. `swarm.py:88` — daemon=True无优雅退出
6. `p2p_discovery.py:366` — socket FD泄漏
7. `base_membrane.py:51` — sys.modules monkey-patch
8. `nectar_engine.py:365` — EU/nectar不配对
9. `nectar_voucher.py:118` — deduct_eu在锁外
10. `energy_ledger.py:525` — adjust_worker_leverage无BEGIN IMMEDIATE
11. `reputation_ledger.py:305` — 硬编码"valid-sig"生产失效
