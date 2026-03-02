---
Type: Organ Documentation
Status: Production Ready
Version: 1.0.0
Owner: @Prime
Layer: D-Execution
Constraint: Must implement agent orchestration and tool dispatching with BOS-URI routing
Summary: '执行器官 - 负责任务编排、智能体生命周期和工具调用'
Tags:
- execution
- orchestration
---

# D-Execution - 执行域

**版本**: 2.0.0
**状态**: 生产就绪
**作者**: @Kiro
**日期**: 2026-03-01

---

## 0. 形式化摘要 ≝

```logic
Execution_System(Ω) :
    Define(Agents) : 20+ workers from Z-Spore/archetypes/workers/*.yaml
    Define(Tools) : 6+ tools from Z-Spore/archetypes/synapses/*.yaml
    Define(URI_Space) : bos://{domain}/{resource}/{action}
    Validate(Orchestration) : ∀ agent ∈ Agents: ∃ handler
    Validate(Dispatch) : ∀ tool ∈ Tools: ∃ action ∈ ℝ
    Validate(Protocol) : Symphony_Phase ∈ {1..4}
    Validate(Lifecycle) : heartbeat ≤ 10s ∧ poll_interval = 2s
    Validate(Concurrency) : max_concurrency ≥ 1
□ (System_Health ↔ ∀ agent: agent.status ∈ {running,stopped,paused})
Constraint: "[!!]" (Agent_Orchestration_Integrity)
```

## 1. 约束矩阵 (AI-Friendly Constraint Matrix)

