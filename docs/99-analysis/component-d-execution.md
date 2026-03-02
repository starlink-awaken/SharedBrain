---
Type: Markdown
Status: Active
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md
---

# D-Execution - 执行域组件详解

## 组件概述

D-Execution 是 SharedBrain 的执行器官，负责 Agent 编排、工具调度和任务执行协调。

## 目录结构

```
organs/D-Execution/
├── rules/                         # 执行规则
├── organs/                        # 执行器官
│   ├── agent_orchestrator.py      # Agent 编排器
│   ├── execution_coordinator.py # 执行协调器
│   ├── tool_dispatcher.py        # Tool 调度器
│   ├── uri_router.py             # URI 路由器
│   ├── workspace_manager.py      # 工作空间管理器
│   └── workspace_sandbox.py      # 工作空间沙盒
├── data/                          # 执行数据
├── tests/                         # 单元测试 (32个测试)
├── README.md                      # 执行域文档
├── ARCHITECTURE.md                # 架构设计
└── MIGRATION_GUIDE.md             # 迁移指南
```

## 核心职责

### 1. AgentOrchestrator (Agent 编排器)

**位置：** `organs/D-Execution/organs/agent_orchestrator.py`

**职责：** 管理 20+ Agent Workers 的生命周期和任务分配

**核心方法：**
- `load_archetypes()`: 从 Z-Spore/archetypes/workers/ 加载原型
- `start_agent(agent_id)`: 启动指定的 Agent
- `stop_agent(agent_id)`: 停止指定的 Agent
- `get_status()`: 获取所有 Agent 的状态
- `assign_task(task)`: 根据 Symphony 协议分配任务

**Symphony 协议任务分配算法：**

```python
# 阶段化评分
if symphony_phase == required_phase:
    score += 100
elif required_phase in priority_affinity:
    score += 50

# 能力匹配
for req_cap in required_capabilities:
    if capability_matches(req_cap, agent_cap):
        score += 10

# 选择最高分的 Agent
best_agent = max(candidates, key=lambda x: x[1])
```

### 2. ToolDispatcher (工具调度器)

**位置：** `organs/D-Execution/organs/tool_dispatcher.py`

**职责：** 调度 CLI 工具执行

**核心方法：**
- `load_archetypes()`: 从 Z-Spore/archetypes/synapses/ 加载原型
- `call(tool_id, action, params)`: 调用指定的工具
- `list_tools()`: 列出所有可用的工具
- `get_tool_info(tool_id)`: 获取工具的详细信息

**命令模板替换：**

```python
# 模板
command = "docker run {{image}} {{command}}"

# 参数
params = {"image": "nginx", "command": "bash"}

# 结果
final_cmd = "docker run nginx bash"
```

### 3. ExecutionCoordinator (执行协调器)

**位置：** `organs/D-Execution/organs/execution_coordinator.py`

**职责：** 协调 Agent 和 Tool 交互，处理 BOS-URI 调用

**核心方法：**
- `call(uri, params)`: 通过 BOS-URI 调用资源
- `agent_call_tool(agent_id, tool_id, action, params)`: Agent 调用 Tool 的便捷方法
- `get_execution_log(limit)`: 获取执行日志
- `clear_log()`: 清空执行日志

### 4. URIRouter (URI 路由器)

**位置：** `organs/D-Execution/organs/uri_router.py`

**职责：** BOS-URI 解析和路由

**路由表：**
- `agent`: Agent Workers
- `tool`: CLI Tools
- `execution`: 执行系统
- `microkernel`: 微内核

**自动注册：** 自动注册 D-Execution 域的 organs

### 5. WorkspaceManager (工作空间管理器)

**位置：** `organs/D-Execution/organs/workspace_manager.py`

**职责：** 管理系统工作空间和持久化

**功能：**
- 工作空间初始化
- 资产持久化
- 状态恢复

### 6. WorkspaceSandbox (工作空间沙盒)

**职责：** 工作空间沙盒隔离

**特性：**
- BaseMembrane 沙盒隔离
- 临时工作区管理

## BOS-URI 规范

### URI 格式

```
bos://{domain}/{resource}/{action}
```

### 支持的 Domain

- `agent`: Agent Workers
- `tool`: CLI Tools
- `execution`: 执行系统
- `microkernel`: 微内核

### Agent URI

```
bos://agent/{agent_id}/start
bos://agent/{agent_id}/stop
bos://agent/{agent_id}/status
```

### Tool URI

```
bos://tool/{tool_id}/{action}
```

**示例：**
- `bos://tool/docker/ps` - 列出 Docker 容器
- `bos://tool/gh/list_prs` - 列出 GitHub PR

### Execution URI

```
bos://execution/status
bos://execution/log
```

## 与其他组件的关系

- **到 Z-Spore**: 从原型库加载 Worker 和 Tool 配置
- **到 Z-Core**: 遵守执行的治理协议
- **到 Z-Microkernel**: 通过 URI Router 实现路由
- **对上层**: 提供 Agent 和 Tool 的统一调度接口

## 总结

D-Execution 是系统的执行中枢，负责：
1. Agent 编排：管理 20+ Agent Workers 的生命周期
2. 工具调度：调度 CLI 工具执行
3. 执行协调：协调 Agent 和 Tool 交互
4. URI 路由：实现 BOS-URI 全息拓扑路由
