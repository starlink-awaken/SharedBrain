---
Type: Rule
Status: ACTIVE
Version: 1.0.0
Owner: '@Kiro'
Authority: Z-Spore/dna/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
Domain: D-Execution
Constraint: '[!!] AGENT_LIFECYCLE_ENFORCEMENT'
Summary: '智能体生命周期协议 - 定义智能体的创建、执行、暂停和终止流程'
---

# 🔄 Agent 生命周期管理规范
## 0. 形式化摘要 ≝

```logic
Execution ≡ Task_Orchestration + Agent_Lifecycle + Tool_Invocation
Symphony ≡ Anchoring + Scaffolding + Implementation + Polishing
Safety ≡ Membrane + Audit + Rollback
Authority ≡ nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
```



## 概述

本文档定义 D-Execution 域中 Agent 的完整生命周期管理规范，包括启动、运行、监控、故障恢复和停止的标准流程。

---

## 🎯 生命周期阶段

### 1. 初始化 (Initialization)

**触发条件**:
- 系统启动时自动加载
- 手动启动特定 Agent
- 动态扩容需求

**执行步骤**:
```python
# 1. 加载原型配置
archetype = load_archetype(agent_id)

# 2. 验证配置完整性
validate_archetype(archetype)

# 3. 创建 Agent 实例
agent = UniversalWorker(archetype)

# 4. 注册到 AgentOrchestrator
orchestrator.register(agent)

# 5. 初始化能力注册
capability_registry.register(agent.capabilities)
```

**状态转换**: `NULL` → `INITIALIZED`

**验证标准**:
- [ ] 原型配置加载成功
- [ ] 所有必需字段存在
- [ ] 能力注册完成
- [ ] Agent 实例创建成功

---

### 2. 启动 (Starting)

**触发条件**:
- 初始化完成后自动启动
- 从停止状态恢复

**执行步骤**:
```python
# 1. 启动心跳线程
agent.start_heartbeat()

# 2. 启动任务轮询线程
agent.start_polling()

# 3. 连接 MCP Bridge
agent.connect_mcp()

# 4. 发送上线通知
agent.send_online_notification()
```

**状态转换**: `INITIALIZED` → `STARTING` → `RUNNING`

**验证标准**:
- [ ] 心跳线程运行正常
- [ ] 轮询线程运行正常
- [ ] MCP 连接建立成功
- [ ] 上线通知发送成功

---

### 3. 运行 (Running)

**正常运行状态**:
- 定期发送心跳 (heartbeat_interval)
- 定期轮询任务 (poll_interval)
- 接收并执行任务
- 报告任务状态

**监控指标**:
```python
{
    "agent_id": "kiro-cli",
    "status": "RUNNING",
    "uptime": 3600,  # 秒
    "tasks_completed": 42,
    "tasks_failed": 2,
    "current_load": 0.6,  # 0.0-1.0
    "last_heartbeat": "2026-03-01T23:45:00Z",
    "health": "HEALTHY"
}
```

**健康检查**:
- 心跳超时检测 (heartbeat_interval * 3)
- 任务执行超时检测
- 资源使用监控 (CPU, Memory)
- 错误率监控

**状态转换**: `RUNNING` → `IDLE` / `BUSY` / `DEGRADED`

---

### 4. 任务执行 (Task Execution)

**任务接收**:
```python
# 1. 从 MCP Inbox 轮询任务
task = mcp_bridge.receive(agent_id)

# 2. 验证任务格式
validate_task(task)

# 3. 检查能力匹配
if not agent.can_handle(task):
    return reject_task(task, reason="capability_mismatch")

# 4. 检查并发限制
if agent.current_tasks >= agent.max_concurrency:
    return defer_task(task)
```

**任务执行**:
```python
# 1. 更新状态
agent.status = "BUSY"
agent.current_tasks += 1

# 2. 执行任务
try:
    result = agent.execute(task)
    send_result(result)
except Exception as e:
    send_error(task, e)
finally:
    agent.current_tasks -= 1
    agent.status = "IDLE" if agent.current_tasks == 0 else "BUSY"
```

**状态转换**: `IDLE` → `BUSY` → `IDLE`

---

### 5. 故障处理 (Fault Handling)

**故障类型**:

| 故障类型 | 检测方式 | 恢复策略 |
|---------|---------|---------|
| **心跳超时** | heartbeat_interval * 3 | 自动重启 |
| **任务超时** | task_timeout | 终止任务，标记失败 |
| **连接断开** | MCP 连接状态 | 自动重连 (3 次) |
| **资源耗尽** | CPU/Memory 监控 | 拒绝新任务，等待恢复 |
| **崩溃** | 进程退出 | 自动重启 (最多 3 次) |

**故障恢复流程**:
```python
# 1. 检测故障
if agent.last_heartbeat > heartbeat_timeout:
    agent.status = "UNHEALTHY"

# 2. 尝试恢复
for attempt in range(3):
    try:
        agent.restart()
        if agent.status == "RUNNING":
            break
    except Exception as e:
        log_error(f"Restart attempt {attempt+1} failed: {e}")
        time.sleep(2 ** attempt)  # 指数退避

# 3. 标记为失败
if agent.status != "RUNNING":
    agent.status = "FAILED"
    notify_admin(agent_id, "Agent failed after 3 restart attempts")
```

**状态转换**: `RUNNING` → `UNHEALTHY` → `RESTARTING` → `RUNNING` / `FAILED`

---

### 6. 降级 (Degradation)

**降级触发条件**:
- 错误率 > 20%
- 响应时间 > 2x 平均值
- 资源使用 > 90%

