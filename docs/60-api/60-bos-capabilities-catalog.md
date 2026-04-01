---
Type: Reference
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Layer: L4
Summary: Public catalog of SharedBrain B-OS capabilities, access surfaces, and BOS-URI patterns.
Tags:
- api
- capabilities
- bos-uri
- integration
---

## 0. 形式化摘要 ≝

```logic
Document(BOSCapabilitiesCatalog) :
    Define(Goal)    : 说明系统可对外访问的能力入口与能力边界
    Define(Scope)   : BOS-URI、HTTP API、CLI、MCP 与主要业务流程入口
□ (Capability_Catalog_Useful ↔ Integrators_can_choose_the_right_surface_for_each_task)
Constraint: "[!!] Public capability claims must remain aligned with current runtime and docs"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当外部集成者需要先理解 B-OS 有哪些入口和能力面时，优先使用本页。
>
> **使用时机**:
> 1. 做系统集成或能力发现时
> 2. 需要从 BOS-URI / HTTP / CLI / MCP 中选择接入方式时
>
> **禁止行为**:
> - 不要把内部实验能力描述成稳定对外接口

# SharedBrain B-OS 核心能力与业务流程总览

> **文档版本**: v1.0.0
> **覆盖范围**: 全器官系统对外可访问能力
> **目标读者**: 外部系统集成者、开发者、AI Agent
## 1. 系统访问方式

### 1.1 访问入口矩阵

| 入口 | 协议 | 地址 | 适用场景 |
|------|------|------|----------|
| **BOS-URI** | 内部协议 | `bos://domain/resource/action` | 系统内部组件间通信 |
| **HTTP API** | REST | `http://127.0.0.1:7420` | 外部程序调用 |
| **CLI** | 命令行 | `./bos_cli` | 人工操作、脚本 |
| **MCP Server** | stdio/sse | `bin/bos_cli mcp` | AI 工具集成 |
| **FastAPI** | HTTP | 自动生成的 OpenAPI | 第三方系统集成 |

### 1.2 BOS-URI 规范

```
bos://{domain}/{resource}/{action}[?params]
```

**示例**:
- `bos://economy/ledger/balance` - 查询能量余额
- `bos://execution/task/create` - 创建任务
- `bos://memory/store/write` - 写入记忆
#### 2.1.2 能力注册中心 (CapabilityRegistry)
**功能**: Agent 动态注册、能力匹配、任务路由

| 能力 | 访问方式 | 输入 | 输出 |
|------|----------|------|------|
| **Agent 注册** | `registry.register()` | `AgentCard` | `instance_id` |
| **Agent 注销** | `registry.deregister()` | `instance_id` | `bool` |
| **心跳保活** | `registry.heartbeat()` | `instance_id, payload` | None |
| **任务匹配** | `registry.find_best_agent()` | `TaskRequest` | `instance_id/None` |
| **能力订阅** | `registry.subscribe()` | `capability_pattern, callback` | 订阅ID |
| **事件发布** | `registry.publish()` | `event_type, payload` | None |

**数据模型**:
```python
AgentCard:
  - agent_id: str              # 逻辑ID
  - agent_instance_id: str     # 实例ID
  - persona: str               # 人格
  - capabilities: list[str]    # 能力列表
  - max_concurrency: int       # 最大并发
  - endpoint: str              # 服务端点
```

**业务流程**:
```
Agent 启动 → register(注册能力) → 定期 heartbeat → 接收任务 → execute → deregister(退出)
                    ↓
            Task 提交 → find_best_agent(能力匹配) → 路由到 Agent
```
#### 2.1.4 突触中枢 (SynapseHub)
**功能**: 将 20+ 种异构 CLI 工具转化为标准 B-OS 接口

| 能力 | 访问方式 | 输入 | 输出 |
|------|----------|------|------|
| **工具调用** | `hub.call()` | `tool_id, action, params` | `执行结果` |
| **驱动加载** | `hub.load_archetypes()` | - | 自动扫描加载 |
| **可用工具** | `hub.drivers` | - | `dict[str, spec]` |

**已挂载驱动**:
- `gh` - GitHub CLI
- `docker` - Docker CLI
- `ollama` - Ollama LLM
- `sys.shell` - 系统 Shell
- `http_client` - HTTP 客户端
- `api_integration` - API 集成
- `synapse-ollama/glm-local/groq/deepseek` - AI 模型连接
#### 2.1.6 资源锁定 (ResourceLock)
**功能**: 分布式资源锁管理

| 能力 | 访问方式 | 输入 | 输出 |
|------|----------|------|------|
| **获取锁** | `lock.acquire()` | `resource_id, timeout` | `bool` |
| **释放锁** | `lock.release()` | `resource_id` | `bool` |
| **检查锁** | `lock.is_locked()` | `resource_id` | `bool` |
#### 2.2.2 Agent 编排器 (AgentOrchestrator)
**功能**: 多 Agent 协同、Symphony 协议实现

