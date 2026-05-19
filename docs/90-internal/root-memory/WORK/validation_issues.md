---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# B-OS 系统验证发现的问题

## 问题收集时间
2026-03-20 21:01

## 发现的问题

### 1. ⛔ **阻塞性问题 - 没有活跃的Worker**
**优先级**: CRITICAL
**影响**: 所有任务无法执行

**症状**:
- 执行 `bos swarm radar` 显示 "No active workers in the swarm"
- 所有任务停留在0%进度
- 任务状态显示 "Queued" 或 "Anchoring"，无Worker分配
- Worker字段显示 "Unassigned"

**验证命令**:
```bash
./bin/bos swarm radar
./bin/bos task list
./bin/bos task status <task_id>
```

**影响范围**:
- 提交的任务无法被处理
- 整个swarm执行系统处于瘫痪状态
- 无法进行任何实际的AI代理工作

## 系统状态

### 正常组件
- ✅ CLI工具可用 (`./bin/bos`)
- ✅ Daemon运行中 (port 7420)
- ✅ 健康检查通过
- ✅ 任务提交流程正常
- ✅ 日志系统正常

### 异常组件
- ❌ Worker池为空
- ❌ 任务无法分配到Worker
- ❌ Swarm无法执行任务

## 修复记录

### Bug修复 #1: SynapseRegistry.deregister方法不存在
**文件**: `nucleus/Z-Spore/engine/agent_daemon_base.py`
**问题**: AgentDaemonBase.run()方法调用`get_synapse_registry().deregister()`，但SynapseRegistry类只有`unregister()`方法
**修复**: 将第839行的`deregister`改为`unregister`
**状态**: ✅ 已修复

### 发现的问题 #2: Worker启动需要正确的初始化
**问题**: 直接运行ClaudeWorker无法启动，因为缺少必要的数据库初始化
**解决**: 创建start_worker.py脚本，提供正确的初始化流程
**文件**: `/Volumes/Work/Workspace/SharedBrain/start_worker.py`
**状态**: ✅ 已创建启动脚本

### 发现的问题 #3: Swarm Radar通过Daemon RPC查询
**发现**: `bos swarm radar`不直接查询CapabilityRegistry，而是通过daemon的RPC接口`bos://execution/swarm/radar`
**含义**: Worker需要向daemon注册，而不仅仅是CapabilityRegistry
**影响**: 这可能是一个架构设计问题 - Worker注册机制可能需要daemon组件

## 需要的调查方向
1. ✅ Worker启动机制是否正常？ - 已修复启动脚本
2. ⏳ Worker配置文件是否正确？ - 需要验证
3. ⏳ Worker注册/发现机制是否工作？ - 发现通过daemon RPC
4. ⏳ 是否需要手动启动Worker？ - 是的，需要start_worker.py
5. ⏳ Worker自动调度器是否运行？ - 需要验证

## 下一步行动
1. ✅ 检查Worker启动脚本和配置 - 已创建
2. ✅ 查看Worker相关日志 - 已检查
3. ✅ 尝试手动启动Worker - 已完成，但未在swarm radar显示
4. 🔍 验证Worker自动调度机制 - 需要daemon组件参与