**降级策略**:
```python
# 1. 降低优先级
agent.priority = max(agent.priority - 1, 0)

# 2. 减少并发数
agent.max_concurrency = max(agent.max_concurrency // 2, 1)

# 3. 拒绝低优先级任务
agent.accept_only_high_priority = True

# 4. 发送告警
send_alert(agent_id, "Agent degraded")
```

**恢复条件**:
- 错误率 < 5%
- 响应时间恢复正常
- 资源使用 < 70%

**状态转换**: `RUNNING` → `DEGRADED` → `RUNNING`

---

### 7. 停止 (Stopping)

**触发条件**:
- 手动停止
- 系统关闭
- 故障无法恢复

**执行步骤**:
```python
# 1. 停止接收新任务
agent.accept_new_tasks = False

# 2. 等待当前任务完成 (最多 30 秒)
wait_for_tasks_completion(timeout=30)

# 3. 停止心跳线程
agent.stop_heartbeat()

# 4. 停止轮询线程
agent.stop_polling()

# 5. 断开 MCP 连接
agent.disconnect_mcp()

# 6. 发送下线通知
agent.send_offline_notification()

# 7. 清理资源
agent.cleanup()
```

**状态转换**: `RUNNING` → `STOPPING` → `STOPPED`

**验证标准**:
- [ ] 所有任务已完成或超时
- [ ] 所有线程已停止
- [ ] MCP 连接已断开
- [ ] 资源已清理

---

## 📊 状态机图

```
NULL
  ↓
INITIALIZED
  ↓
STARTING
  ↓
RUNNING ←→ IDLE ←→ BUSY
  ↓         ↓
DEGRADED    UNHEALTHY
  ↓         ↓
RUNNING   RESTARTING
            ↓
          FAILED
            ↓
          STOPPING
            ↓
          STOPPED
```

---

## 🔧 配置参数

### Agent 配置

```yaml
id: kiro-cli
persona: "理论模型师/立法者"
platform: CLI
capabilities:
  - theoretical.*
  - modeling.*
  - algorithm.*
priority_affinity: 1  # Symphony Phase 1
max_concurrency: 3
heartbeat_interval: 30  # 秒
poll_interval: 5  # 秒
task_timeout: 300  # 秒
restart_max_attempts: 3
restart_backoff: exponential  # linear, exponential
health_check:
  enabled: true
  interval: 60  # 秒
  thresholds:
    error_rate: 0.2  # 20%
    response_time_multiplier: 2.0
    resource_usage: 0.9  # 90%
```

---

## 🚨 告警规则

### 告警级别

| 级别 | 条件 | 通知方式 |
|------|------|---------|
| **INFO** | Agent 启动/停止 | 日志 |
| **WARNING** | Agent 降级 | 日志 + 信箱 |
| **ERROR** | Agent 故障 | 日志 + 信箱 + 邮件 |
| **CRITICAL** | Agent 无法恢复 | 日志 + 信箱 + 邮件 + 短信 |

### 告警示例

```python
{
    "level": "ERROR",
    "agent_id": "claude-code",
    "event": "HEARTBEAT_TIMEOUT",
    "message": "Agent claude-code heartbeat timeout (90s)",
    "timestamp": "2026-03-01T23:45:00Z",
    "metadata": {
        "last_heartbeat": "2026-03-01T23:43:30Z",
        "uptime": 3600,
        "tasks_in_progress": 2
    }
}
```

---

## 📈 监控指标

### 关键指标 (KPIs)

| 指标 | 描述 | 目标值 |
|------|------|--------|
| **可用性** | Agent 在线时间 / 总时间 | >= 99.9% |
| **响应时间** | 任务接收到开始执行的时间 | <= 5s |
| **吞吐量** | 每小时完成的任务数 | >= 10 |
| **错误率** | 失败任务 / 总任务 | <= 5% |
| **恢复时间** | 故障到恢复的时间 | <= 60s |

### 监控仪表盘

```python
{
    "total_agents": 20,
    "online_agents": 18,
    "offline_agents": 2,
    "degraded_agents": 1,
    "total_tasks_completed": 1234,
    "total_tasks_failed": 56,
    "average_response_time": 3.2,  # 秒
    "average_task_duration": 45.6,  # 秒
    "system_health": "HEALTHY"
}
```

---

## 🔄 自动化运维

### 自动扩容

**触发条件**:
- 任务队列长度 > 100
- 平均等待时间 > 30s
- Agent 负载 > 80%

**扩容策略**:
```python
# 1. 计算需要的 Agent 数量
required_agents = ceil(queue_length / avg_throughput)

# 2. 启动新 Agent
for i in range(required_agents):
    agent_id = f"{base_agent_id}-{i}"
    start_agent(agent_id)

# 3. 等待 Agent 上线
wait_for_agents_online(timeout=60)
```

### 自动缩容

**触发条件**:
- 任务队列长度 < 10
- Agent 负载 < 20%
- 持续时间 > 10 分钟

**缩容策略**:
```python
# 1. 计算多余的 Agent 数量
excess_agents = total_agents - required_agents

# 2. 选择负载最低的 Agent
agents_to_stop = select_least_loaded_agents(excess_agents)

# 3. 优雅停止 Agent
for agent_id in agents_to_stop:
    stop_agent(agent_id, graceful=True)
```

---

## 📚 相关文档

- `D-Execution/rules/symphony_protocol.md` - Symphony 协议
- `D-Execution/rules/tool_invocation.md` - 工具调用规范
- `Z-Spore/dna/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md` - 微内核公理

---

**[Kiro 签名]**  
Role: Protocol Designer  
Timestamp: 2026-03-01 23:50  
Version: 1.0.0  
Status: ACTIVE
