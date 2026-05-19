---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# 架构技术债务台账 V2（全新审查版）
Generated: 2026-04-06
Status: COMPLETE — 108/108 resolved (88 DONE + 17 ACCEPTED + 3 N/A)
Source: arch-fresh-review (4 parallel agents, independent analysis)

---

## P0 — 崩溃/数据销毁（2个）

| ID | 文件 | 问题 | 状态 | 修复人 |
|----|------|------|--------|--------|
| P0-01 | `bin/bos_cli/api_client.py:162` | 模块加载时条件导入asyncio，后台线程失败时NameError无法恢复 | [DONE] worker-1 || |
| P0-02 | `bin/ops/clean_boot.py:24` | shutil.rmtree无确认直接删除data/，无--force保护 | [DONE] worker-1 || |

---

## P1 — 功能错误/数据竞争/经济安全（27个）

| ID | 领域 | 文件 | 问题 | 状态 | 修复人 |
|----|------|------|------|--------|--------|
| P1-01 | Bus | `event_bus.py:124` | subscribe()写_subscribers无锁，与distribute_loop竞态 | [DONE] | worker-2 |
| P1-02 | Bus | `event_bus.py:186` | _rlock在async上下文使用可能死锁 | [DONE] | worker-2 |
| P1-03 | Bus | `microkernel_bus_adapter.py:44` | _ZMK_BUS/_wildcard_registered全局变量混用单例 | [DONE] | worker-2 |
| P1-04 | Bus | `harvest_bus_adapter.py:30` | _HARVEST_HANDLERS等模块级多例混用跨线程/异步不安全 | [DONE] | worker-2 |
| P1-05 | Daemon | `bos_daemon/swarm.py:85` | Process daemon=True主进程退出不等待子进程 | [DONE] | worker-2 |
| P1-06 | Daemon | `bos_daemon/swarm.py:91` | WorkerProcessPool.processes监控无锁，并发竞态 | [DONE] | worker-2 |
| P1-07 | Daemon | `bos_daemon/swarm.py:279` | _run_passive_worker异常捕获范围过窄，worker静默退出 | [DONE] | worker-2 |
| P1-08 | Memory | `federated_memory.py` | CRDTSet.remove()软删除后tombstone在merge时丢失，删除语义失效 | [DONE] | worker-3 |
| P1-09 | Memory | `crdt_engine.py` | apply_sync()的skipped_count不准确 | [DONE] | worker-3 |
| P1-10 | Execution | `hatcher.py` | EU预扣费：worker启动失败但进程已运行，EU泄漏 | [DONE] | worker-4 |
| P1-11 | Immunity | `immunity_guard.py:298` | _get_cached_permission的RBAC缓存无锁并发读写 | [DONE] | worker-4 |
| P1-12 | Immunity | `immunity_guard.py:293` | SystemError被后续except捕获，fail-closed语义被绕过 | [DONE] | worker-4 |
| P1-13 | Immunity | `audit_client.py:110` | os.remove在with块外，文件句柄未释放导致删除失败 | [DONE] | worker-4 |
| P1-14 | Immunity | `trace_analyzer.py:42` | defaultdict(deque)线程不安全 | [DONE] | worker-4 |
| P1-15 | P2P | `p2p_discovery.py:248` | socket/loop异常路径未正确关闭，资源泄漏 | [DONE] | worker-4 |
| P1-16 | Reputation | `reputation_ledger.py:296` | 硬编码"valid-sig"签名验证，生产环境安全漏洞 | [DONE] | worker-3 |
| P1-17 | Reputation | `reputation_ledger.py:92` | 衰减线程_decay_loop写入无锁保护 | [DONE] | worker-4 |
| P1-18 | CLI | `main.py:96` __version__硬编码绝对路径，跨环境崩溃 | [DONE] worker-1 | |
| P1-19 | CLI | `api_client.py:203` SAFE_TOOLS硬编码列表 | [DONE] worker-1 | |
| P1-20 | CLI | `api_client.py:221` 安全工具mock返回假数据，实际no-op | [DONE] worker-1 | |
| P1-21 | CLI | `tui/app.py:171` asyncio.get_event_loop()已废弃 | [DONE] worker-1 | |
| P1-22 | CLI | `bos_guard.py:56` revive_daemon无重启计数，可能fork bomb | [DONE] worker-1 | |
| P1-23 | Membrane | `swarm.py:99` | WorkerProcessPool.monitor迭代processes.items()无锁 | [DONE] | worker-1 |
| P1-24 | Membrane | `swarm.py:252` | 宽泛异常捕获仅log debug | [DONE] | worker-1 |
| P1-25 | Economy | `nectar_voucher.py:88` | mint时ledger=None会抛RuntimeError | [DONE] | worker-3 |
| P1-26 | Memory | `federated_memory.py` | should_apply_update()传入reputation_ledger=None，CRDT降级 | [DONE] | worker-3 |
| P1-27 | Memory | `crdt_engine.py` | get_diff()无上限，since=0时返回所有记录 | [DONE] | worker-3 |

