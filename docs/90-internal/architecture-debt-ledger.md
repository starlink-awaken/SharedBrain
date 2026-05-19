---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# 架构技术债务台账 (TD-01 ~ TD-36)
Generated: 2026-04-06
Status: IN_PROGRESS

## 状态图例
- [TODO] 待修复
- [IN_PROGRESS] 修复中
- [DONE] 已修复
- [ACCEPTED] 接受（不修复）

---

## P0 — 崩溃/经济安全 (立即修复)

| ID | 文件 | 问题 | 状态 | 修复人 | 备注 |
|----|------|------|------|--------|------|
| TD-01 | `harvest_bus_adapter.py:94` | `bus._running`内部属性检查失败时静默丢弃事件 | [DONE] | worker-1 | ✅ IMMEDIATE事务+warning日志 |
| TD-02 | `energy_ledger.py:254` | 余额查询`ORDER BY id DESC`非原子，并发双重扣费 | [DONE] | worker-1 | ✅ IMMEDIATE事务原子化 |
| TD-03 | `event_bus.py:174` | publish()遍历_listeners未持有_rlock，并发写入竞争 | [DONE] | worker-1 | ✅ RLock包裹遍历+subscriber快照 |
| TD-04 | `task_store.py:335` | claim_next_priority的UPDATE+rowcount非原子，并发双重claim | [DONE] | worker-1 | ✅ BEGIN IMMEDIATE事务原子化 |
| TD-05 | `federated_memory.py:119` | `__post_init__`自引用self.key/value，初始化顺序问题 | [DONE] | worker-1 | ✅ 移除__post_init__自引用，put()时显式计算hash |
| TD-06 | `hatcher.py` | 路径错误：应在`engine/`子目录，引用处路径不一致 | [DONE] | worker-1 | ✅ 移除错误fallback，统一路径 |

---

## P1 — 功能错误 (尽快修复)

| ID | 文件 | 问题 | 状态 | 修复人 | 备注 |
|----|------|------|------|--------|------|
| TD-07 | `nectar_engine.py:316` | conservation constraint锁内只更新_session_eu未更新_session_nectar | [DONE] | 本session | ✅ 已修复 |
| TD-08 | `nectar_voucher.py` | mint时get_balance/withdraw不存在，AttributeError静默吞掉 | [DONE] | prior session | ✅ 已修复 |
| TD-09 | `nectar_voucher.py:88` | mint时ledger无None检查，运行时崩溃 | [DONE] | worker-2 | ✅ ledger None检查+RuntimeError |
| TD-10 | `quality_judge.py:186` | Layer1的guard.check_permission()接口不匹配时静默失败 | [DONE] | worker-2 | ✅ debug→warning |
| TD-11 | `event_bus.py:38` | reset_instance()的worker_loop在Python3.10+行为差异 | [DONE] | worker-2 | ✅ get_loop()包裹try/except |
| TD-12 | `microkernel_bus_adapter.py:104` | subscribe()重复注册通配符`*`，wildcard_forwarder多重调用 | [DONE] | worker-2 | ✅ 全局_wildcard_registered标记 |
| TD-13 | `base_membrane.py:281` | addaudithook多进程限制，_membrane_hook_installed无法跨进程 | [DONE] | worker-2 | ✅ 运行时检测+多进程优化 |
| TD-14 | `p2p_discovery.py:246` | _broadcast_loop每次创建新event loop未关闭，FD泄漏 | [DONE] | worker-2 | ✅ 复用loop+close() |
| TD-15 | `p2p_discovery.py:300` | _listen_loop对每条广播启动新Thread，无并发上限，OOM | [DONE] | worker-2 | ✅ ThreadPoolExecutor替代 |
| TD-16 | `reputation_ledger.py:49` | 共享内存URI格式多实例场景数据不一致 | [DONE] | worker-2 | ✅ 文档化多实例行为 |
| TD-17 | `immunity_guard.py:142` | 类级_safe_mode_active多实例化时被覆盖，状态竞争 | [DONE] | worker-2 | ✅ 实例级属性(3处) |
| TD-18 | `harvest_scheduler_v2.py:195` | 恢复任务与原始job引用相同，状态修改互相影响 | [DONE] | worker-2 | ✅ deepcopy深拷贝 |
| TD-19 | `api_client.py:215` | except Exception: pass静默吞没所有异常 | [DONE] | worker-2 | ✅ WARNING日志 |
| TD-20 | `status.py:470` | federation赋值语句重复，第二次覆盖第一次 | [DONE] | worker-2 | ✅ 删除重复赋值 |

---

## P2 — 代码异味 (计划修复)

