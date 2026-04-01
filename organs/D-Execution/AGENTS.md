---
Type: ModuleNavigator
Layer: L2
Domain: organs
Module: D-Execution
Status: ACTIVE
Updated: 2026-03-26
Authority: 3
Compiled-From: []
Keywords: [execution, orchestration, worker, symphony, task, scheduling, intent, agent, BOS-URI]
---

# ⚙️ D-Execution — 任务执行与 Agent 编排域

## ⚡ 快查

- 核心实现文件 → `organs/`（见 `organs/AGENTS.md`）
- 架构/接口文档 → `ARCHITECTURE.md`, `README.md`
- 修改 Symphony Protocol → `conductor/` 或 `organs/symphony/`
- Worker 原型定义 → `nucleus/Z-Spore/archetypes/workers/`
- 端口：API=7420，Health=8080

## 🗺️ 位置与职责

> `organs/D-Execution/` 是 B-OS 的执行引擎，负责 Agent 生命周期管理、任务调度与派发、意图处理（Intent Digestion）、原子状态机（PENDING → RUNNING → COMPLETED/FAILED）以及多 Agent 协作工作流。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `organs/agent_orchestrator.py` | Agent 编排器接口与入口 | 修改 Agent 调度逻辑 |
| `organs/agent_orchestrator_impl.py` | Agent 编排器实现 | 修改编排实现细节 |
| ~~`organs/atomic_state_manager.py`~~ | ~~已迁移至 D-Continuity~~ | 参见 `organs/D-Continuity/organs/state/` |
| `organs/intent_digestor.py` | 意图消化器（NLP → 结构化任务） | 修改意图解析逻辑 |
| `organs/intent_particle.py` | 意图粒子数据结构 | 修改意图数据模型 |
| `organs/task_manager.py` | 任务生命周期管理 | 修改任务创建/销毁 |
| `organs/task_context.py` | 任务上下文封装 | 修改任务上下文传递 |
| `organs/execution_coordinator.py` | 执行协调器 | 修改执行级协调逻辑 |
| `organs/execution_scheduler.py` | 执行调度器 | 修改任务调度策略 |
| `organs/workflow_engine_v4.py` | 工作流引擎 v4 | 修改工作流定义与执行 |
| `organs/arbitrator.py` | 仲裁器（冲突解决） | 修改 Agent 冲突仲裁 |
| `organs/base_synapse.py` | 基础突触（LLM 连接基类） | 修改 LLM 调用基础设施 |
| `organs/capability_matcher.py` | 能力匹配器 | 修改能力发现与匹配 |
| `organs/semantic_orchestrator.py` | 语义编排器 | 修改语义驱动的任务编排 |
| `organs/semantic_matcher.py` | 语义匹配器 | 修改语义相似度匹配 |
| `organs/semantic_index.py` | 语义索引 | 修改语义检索索引 |
| `organs/mapping_engine.py` | 映射引擎 | 修改能力↔任务映射 |
| `organs/llm_provider.py` | LLM 提供商适配 | 修改 LLM 后端切换逻辑 |
| ~~`organs/model_validator.py`~~ | ~~已迁移至 D-Harness~~ | 参见 `organs/D-Harness/organs/validation/` |
| `organs/perception_manager.py` | 感知管理器 | 修改环境感知逻辑 |
| `organs/knowledge_extractor.py` | 知识提取器 | 修改执行过程知识抽取 |
| ~~`organs/crystallization_engine.py`~~ | ~~已迁移至 D-Harness~~ | 参见 `organs/D-Harness/organs/validation/` |
| ~~`organs/transfer_orchestrator.py`~~ | ~~已迁移至 D-Continuity~~ | 参见 `organs/D-Continuity/organs/continuity/` |
| `organs/message_janitor.py` | 消息清洁器 | 修改消息队列清理 |
| `organs/distributed_message_janitor.py` | 分布式消息清洁器 | 修改分布式清理 |
| `organs/universal_worker.py` | 通用工作节点 | 修改工作节点实现 |
| `organs/worker_abstraction.py` | 工作节点抽象 | 修改工作节点基类 |
| `organs/worker_node.py` | 工作节点实现 | 修改具体工作节点 |
| `organs/worker_registry.py` | 工作节点注册表 | 修改节点注册/发现 |
| ~~`organs/voice_session_particle_queue.py`~~ | ~~已迁移至 D-Continuity~~ | 参见 `organs/D-Continuity/organs/session/` |
| `organs/worker_profile.py` | 工作节点画像 | 修改节点能力描述 |
| `organs/swarm_lifecycle_manager.py` | Swarm 生命周期管理器 | 修改多 Agent 群体管理 |
| ~~`organs/snapshot_manager.py`~~ | ~~已迁移至 D-Harness~~ | 参见 `organs/D-Harness/organs/snapshot/` |
| `organs/structural_merger.py` | 结构合并器 | 修改结构化输出合并 |
| `organs/sub_agent_runner.py` | 子智能体运行器 | 修改子任务并行分发、最小权限上下文传递 |
| `organs/synthesis_engine.py` | 结果合成引擎 | 修改多 agent / sub-agent 结果合成逻辑 |
| `organs/output_reshaper.py` | 输出格式重塑器 | 修改执行结果格式化 |
| `organs/metabolic_monitor.py` | 代谢监控器，管理进程隔离盾 (Cgroups/Nice) | 修改资源消耗监控与物理隔离逻辑时 |
| `organs/nks_task_planner.py` | NKS 任务规划器 | 修改基于知识图的任务规划 |
| `organs/main_controller.py` | 域主控制器 | 修改域级生命周期 |
| `organs/workspace_manager.py` | 工作空间管理器 | 修改工作空间创建/隔离 |
| `organs/workspace_sandbox.py` | 工作空间沙箱 | 修改沙箱隔离策略 |
| `organs/uri_router.py` | URI 路由器 | 修改资源 URI 路由 |
| `organs/init_task_db.py` | 任务数据库初始化 | 修改任务 DB Schema |
| ~~`organs/harness_config.py`~~ | ~~已迁移至 D-Harness~~ | 参见 `organs/D-Harness/organs/core/` |
| ~~`organs/harness_controller.py`~~ | ~~已迁移至 D-Harness~~ | 参见 `organs/D-Harness/organs/core/` |
| ~~`organs/harness_logger.py`~~ | ~~已迁移至 D-Harness~~ | 参见 `organs/D-Harness/organs/core/` |
| ~~`organs/harness_metrics.py`~~ | ~~已迁移至 D-Harness~~ | 参见 `organs/D-Harness/organs/core/` |
| ~~`organs/arena_harness.py`~~ | ~~已迁移至 D-Harness~~ | 参见 `organs/D-Harness/organs/arena/` |
| `organs/synapse_anthropic.py` | Anthropic Claude 突触 | 修改 Claude API 集成 |
| `organs/synapse_github.py` | GitHub 突触 | 修改 GitHub API 集成 |
| `organs/synapse_ollama.py` | Ollama 突触 | 修改本地 LLM 集成 |
| `organs/github_api_client.py` | GitHub API 客户端 | 修改 GitHub REST 调用 |
| `organs/npm_api_client.py` | npm API 客户端 | 修改 npm 包查询 |
| `organs/pypi_api_client.py` | PyPI API 客户端 | 修改 PyPI 包查询 |
| `organs/ils_engine.py` | ILS 引擎（增量学习系统） | 修改增量学习逻辑 |
| `organs/ils_plugins.py` | ILS 插件 | 修改 ILS 插件 |
| `organs/ils_types.py` | ILS 类型定义 | 修改 ILS 数据结构 |
| `organs/ils_defaults.py` | ILS 默认配置 | 修改 ILS 默认参数 |
| `organs/skill_extractor.py` | 技能提取器 | 修改 Agent 技能识别 |
| `organs/communication/` | 通信模块（消息代理、角色消息） | 修改 Agent 间通信协议 |
| `organs/adapters/` | 外部适配器层 | 修改适配器实现 |
| `organs/engine/` | 引擎核心组件 | 修改引擎内部逻辑 |
| `organs/core/` | 核心抽象 | 修改基础协议 |
| `organs/symphony/` | Symphony 多 Agent 协作框架 | 修改 Agent 协作模式 |
| `organs/mapping/` | 映射配置 | 修改映射规则 |
| `organs/models/` | 数据模型 | 修改模型定义 |
| `organs/services/` | 服务层 | 修改服务封装 |
| `organs/utils/` | 工具函数 | 修改工具函数 |
| `data/` | 域数据文件 | 读取/修改域级数据 |
| `rules/` | 域规则文件 | 修改域级规则 |
| `migrations/` | 数据库迁移脚本 | 执行/修改 Schema 迁移 |