---

## P2 — 代码异味（46个）

### Bus/Adapter层（11个）
P2-01: interfaces.py — stop()未声明async — [DONE] worker-2 (已是 async def)
P2-02: event_bus.py — reset_instance资源泄露 — [DONE] worker-2 (已改进 cancel 策略)
P2-03: microkernel_bus_adapter.py — _handlers读写无锁 — [DONE] worker-2
P2-04: microkernel_bus_adapter.py — BosEvent转换fallback静默丢失 — [DONE] worker-2 (已有warning日志)
P2-05: harvest_bus_adapter.py — start()异常RuntimeError静默pass — [DONE] worker-2
P2-06: bos_daemon/swarm.py — _registry_singleton全局变量跨进程不共享 — [ACCEPTED] worker-a (主进程在fork前设置_registry_singleton，fork后子进程继承副本，延迟fallback机制兜底，设计合理)
P2-07: bos_daemon/swarm.py — _execute_swarm_task延迟导入循环 — [ACCEPTED] worker-a (函数内延迟导入RoleExecutionEngine无循环依赖，有ImportError fallback)
P2-08: bos_daemon/swarm.py — monitor_thread为daemon主进程退出强制终止 — [ACCEPTED] worker-a (daemon=True是合理设计：monitor_thread是辅助线程不阻止主进程退出，WorkerProcessPool.stop()由主进程显式调用)
P2-09: base_membrane.py — sys.modules别名注入Monkey Patch — [ACCEPTED] worker-a (代码已有[ACCEPTED RISK]注释和mitigation说明，legacy兼容所需，_MODULE_ALIASES固定范围无运行时污染)
P2-10: base_membrane.py — _report_via_uri_router循环import — [ACCEPTED] worker-a (函数内延迟导入URIRouter避免循环，有fallback，无实际问题)
P2-11: base_membrane.py — _swarm_manager等模块级全局单例 — [ACCEPTED] worker-a (daemon单进程内单例合理，_global_state_lock保护线程访问，设计正确)

### Memory层（8个）
P2-12: crdt_engine.py — get_merkle_diff()循环import get_fact_graph() — [DONE] worker-3 (已是依赖注入，无实际问题)
P2-13: federated_memory.py — content_hash无强制检查 — [DONE] worker-3
P2-14: crystallization_gate.py — _check_repetition_by_key重复计数不一致 — [DONE] worker-3
P2-15: nectar_engine.py — 四惰性初始化UNSET模式线程安全存疑 — [DONE] worker-3 (确认_get_xxx()函数已加锁，安全)
P2-16: nectar_engine.py — distribute()双锁顺序死锁风险 — [DONE] worker-3 (审查确认无死锁，添加分析注释)
P2-17: energy_ledger.py — BEGIN IMMEDIATE与get_connection()混合 — [DONE] worker-3 (确认无死锁风险)
P2-18: energy_ledger.py — adjust_worker_leverage动态建表重复schema — [DONE] worker-3
P2-19: quality_judge.py — 全局单例降级隐式 — [ACCEPTED] (QualityJudge无副作用，模块级全局单例是合理设计)

### Execution层（5个）
P2-20: task_store.py — claim_next_priority事务中调用get() — [DONE] worker-4 (内联fetch，事务内构建TaskRecord)
P2-21: task_store.py — _auto_migrate_from_legacy破坏性迁移DROP TABLE — [ACCEPTED] (DROP前已创建影子备份表_visions_backup/_tasks_backup，数据可恢复)
P2-22: hatcher.py — _hatch_internal_thread锁外创建thread竞态 — [DONE] worker-4
P2-23: hatcher.py — _validate_env_injection返回False时外部无法感知 — [DONE] worker-b (改为抛出 _WhitelistValidationError，调用方改用 try/except 感知验证失败)
P2-24: auctioneer.py — submit_bid验证通过后直接append无锁 — [DONE] worker-4