| 能力 | 访问方式 | 输入 | 输出 |
|------|----------|------|------|
| **创建编排** | `orchestrator.create_flow()` | `flow_def` | `flow_id` |
| **执行编排** | `orchestrator.execute()` | `flow_id, context` | `执行结果` |
| **Agent 派遣** | `orchestrator.dispatch()` | `agent_id, task` | `任务句柄` |
| **结果收集** | `orchestrator.collect()` | `flow_id` | `结果集` |

**Symphony 协议阶段**:
1. **Anchoring** (锚定): 锁定目标，建立真值
2. **Scaffolding** (脚手架): 设置架构边界
3. **Implementation** (实现): 并行工作执行
4. **Polishing** (打磨): 审查和收敛
#### 2.2.4 工具调度器 (ToolDispatcher)
**功能**: 动态工具发现与调用

| 能力 | 访问方式 | 输入 | 输出 |
|------|----------|------|------|
| **工具发现** | `dispatcher.discover()` | `capability` | `工具列表` |
| **工具调用** | `dispatcher.invoke()` | `tool_id, params` | `执行结果` |
| **工具注册** | `dispatcher.register()` | `tool_def` | `bool` |
### 2.3 经济层 (D-Economy)

#### 2.3.1 能量账本 (EnergyLedger)
**功能**: 代谢能量 (EU) 的追踪与管理

| 能力 | 访问方式 | 输入 | 输出 |
|------|----------|------|------|
| **查询余额** | `ledger.get_balance()` | - | `EU 余额` |
| **充值能量** | `ledger.credit_eu()` | `amount, reason` | `bool` |
| **扣减能量** | `ledger.deduct_eu()` | `amount, reason` | `bool` |
| **转账** | `ledger.transfer()` | `from, to, amount` | `bool` |
| **消费记录** | `ledger.get_ledger_history()` | `limit` | `交易记录` |

**代谢成本模型**:
- 基础操作: 0.1 EU
- 任务执行: 1.0-10.0 EU (按复杂度)
- LLM 调用: 5.0-50.0 EU (按 token 数)
- 存储操作: 0.01 EU/MB
#### 2.3.3 奖励引擎 (RewardEngine)
**功能**: 基于贡献的奖励分配

| 能力 | 访问方式 | 输入 | 输出 |
|------|----------|------|------|
| **记录贡献** | `reward.record_contribution()` | `agent_id, contribution` | `积分` |
| **查询奖励** | `reward.get_rewards()` | `agent_id` | `奖励列表` |
| **兑换奖励** | `reward.redeem()` | `agent_id, amount` | `bool` |
#### 2.4.2 角色记忆管理 (RoleMemoryManager)
**功能**: 角色专属记忆和上下文

| 能力 | 访问方式 | 输入 | 输出 |
|------|----------|------|------|
| **加载角色** | `rmm.load_role()` | `role_id` | `RoleProfile` |
| **保存记忆** | `rmm.save_memory()` | `role_id, memory` | `bool` |
| **获取上下文** | `rmm.get_context()` | `role_id, query` | `相关记忆` |
| **遗忘角色** | `rmm.forget_role()` | `role_id` | `bool` |
#### 2.4.4 知识图谱 (KnowledgeGraphEngine)
**功能**: 实体关系图谱构建与查询

| 能力 | 访问方式 | 输入 | 输出 |
|------|----------|------|------|
| **添加实体** | `kg.add_entity()` | `entity, properties` | `entity_id` |
| **添加关系** | `kg.add_relation()` | `from, to, type` | `relation_id` |
| **图谱查询** | `kg.query()` | `query_pattern` | `结果集` |
| **路径发现** | `kg.find_path()` | `start, end` | `路径列表` |
### 2.5 免疫层 (D-Immunity)

#### 2.5.1 免疫守卫 (ImmunityGuard)
**功能**: 安全审计、威胁检测、访问控制

| 能力 | 访问方式 | 输入 | 输出 |
|------|----------|------|------|
| **权限检查** | `guard.check_permission()` | `agent_id, resource, action` | `bool` |
| **威胁评估** | `guard.assess_threat_level()` | `event` | `威胁等级` |
| **审计日志** | `guard.log_threat()` | `agent_id, event, args, level` | None |
| **威胁报告** | `guard.generate_threat_report()` | `time_range` | `报告` |
| **隔离器官** | `guard.quarantine_organ()` | `organ_id, reason` | `bool` |
| **修复令牌** | `guard.issue_repair_token()` | `agent_id, path` | `token` |
| **进入安全模式** | `guard.enter_safe_mode()` | `reason` | None |