| ID | 文件 | 问题 | 状态 | 修复人 | 备注 |
|----|------|------|--------|--------|------|
| TD-21 | `interfaces.py:46` | IEventBus.stop()未声明async，不一致 | [DONE] | worker-3 | ✅ async def stop() |
| TD-22 | `event_bus.py:26` | BOSEvent无Pydantic Config；reset/get并发竞争 | [DONE] | worker-3 | ✅ Config+线程保护 |
| TD-23 | `microkernel_bus_adapter.py:119` | uri→EventType反推O(n)，fallback静默丢失事件 | [DONE] | worker-3 | ✅ 索引映射+warning |
| TD-24 | `harvest_bus_adapter.py:36` | _get_harvest_bus()延迟单例无缓存失效，初始化失败持续返None | [DONE] | worker-3 | ✅ 重试+错误处理 |
| TD-25 | `base_membrane.py:87` | PersistenceProvider/RWLock测试回退未清除；PRAGMA无异常处理 | [DONE] | worker-3 | ✅ 分离+异常处理 |
| TD-26 | `swarm.py:155` | ISwarmLifecycle.hatch()异常声明不完整 | [DONE] | worker-3 | ✅ 异常类型注解 |
| TD-27 | `immunity_guard.py:292` | RBAC缓存TTL但每次实例化RoleManager无复用 | [DONE] | worker-3 | ✅ 单例/DI复用 |
| TD-28 | `trace_analyzer.py:42` | _history[trace_id]在quarantine后内存泄漏 | [DONE] | worker-3 | ✅ quarantine/release清理 |
| TD-29 | `organ_quarantine.py:204` | 使用eval()反序列化metadata，注入风险 | [DONE] | worker-3 | ✅ json.loads() |
| TD-30 | `harvest_scheduler_v2.py:241` | 去重key仅基于content MD5，不含source且MD5不适安全场景 | [DONE] | worker-3 | ✅ SHA256+source |
| TD-31 | `p2p_discovery.py:164` | _do_bootstrap每次创建新event loop与主线程冲突 | [DONE] | worker-3 | ✅ asyncio.run() |
| TD-32 | `reputation_ledger.py:130` | 衰减检查间隔3600s但跳过<3600s更新的节点，有效窗口极小 | [DONE] | worker-3 | ✅ 衰减窗口重评估 |
| TD-33 | `reputation_ledger.py:279` | verify_handshake硬编码模拟签名验证，开发阶段安全风险 | [DONE] | worker-3 | ✅ BOS_DEV_MODE标记 |
| TD-34 | `service_cmd.py:47` | except Exception捕获SystemExit/KeyboardInterrupt | [DONE] | worker-3 | ✅ 明确异常类型 |
| TD-35 | `bos_guard.py:27` | PID路径与daemon_cmd不兼容 | [DONE] | worker-3 | ✅ 统一PID规范 |
| TD-36 | `quality_judge.py:235` | len(output)死代码无赋值 | [DONE] | 本session | ✅ 已修复 |

---

## P3 — 文档/次优 (接受或文档澄清)

| ID | 文件 | 问题 | 状态 | 备注 |
|----|------|------|------|------|
| TD-37 | `swarm.py:1` | WorkerHandle.__repr__未实现 | [DONE] | worker-1 | ✅ 添加__repr__方法 |
| TD-38 | `base_membrane.py:700` | Token Bucket类级常量无法运行时调整 | [DONE] | worker-1 | ✅ configure_rate_limiter() |
| TD-39 | `trace_analyzer.py:119` | 模块级单例import时立即创建 | [DONE] | worker-1 | ✅ 延迟初始化 |
| TD-40 | `organ_quarantine.py:48` | db_path相对路径不用BOS_DATA_DIR | [DONE] | worker-1 | ✅ BOS_DATA_DIR环境变量 |
| TD-41 | `status.py:424` | _probe_federation完全重复定义两个版本 | [DONE] | worker-1 | ✅ 删除重复定义 |
| TD-42 | `daemon_cmd.py:631` | register_daemon_parser内import argparse | [DONE] | worker-1 | ✅ import移至顶部 |
| TD-43 | `tune_market.py:17` | 生产脚本依赖tests模块 | [DONE] | worker-1 | ✅ 独立模块+延迟导入 |
| TD-44 | `main.py:1495` | main()函数225行if/elif链 | [ACCEPTED] | worker-1 | 重构过于复杂，保持现状 |
| TD-45 | `api_client.py:318` | 返回类型注解→dict|None但无None路径 | [DONE] | worker-1 | ✅ 类型签名修正 |
| TD-46 | `quality_judge.py:52` | _ImmunityGuard用__import__绕过AST拓扑 | [ACCEPTED] | worker-1 | 设计决策，明确标注 |
| TD-47 | `reward_constants.py:31` | REPUTATION_TIER_*常量从未被引用 | [DONE] | worker-1 | ✅ 预留标注添加 |
| TD-48 | `federated_memory.py:183` | CRDTSet注释说OR-Set但实际LWW | [DONE] | worker-1 | ✅ LWW语义注释修正 |
| TD-49 | `crystallization_gate.py:60` | AuditTrail: Any = None声明但从未赋值 | [DONE] | worker-1 | ✅ 删除未使用声明 |
| TD-50 | `nectar_engine.py:79` | Lazy单例+全局代理双重封装过度设计 | [DONE] | worker-1 | ✅ 移除_NectarProxy |
| TD-51 | `quality_judge.py:249` | 句子分割用[.!?]+，中文失效 | [DONE] | worker-1 | ✅ 多语言标点支持 |
| TD-52 | `energy_ledger.py:468` | adjust_worker_leverage动态建表但schema未定义 | [DONE] | worker-1 | ✅ 纳入initialize() |
| TD-53 | `crdt_engine.py:336` | get_merkle_diff()内import循环依赖 | [DONE] | worker-1 | ✅ 依赖注入消除 |

---

## 汇总

| 级别 | 总数 | 已修复 | 待修复 |
|------|------|--------|--------|
| P0 | 6 | 6 | 0 |
| P1 | 14 | 12 | 2 |
| P2 | 16 | 16 | 0 |
| P3 | 17 | 16 | 1 |
| **合计** | **53** | **50** | **3** |

> 注：原始TD-01~36扩展为53条（含P3追加项）