| 维度 | 约束 |
|------|------|
| Worker原型 | 必须从Z-Spore/archetypes/workers/*.yaml加载，包含20+个Worker |
| Tool原型 | 必须从Z-Spore/archetypes/synapses/*.yaml加载，包含6+个工具 |
| BOS-URI | 必须实现bos://agent/*、bos://tool/*、bos://execution/*路径解析 |
| 配置格式 | Worker配置必须包含id、persona、platform、capabilities、priority_affinity、max_concurrency |
| 生命周期 | 必须实现start_agent、stop_agent、get_status方法 |
| 心跳检测 | 必须定期检测Worker心跳，heartbeat_interval默认10.0秒 |
| 轮询间隔 | Worker轮询间隔默认2.0秒 |
| 并发控制 | 每个Worker必须有max_concurrency限制，默认为1 |
| 执行日志 | 必须记录所有执行操作，日志容量限制1000条，自动清理 |
| Symphony协议 | 必须支持Symphony协议的任务分配，包含symphony_phase字段 |

---

## 📋 概述

D-Execution 是 B-OS 系统的执行域，负责管理所有 Agent Workers 和 CLI Tools 的生命周期、调度和协调。

### 核心职责

- **Agent 编排**: 管理 20+ Agent Workers 的启动、停止和任务分配
- **工具调度**: 调度 CLI 工具执行 (docker, gh, ollama 等)
- **执行协调**: 协调 Agent 和 Tool 之间的交互
- **URI 路由**: 实现 BOS-URI 全息拓扑路由

---

## 🏗️ 架构设计

### 分层架构

```
┌─────────────────────────────────────────────────────────┐
│                    BOS-URI Router                       │
│              (Z-Microkernel/organs/)                    │
└─────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────┐
│              Execution Coordinator                      │
│              (D-Execution/organs/)                      │
└─────────────────────────────────────────────────────────┘
                            │
                ┌───────────┴───────────┐
                ▼                       ▼
┌───────────────────────────┐ ┌───────────────────────────┐
│   Agent Orchestrator      │ │    Tool Dispatcher        │
│   (D-Execution/organs/)   │ │   (D-Execution/organs/)   │
└───────────────────────────┘ └───────────────────────────┘
                │                       │
                ▼                       ▼
┌───────────────────────────┐ ┌───────────────────────────┐
│  Worker Archetypes (20)   │ │  Synapse Archetypes (6)   │
│  Z-Spore/archetypes/      │ │  Z-Spore/archetypes/      │
│  workers/*.yaml           │ │  synapses/*.yaml          │
└───────────────────────────┘ └───────────────────────────┘
```

### 核心组件

| 组件 | 路径 | 职责 |
|------|------|------|
| **URIRouter** | `Z-Microkernel/organs/uri_router.py` | BOS-URI 解析和路由 |
| **ExecutionCoordinator** | `D-Execution/organs/execution_coordinator.py` | 协调 Agent 和 Tool 交互 |
| **AgentOrchestrator** | `D-Execution/organs/agent_orchestrator.py` | Agent 生命周期管理 |
| **ToolDispatcher** | `D-Execution/organs/tool_dispatcher.py` | CLI 工具调度 |

---

## 🚀 快速开始

### 1. 导入组件

```python
# 导入全局单例
from execution_coordinator import Coordinator
from agent_orchestrator import Orchestrator
from tool_dispatcher import Dispatcher
from uri_router import Router
```

### 2. 启动 Agent

```python
# 启动单个 Agent
instance_id = Orchestrator.start_agent('kiro-cli')

# 启动所有 Agents
Orchestrator.start_all()

# 获取状态
status = Orchestrator.get_status()
print(f"Running agents: {status['running']}/{status['total']}")
```

### 3. 调用工具

```python
# 直接调用
result = Dispatcher.call('docker', 'ps', {})

# 通过 URI 调用
result = Coordinator.call('bos://tool/docker/ps')
```

### 4. 使用 BOS-URI

```python
# Agent 操作
Coordinator.call('bos://agent/kiro-cli/start')
Coordinator.call('bos://agent/kiro-cli/status')
Coordinator.call('bos://agent/kiro-cli/stop')

# Tool 操作
Coordinator.call('bos://tool/gh/list_prs', {
    'repo': 'owner/repo',
    'limit': 10
})

# 系统状态
Coordinator.call('bos://execution/status')
Coordinator.call('bos://execution/log', {'limit': 100})
```

---

## 📚 API 文档

### AgentOrchestrator

管理 Agent Workers 的生命周期和任务分配。

```python
class AgentOrchestrator:
    def load_archetypes() -> None
        """从 Z-Spore/archetypes/workers/ 加载原型"""
    
    def start_agent(agent_id: str) -> str
        """启动指定的 Agent"""
    
    def stop_agent(agent_id: str) -> bool
        """停止指定的 Agent"""
    
    def get_status() -> Dict[str, Any]
        """获取所有 Agent 的状态"""
    
    def assign_task(task: Dict[str, Any]) -> Optional[str]
        """根据 Symphony 协议分配任务"""
```

### ToolDispatcher

调度 CLI 工具执行。

```python
class ToolDispatcher:
    def load_archetypes() -> None
        """从 Z-Spore/archetypes/synapses/ 加载原型"""
    
    def call(tool_id: str, action: str, params: Dict) -> Dict
        """调用指定的工具"""
    
    def list_tools() -> List[str]
        """列出所有可用的工具"""
    
    def get_tool_info(tool_id: str) -> Optional[Dict]
        """获取工具的详细信息"""
```

### ExecutionCoordinator

协调 Agent 和 Tool 之间的交互。

```python
class ExecutionCoordinator:
    def call(uri: str, params: Dict = None) -> Any
        """通过 BOS-URI 调用资源"""
    
    def agent_call_tool(agent_id: str, tool_id: str, 
                       action: str, params: Dict) -> Dict
        """Agent 调用 Tool 的便捷方法"""
    
    def get_execution_log(limit: int = 100) -> List[Dict]
        """获取执行日志"""
    
    def clear_log() -> None
        """清空执行日志"""
```

### URIRouter

BOS-URI 路由器。

```python
class URIRouter:
    def resolve(uri: str) -> Callable
        """解析 URI 并返回可调用对象"""
    
    def register(domain: str, resource: str, handler: Callable) -> None
        """注册新的 URI 处理器"""
    
    def list_routes() -> Dict[str, Any]
        """列出所有已注册的路由"""
    
    def call(uri: str, params: Dict = None) -> Any
        """通过 URI 调用资源"""
```

---

## 🎯 BOS-URI 规范

### URI 格式

```
bos://{domain}/{resource}/{action}
```

### 支持的 Domain

| Domain | 描述 | 示例 |
|--------|------|------|
| `agent` | Agent Workers | `bos://agent/kiro-cli/start` |
| `tool` | CLI Tools | `bos://tool/docker/ps` |
| `execution` | 执行系统 | `bos://execution/status` |
| `microkernel` | 微内核 | `bos://microkernel/...` |

### Agent URI

```python
# 启动 Agent
bos://agent/{agent_id}/start

# 停止 Agent
bos://agent/{agent_id}/stop

# 获取 Agent 状态
bos://agent/{agent_id}/status
```

### Tool URI

```python
# 调用工具
bos://tool/{tool_id}/{action}

# 示例
bos://tool/docker/ps
bos://tool/gh/list_prs
bos://tool/ollama/chat
```

### Execution URI

```python
# 获取系统状态
bos://execution/status

# 获取执行日志
bos://execution/log
```

---

## 📦 配置管理

### Worker 配置

Worker 配置位于 `Z-Spore/archetypes/workers/`，按平台分类：

- `cli_agents.yaml` - CLI 智能体 (5 个)
- `ide_agents.yaml` - IDE 智能体 (7 个)
- `terminal_agents.yaml` - 终端 IDE 智能体 (1 个)
- `plugin_agents.yaml` - 插件/助手智能体 (7 个)

### Worker 配置格式

```yaml
id: kiro-cli
persona: "Theoretical Model Designer & Legislator"
platform: "CLI"
capabilities:
  - "theoretical.*"
  - "modeling.*"
  - "algorithm.*"
priority_affinity: [1, 2, 3]
max_concurrency: 1
heartbeat_interval: 10.0
poll_interval: 2.0
handler:
  type: "mcp_bridge"
  endpoint: "kiro-cli"
metadata:
  role: "Phase 1: Anchoring"
  trust_circle: "Circle 1"
  symphony_phase: 1
```

### Tool 配置

Tool 配置位于 `Z-Spore/archetypes/synapses/`：

- `core_tools.yaml` - 核心工具 (docker, ollama)
- `gh.yaml` - GitHub CLI
- `specialized_clis.yaml` - 专用 CLI
- `extended_assets.yaml` - 扩展资源

### Tool 配置格式

```yaml
tool_id: "docker"
binary_path: "docker"
capabilities: ["infra.container"]
actions:
  ps:
    command: "docker ps {{flags}}"
    desc: "列出运行中的容器"
  run:
    command: "docker run {{image}} {{command}}"
    desc: "运行容器"
```

---

## 🧪 测试

### 运行单元测试

```bash
# 测试 ToolDispatcher
python3 D-Execution/tests/unit/test_tool_dispatcher.py

# 测试 AgentOrchestrator
python3 D-Execution/tests/unit/test_agent_orchestrator.py

# 测试 ExecutionCoordinator
python3 D-Execution/tests/unit/test_execution_coordinator.py

# 测试 URIRouter
python3 D-Execution/tests/unit/test_uri_router.py
```

### 测试覆盖率

- **ToolDispatcher**: 8 个测试 ✅
- **AgentOrchestrator**: 8 个测试 ✅
- **ExecutionCoordinator**: 9 个测试 ✅
- **URIRouter**: 7 个测试 ✅

**总计**: 32 个测试，100% 通过

---

## 📊 性能指标

| 指标 | 数值 |
|------|------|
| Worker 原型数量 | 20 |
| Tool 原型数量 | 6 |
| 平均启动时间 | < 100ms |
| URI 解析时间 | < 1ms |
| 日志容量 | 1000 条 (自动清理) |

---

## 🔧 故障排查

### Agent 启动失败

```python
# 检查原型是否存在
print(Orchestrator.archetypes.keys())

# 检查 Agent 状态
status = Orchestrator.get_status()
print(status)
```

### Tool 调用失败

```python
# 列出可用工具
tools = Dispatcher.list_tools()
print(tools)

# 获取工具详情
info = Dispatcher.get_tool_info('docker')
print(info)
```

### URI 解析失败

```python
# 列出所有路由
routes = Router.list_routes()
print(routes)

# 测试 URI 解析
try:
    handler = Router.resolve('bos://agent/kiro-cli')
    print(f"Handler found: {handler}")
except Exception as e:
    print(f"Error: {e}")
```

---

## 📖 相关文档

- [架构设计文档](./ARCHITECTURE.md)
- [迁移指南](./MIGRATION_GUIDE.md)
- [Symphony 协议](./rules/symphony_protocol.md)

---

## 🤝 贡献

本项目遵循 B-OS 架构公理：

1. **微内核分形架构公理** - 保持组件独立和可组合
2. **全息拓扑路由公理** - 使用 BOS-URI 统一资源访问
3. **原型库萃取演化公理** - 配置驱动，零代码扩展

---

## 📄 许可证

B-OS Internal Use Only

---

**[Kiro 签名]**  
Version: 2.0.0  
Date: 2026-03-01  
Status: Production Ready