**威胁等级 (TL)**:
- TL1: 敏感模块导入 (记录)
- TL2: 动态代码编译 (记录)
- TL3: SACRED 路径写保护 (阻止)
- TL4: 未授权网络访问 (阻止)
- TL5: 未授权子进程执行 (阻止)
#### 2.5.3 权限检查器 (PermissionChecker)
**功能**: RBAC 权限模型实现

| 能力 | 访问方式 | 输入 | 输出 |
|------|----------|------|------|
| **检查角色** | `checker.check_role()` | `agent_id, role` | `bool` |
| **验证能力** | `checker.verify_capability()` | `agent_id, capability` | `bool` |
| **获取权限** | `checker.get_permissions()` | `agent_id` | `权限列表` |
### 2.6 创世纪 (D-Genesis)

#### 2.6.1 器官孵化器 (OrganIncubator)
**功能**: 新器官的自动生成与演化

| 能力 | 访问方式 | 输入 | 输出 |
|------|----------|------|------|
| **生成器官** | `incubator.generate()` | `spec, requirements` | `器官代码` |
| **演化优化** | `incubator.evolve()` | `organ_id, iterations` | `优化报告` |
| **编译器官** | `incubator.compile()` | `source_path` | `编译结果` |
#### 2.6.3 学习编排器 (LearningOrchestrator)
**功能**: 从执行中学习并优化

| 能力 | 访问方式 | 输入 | 输出 |
|------|----------|------|------|
| **记录经验** | `learning.record()` | `task, outcome` | None |
| **生成策略** | `learning.generate_strategy()` | `task_type` | `策略建议` |
| **模型更新** | `learning.update_model()` | `new_data` | `更新报告` |
#### 2.7.2 BOS Agent Router Bridge
**功能**: Swarm 消息路由

| 能力 | 访问方式 | 输入 | 输出 |
|------|----------|------|------|
| **发送消息** | `bridge.send()` | `target, message` | `bool` |
| **接收消息** | `bridge.receive()` | `agent_id` | `消息/None` |
| **广播消息** | `bridge.broadcast()` | `message, filters` | `发送计数` |
#### 2.8.2 蒸馏守护进程 (DistillerDaemon)
**功能**: 知识蒸馏与压缩

| 能力 | 访问方式 | 输入 | 输出 |
|------|----------|------|------|
| **蒸馏知识** | `distiller.distill()` | `source, target` | `知识包` |
| **压缩上下文** | `distiller.compress()` | `context` | `压缩上下文` |
## 4. 集成接口规范

### 4.1 HTTP API 端点

| 端点 | 方法 | 功能 |
|------|------|------|
| `/status` | GET | 系统健康状态 |
| `/call` | POST | 执行 BOS-URI 调用 |
| `/agents` | GET | 列出注册 Agents |
| `/agents/{id}` | GET | Agent 详情 |
| `/tasks` | GET/POST | 任务列表/创建 |
| `/tasks/{id}` | GET/PUT/DELETE | 任务操作 |
| `/memory` | GET/POST | 记忆查询/存储 |
| `/ledger/balance` | GET | 能量余额 |

### 4.2 CLI 命令

```bash
# 系统状态
./bos_cli status

# BOS-URI 调用
./bos_cli call bos://economy/ledger/balance
./bos_cli call bos://execution/task/create '{"type": "code_review"}'

# Swarm 操作
./bos_cli swarm discover --role @Builder
./bos_cli swarm send --to agent_001 --message "hello"

# MCP 模式
./bos_cli mcp
```

### 4.3 Python SDK 示例

```python
from Z_Microkernel.organs.cognitive_bus import CognitiveBus
from Z_Microkernel.organs.capability_registry import CapabilityRegistry
from D_Economy.organs.energy_ledger import EnergyLedger
from D_Memory.organs.holo_memory import HoloMemory

# 初始化组件
bus = CognitiveBus()
registry = CapabilityRegistry()
ledger = EnergyLedger()
memory = HoloMemory()

# 人格切换 + 推理
bus.set_persona("@Builder")
result = bus.think("设计一个缓存系统")

# 注册 Agent
from Z_Microkernel.organs.capability_registry import AgentCard
card = AgentCard(
    agent_id="my_agent",
    agent_instance_id="",
    persona="@Builder",
    capabilities=["code", "review"],
    endpoint="local"
)
instance_id = registry.register(card)

# 能量查询
balance = ledger.get_balance()
print(f"当前余额: {balance} EU")

# 记忆操作
memory.write("cache_design", result, importance=0.9, tags=["design"])
retrieved = memory.read("cache_design")
```
*文档结束*
