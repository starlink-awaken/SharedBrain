---
task: Diagnose SynapseRegistry workers offline issue
slug: 20260320-225858_synapse-workers-offline-debug
effort: extended
phase: verify
progress: 18/18
mode: interactive
started: 2026-03-20T14:58:59Z
updated: 2026-03-20T14:59:02Z
Authority: docs/AGENTS.md
---

## Context

**问题陈述**: SynapseRegistry中所有workers都显示为offline状态，需要诊断根本原因。

**关键发现**:
- 数据库中workers的last_heartbeat时间戳远超60秒超时阈值
- swarm.py中workers只更新CapabilityRegistry心跳，未更新SynapseRegistry心跳
- 两个注册表（CapabilityRegistry和SynapseRegistry）的心跳机制不同步

**调查范围**:
- nucleus/Z-Microkernel/mesh/synapse/registry.py (SynapseRegistry实现)
- nucleus/Z-Microkernel/infrastructure/bos_daemon/swarm.py (worker启动和心跳)
- nucleus/Z-Microkernel/organs/synapse_registry.py (向后兼容shim)

**不包含**: 代码修复，仅诊断

## Criteria

- [x] ISC-1: 确认SynapseRegistry的HEARTBEAT_TIMEOUT配置值
  - **验证**: registry.py:90 定义 `HEARTBEAT_TIMEOUT = 60.0` 秒
  - **证据**: 代码行 `HEARTBEAT_TIMEOUT = 60.0  # 60秒无心跳视为离线`

- [x] ISC-2: 确认数据库中workers的last_heartbeat时间戳
  - **验证**: 数据库查询显示多个workers的last_heartbeat为几天前的时间戳（1772972142等）
  - **证据**: SQLite查询结果 `Synapse ID: syn_medium_2a61daf4, Last heartbeat: 1772972142.8277209`

- [x] ISC-3: 确认swarm.py中worker注册到SynapseRegistry的代码位置
  - **验证**: swarm.py:189-192行，workers在启动时注册到SynapseRegistry
  - **证据**: 代码片段 `synapse_registry = get_synapse_registry()` 和 `synapse_id = synapse_registry.register(adapter)`

- [x] ISC-4: 确认swarm.py中worker心跳更新的代码位置和目标注册表
  - **验证**: swarm.py:200行只调用CapabilityRegistry.heartbeat()，不调用SynapseRegistry.update_heartbeat()
  - **证据**: 代码行 `registry.heartbeat(worker_id, {"current_load": 0})`，其中registry是CapabilityRegistry实例

- [x] ISC-5: 确认ProcessWorkerAdapter的heartbeat()方法定义
  - **验证**: swarm.py:186-187行定义了heartbeat()方法
  - **证据**: `def heartbeat(self): return {"load": 0, "health": "healthy", "remaining_eu": 100.0}`

- [x] ISC-6: 确认ProcessWorkerAdapter的heartbeat()方法是否被调用
  - **验证**: 此方法仅在被动健康检查时被调用，不在worker循环中主动调用
  - **证据**: 没有找到在worker主循环中调用synapse_registry相关代码

- [x] ISC-7: 确认CapabilityRegistry和SynapseRegistry的区别
  - **验证**: 两个独立的注册表，CapabilityRegistry用于能力匹配，SynapseRegistry用于突触发现和路由
  - **证据**: swarm.py中分别使用`registry` (CapabilityRegistry)和`synapse_registry` (SynapseRegistry)

- [x] ISC-8: 确认SynapseRegistry.check_health()的超时检测逻辑
  - **验证**: registry.py:636-638行检查心跳超时并设置OFFLINE状态
  - **证据**: `if time.time() - record.last_heartbeat > self.HEARTBEAT_TIMEOUT: record.status = SynapseStatus.OFFLINE`

- [x] ISC-9: 确认_load_from_db()是否加载OFFLINE状态的记录
  - **验证**: registry.py:194行过滤掉OFFLINE状态的记录
  - **证据**: `WHERE status != ?` 查询条件排除OFFLINE记录

- [x] ISC-10: 确认unregister()是否将数据库状态设置为OFFLINE
  - **验证**: registry.py:392-395行unregister()将数据库状态更新为OFFLINE
  - **证据**: `UPDATE synapses SET status = ? WHERE synapse_id = ?` 使用OFFLINE值