### 通信子模块速查 (`organs/communication/`)

| 文件 | 职责 |
|------|------|
| `message_broker.py` | 消息代理（发布/订阅） |
| `role_message.py` | 角色间消息结构 |

### 原子状态机转换规则

```
PENDING → RUNNING      (任务被工作节点领取)
RUNNING → COMPLETED    (任务成功完成)
RUNNING → FAILED       (任务执行失败)
RUNNING → CANCELLED    (任务被取消)
FAILED  → PENDING      (重试，需显式重置)
```

所有状态转换通过 `atomic_state_manager.py` 执行，保证并发安全。

## ✍️ 操作规范

### 命名规范

- LLM 突触: `synapse_<provider>.py`
- 外部 API 客户端: `<service>_api_client.py`
- 工作节点: `<type>_worker.py`
- 测试文件: `tests/unit/organs/D-Execution/test_<module>.py`

### 约束

1. **状态原子性**: 所有任务状态变更必须通过 `atomic_state_manager.py`，禁止直接修改任务状态字段
2. **意图粒子不可变**: `intent_particle.py` 定义的数据结构一旦创建应视为不可变
3. **工作节点注册**: 新工作节点必须在 `worker_registry.py` 注册后才能接收任务
4. **沙箱隔离**: 工作空间操作通过 `workspace_sandbox.py`，不允许跨工作空间直接访问
5. **突触基类**: 所有 LLM 集成必须继承 `base_synapse.py`，保证接口一致性
6. **测试夹具**: 执行域测试优先使用 `harness_*` 夹具，而非直接 mock
7. **Arena harness 归属**: `organs/arena_harness.py` 是正式实现；`conductor/arena/arena.py` 仅保留兼容导入壳