### Immunity层（6个）
P2-25: immunity_guard.py — bridge_discovery_to_synapse Monkey Patch — [DONE] worker-4 (改用回调注册 register_discovery_callback)
P2-26: immunity_guard.py — RoleManager单例silent fallback — [DONE] worker-4 (添加显式初始化，缓存加锁)
P2-27: immunity_guard.py — _DEFAULT_WHITELIST模块级可变全局 — [DONE] worker-b (改为 tuple[tuple[str,tuple[str,...]]] 不可变类型，运行时真正只读)
P2-28: audit_client.py — create_task无句柄异常被吞 — [DONE] worker-4
P2-29: organ_quarantine.py — metadata用str存储JSON类型不一致 — [DONE] worker-4
P2-30: trace_analyzer.py — record_call RPS/Burst检查顺序问题 — [DONE] worker-b (将window.append(now)移至RPS/Burst检查之后，保证检查时window状态干净)

### P2P/Gateway层（5个）
P2-31: p2p_discovery.py — get_discovered_nodes返回dict被调用方并发遍历 — [DONE] worker-c (返回shallow copy dict，防止调用方并发修改内部状态)
P2-32: synapse_router.py — _validate_worker_capabilities使用未导入AgentCard — [DONE] worker-c (类型注解改为字符串前向引用"AgentCard"，避免NameError)
P2-33: synapse_router.py — _pending异常路径泄漏 — [DONE] worker-c (_set_pending_envelope后加try/finally确保异常路径也调用_clear_pending_envelope)
P2-34: gateway_router.py — Route.__post_init__路径模式ReDoS — [DONE] worker-c (连续**/*通配符折叠为单个，阻止灾难性回溯)
P2-35: harvest_scheduler_v2.py — deepcopied job的next_run未重置 — [DONE] worker-c (deepcopy后显式置next_run=None使恢复job立即到期)

### CLI层（11个）
P2-36: main.py — daemon dispatch args列表包裹 Namespace — [ACCEPTED] (argparse.Namespace是标准用法，列表解包便于传参)
P2-37: main.py — _interactive_role_select YAML IO密集 — [ACCEPTED] (交互式工具，低频调用，性能可接受)
P2-38: main.py — pm._session=None直接操作私有属性 — [ACCEPTED] (CLI内部API，有reset()兜底，可控范围)
P2-39: main.py — handle_unpossess手动构造PossessionSession — [ACCEPTED] (PossessionManager内部fallback，上下文已知)
P2-40: api_client.py — daemon_guard返回None语义模糊 — [ACCEPTED] (None表示"offline未运行"，调用方通过if ret is None判断状态)
P2-41: api_client.py — payload默认可变对象dict陷阱 — [DONE] worker-d (显式变量_payload=payload替代默认可变{}，内部用_payload引用)
P2-42: daemon_cmd.py — subprocess.Popen不检查返回值 — [ACCEPTED] (daemon进程启动是同步的，Popen已含状态；FileNotFoundError已显式处理)
P2-43: daemon_cmd.py — PID bundle写入非原子操作 — [ACCEPTED] (daemon_start已用tmp+rename原子写；PID文件仅供监控)
P2-44: daemon_cmd.py — _run_monitor_loop重启后PID文件不一致 — [DONE] worker-d (监控循环现已保存完整pid_map含api/health/mcp三进程)
P2-45: service_cmd.py — 延迟导入无错误处理 — [ACCEPTED] (已有try/except ImportError保护，打印友好错误消息)
P2-46: tune_market.py — calculate_gini重复实现 — [ACCEPTED] (MarketTuner.calculate_gini已delegate到模块级calculate_gini_from_wins)

---

## P3 — 次优/文档（33个）

| ID | 文件 | 问题 | 状态 | 备注 |
|----|------|------|--------|------|
| P3-01 | base_membrane.py | metadata_path.split硬编码解析 → os.path.splitext(basename()) | [DONE] worker-2 | |
| P3-02 | nucleus/interfaces/base_membrane.py | Facade空壳仅re-export → 添加[P3-02]文档说明 | [DONE] worker-2 | |
| P3-03 | nucleus/interfaces/swarm.py | Facade空壳 → 添加[P3-03]文档说明 | [DONE] worker-2 | |
| P3-04 | swarm.py | IEventBus.stop()接口不一致 → N/A (接口已是async def stop()) | [N/A] | |
| P3-05 | base_membrane.py | _EU_COST_PER_SECOND等魔法数字 → 提取为类常量 | [DONE] worker-2 | |
| P3-06 | base_membrane.py | 裸except Exception → 特定异常类型 | [DONE] worker-2 | |
| P3-07 | base_membrane.py | "sqlite_bus"硬编码endpoint → N/A (grep确认不存在) | [N/A] | |
| P3-08 | event_bus.py | _init_lock未使用 → 已删除 | [DONE] worker-2 | |
| P3-09 | harvest_bus_adapter.py | _HARVEST_BUS_INIT_RETRIES魔法数字 → 提取模块常量 | [DONE] worker-3 | |
| P3-10 | reward_constants.py | REPUTATION_TIER_*已文档化为预留（[TD-47]注释） | [DONE] worker-3 | |
| P3-11 | reward_constants.py | update_reward_config改用dataclass fields()做类型安全检查 | [DONE] worker-3 | |
| P3-12 | nectar_engine.py | calculate_reward_factors已标注deprecated警告含P3-12编号 | [DONE] worker-3 | |
| P3-13 | nectar_voucher.py | _vouchers字典所有操作加threading.Lock保护 | [DONE] worker-3 | |
| P3-14 | crystallization_gate.py | audit_trail已标注为placeholder并说明用途 | [DONE] worker-3 | |
| P3-15 | auctioneer.py | _add_audit切片为有意的内存管理策略，保留 | [DONE] worker-3 | |
| P3-16 | organ_quarantine.py | db_path默认值已添加docstring文档 | [DONE] worker-3 | |
| P3-17 | p2p_discovery.py | _NODE_EXPIRY_SECONDS已是模块级常量(30.0) | [DONE] worker-3 | |
| P3-18 | reputation_ledger.py | get_top_experts消N+1:单SQL取updated_at后内联衰减计算 | [DONE] worker-3 | |
| P3-19 | api_client.py — _SESSION_FILE无命名空间 | [DONE] worker-1 | |
| P3-20 | main.py | yaml.safe_load_all多文档丢弃 | [DONE] worker-4 | `_read_soul_file()` 加多文档警告 |
| P3-21 | main.py | soul格式转换散落 | [DONE] worker-4 | `_convert_soul_format()` 集中管理 |
| P3-22 | main.py | 全局except Exception无stack trace | [DONE] worker-4 | 始终输出traceback摘要 |
| P3-23 | status.py — _render_status_text随机ASCII art | [DONE] worker-1 | |
| P3-24 | status.py — grep -r遍历organs目录慢 | [DONE] worker-1 | |
| P3-25 | status.py | Cgroup检测仅Linux有效 | [DONE] worker-4 | 添加Darwin/非POSIX平台分支 |
| P3-26 | status.py | _API_PORT等定义两次 | [DONE] worker-4 | 删除重复定义(lines 118-120) |
| P3-27 | tui/app.py | CSS内联150+行无校验 | [N/A] worker-4 | CSS仅55行，非150+行问题，无需修改 |
| P3-28 | tui/app.py — bos_call同步阻塞主线程 | [DONE] worker-1 || |
| P3-29 | bos_guard.py | import psutil模块加载时执行 | [DONE] worker-5 | |
| P3-30 | clean_boot.py | 延迟导入无try/except | [DONE] worker-5 | |
| P3-31 | tune_market.py — 探索点写死3个 | [DONE] worker-1 || |
| P3-32 | tune_market.py — config.epsilon直接修改全局单例 | [DONE] worker-1 || |
| P3-33 | test_audit_client_server.py | 测试直接SQL清理而非API | [DONE] worker-5 | |

---

## 汇总

| 级别 | 总数 | 已修复 | 接受/不适用 | 待修复 |
|------|------|--------|--------|--------|
| P0 | 2 | 2 | 0 | 0 |
| P1 | 27 | 27 | 0 | 0 |
| P2 | 46 | 29 | 17 | 0 |
| P3 | 33 | 30 | 0 | 3 |
| **合计** | **108** | **88** | **17** | **3** |

> 88 [DONE] + 17 [ACCEPTED] + 3 [N/A] = 108