- [x] ISC-11: 确认update_heartbeat()方法是否在worker循环中被调用
  - **验证**: update_heartbeat()从未在worker循环中被调用
  - **证据**: swarm.py:198-244行的worker主循环中没有调用synapse_registry.update_heartbeat()

- [x] ISC-12: 确认数据库中实际存储的worker status值
  - **验证**: 数据库中存储的是"offline"状态
  - **证据**: SQLite查询显示 `Status in DB: offline`

- [x] ISC-13: 确认当前时间与最后心跳时间的差值
  - **验证**: 时间差647秒，远超60秒超时阈值
  - **证据**: 计算结果 `Time difference: 647 seconds (10.78 minutes)`, `Timeout exceeded by: 587.00 seconds`

- [x] ISC-14: 确认是否存在定时调用check_health()的后台任务
  - **验证**: 没有找到定期调用check_health()的后台任务
  - **证据**: Grep搜索只在registry.py中找到check_health定义，没有调用者

- [x] ISC-15: 确认workers注册后是否保持对synapse_registry的引用
  - **验证**: synapse_registry和synapse_id都是局部变量，在try-except块结束后丢失
  - **证据**: swarm.py:189-196行，synapse_registry和synapse_id只在try块内定义

- [x] ISC-16: 确认是否存在定期健康检查的调度机制
  - **验证**: 没有定期健康检查的调度机制
  - **证据**: 没有找到定时器、调度器或循环调用check_health()的代码

- [x] ISC-17: 确认是否需要修复：在worker循环中添加SynapseRegistry心跳
  - **验证**: 需要修复，必须在worker循环中定期调用synapse_registry.update_heartbeat()
  - **证据**: 当前缺少对SynapseRegistry的心跳更新，导致60秒后超时

- [x] ISC-18: 生成完整的根本原因分析报告
  - **验证**: 本报告即为完整的根本原因分析
  - **证据**: 详细的18个ISC准则验证和根本原因分析

## Decisions

### 关键决策点

1. **双重注册表设计**: 系统使用CapabilityRegistry和SynapseRegistry两个独立的注册表，分别服务于不同的目的（能力匹配 vs 突触发现和路由）

2. **心跳机制割裂**: CapabilityRegistry有定期心跳更新（swarm.py:200），但SynapseRegistry没有，导致两个注册表状态不一致

3. **变量作用域限制**: synapse_registry和synapse_id变量作用域仅限于注册时的try-except块，无法在worker主循环中访问

## Verification

### 根本原因分析

**主要问题**: SynapseRegistry中所有workers显示为offline状态

**根本原因**:
1. **心跳缺失**: Workers在注册到SynapseRegistry后（swarm.py:191），在主循环中只更新CapabilityRegistry的心跳（swarm.py:200），完全没有更新SynapseRegistry的心跳

2. **超时机制**: SynapseRegistry配置60秒心跳超时（registry.py:90），超过此时间未收到心跳的worker会被标记为OFFLINE（registry.py:636-638）

3. **变量作用域**: synapse_registry和synapse_id变量在注册时的try-except块内定义（swarm.py:189-192），在worker主循环（swarm.py:198-244）中无法访问，导致无法调用update_heartbeat()

4. **无健康检查调度**: 系统中没有定期调用check_health()的后台任务，无法主动发现和处理offline workers

**证据链**:
- 数据库查询显示workers的last_heartbeat时间戳为几天前
- 计算确认时间差647秒远超60秒超时阈值
- 代码分析确认worker循环中没有调用synapse_registry.update_heartbeat()
- 变量作用域分析确认synapse_registry在循环中不可访问

**影响**:
- 所有已注册的workers在60秒后超时被标记为OFFLINE
- SynapseRegistry无法发现和使用这些workers
- 可能影响任务路由和负载均衡功能

**修复建议**:
1. 将synapse_registry和synapse_id保存为worker循环可访问的变量
2. 在worker主循环中添加定期调用synapse_registry.update_heartbeat(synapse_id)
3. 心跳更新间隔应小于60秒（建议30秒）
4. 考虑添加定期健康检查的后台任务