## 🔗 依赖关系

- **依赖于**: `D-Memory`（任务上下文存储）, `D-Gateway`（HTTP 任务派发）, LLM 提供商（外部）
- **被依赖于**: `conductor/`（高层编排）, `bin/`（CLI 触发）, `bos_daemon/`（守护进程）
- **对外接口**: `organs/agent_orchestrator.py`（编排入口）, `organs/task_manager.py`（任务 API）

## ✅ 验证与测试

```bash
# 运行 D-Execution 全部测试（38 个测试文件）
python3 -m pytest tests/unit/organs/D-Execution/ -q --override-ini="addopts=" --timeout=60

# 核心执行组件测试
python3 -m pytest tests/unit/organs/D-Execution/test_execution_components.py \
  tests/unit/organs/D-Execution/test_execution_coordinator.py \
  tests/unit/organs/D-Execution/test_execution_scheduler.py \
  -q --override-ini="addopts=" --timeout=60

# Agent 编排测试
python3 -m pytest tests/unit/organs/D-Execution/test_agent_orchestrator.py \
  tests/unit/organs/D-Execution/test_agent_orchestrator_simple.py \
  -q --override-ini="addopts=" --timeout=60

# 意图处理测试
python3 -m pytest tests/unit/organs/D-Execution/test_intent_digestor.py \
  tests/unit/organs/D-Execution/test_intent_particle.py \
  tests/unit/organs/D-Execution/test_intent_resilience.py \
  -q --override-ini="addopts=" --timeout=60

# 代谢与预算测试
python3 -m pytest tests/unit/organs/D-Execution/metabolism/ \
  tests/unit/organs/D-Execution/test_dynamic_budgeting.py \
  -q --override-ini="addopts=" --timeout=60
```

## 📚 文档位置

- 域架构: `ARCHITECTURE.md`
- 迁移指南: `MIGRATION_GUIDE.md`
- 域说明: `README.md`
- 测试夹具说明: `organs/harness_config.py` 内注释

## 🔄 如何更新本文件

新增子系统/接口时同步**路由表**；更新 `Updated:` 字段（`YYYY-MM-DD`）。
验证：`python3 organs/D-Logos/organs/context_compiler.py --validate organs/D-Execution/AGENTS.md`
