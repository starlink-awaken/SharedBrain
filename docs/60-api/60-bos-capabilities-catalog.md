---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for 60-bos-capabilities-catalog.md'
Tags:
- auto-metadata
Authority: docs/AGENTS.md
---

## 0. 形式化摘要 ≝

```logic
Document(Name) :
    Define(Goal)    : [待补充 - 一句话描述文档目标]
    Define(Scope)   : [待补充 - 适用范围]
□ (Success_Criteria)
Constraint: "[!!]" (关键约束)
```

## 🤖 AI Semantic Context

> **AI 指引**: [待补充 - AI 应如何理解和使用此文档]
>
> **使用时机**:
> 1. [场景 1 - 待补充]
> 2. [场景 2 - 待补充]
>
> **禁止行为**:
> - [禁止事项 1 - 待补充]



# SharedBrain B-OS 核心能力与业务流程总览

> **文档版本**: v1.0.0
> **覆盖范围**: 全器官系统对外可访问能力
> **目标读者**: 外部系统集成者、开发者、AI Agent

---

## 📋 目录

1. [系统访问方式](#1-系统访问方式)
2. [核心能力分层](#2-核心能力分层)
   - 2.1 [基础设施层 (Z-Microkernel)](#21-基础设施层-z-microkernel)
   - 2.2 [执行层 (D-Execution)](#22-执行层-d-execution)
   - 2.3 [经济层 (D-Economy)](#23-经济层-d-economy)
   - 2.4 [记忆层 (D-Memory)](#24-记忆层-d-memory)
   - 2.5 [免疫层 (D-Immunity)](#25-免疫层-d-immunity)
   - 2.6 [创世纪 (D-Genesis)](#26-创世纪-d-genesis)
   - 2.7 [网关层 (D-Gateway)](#27-网关层-d-gateway)
   - 2.8 [清理层 (D-Excretion)](#28-清理层-d-excretion)
3. [业务流程图谱](#3-业务流程图谱)
4. [集成接口规范](#4-集成接口规范)

---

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

---

## 2. 核心能力分层

### 2.1 基础设施层 (Z-Microkernel)

#### 2.1.1 认知总线 (CognitiveBus)
**功能**: 系统的语义 CPU，统一分发推理请求，支持人格切换

| 能力 | 访问方式 | 输入 | 输出 |
|------|----------|------|------|
| **人格切换** | `bus.set_persona()` | `persona: @Builder/@Devil/@Sage/@Keeper/@Board` | None |
| **语义思考** | `bus.think()` | `prompt, context, schema` | 推理结果/None |
| **知识蒸馏** | `bus.distill()` | `content, format` | 结构化知识 |
| **文档生成** | `bus.scribe()` | `content, template` | 格式化文档 |

**业务流程**:
```
外部请求 → set_persona(选择人格) → think(推理) → 返回结果
```

---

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

---

#### 2.1.3 URI 路由系统 (URIRouter)
**功能**: `bos://` 协议的逻辑寻址，语义路径到物理实例映射

| 能力 | 访问方式 | 输入 | 输出 |
|------|----------|------|------|
| **URI 解析** | `router.resolve_uri()` | `uri: str` | `物理地址/None` |
| **路由注册** | `router.register_route()` | `pattern, target_id` | `bool` |
| **动态绑定** | `router.bind()` | `wildcard, endpoint` | `bool` |

---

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

---

#### 2.1.5 健康检查 (HealthCheck)
**功能**: 系统健康状态监控与报告

| 能力 | 访问方式 | 输入 | 输出 |
|------|----------|------|------|
| **组件注册** | `hc.register_component()` | `name, version, status` | None |
| **状态更新** | `hc.update_component_status()` | `name, status, message` | `bool` |
| **状态查询** | `hc.get_component_status()` | `name` | `状态字典` |
| **指标摘要** | `hc.get_metrics_summary()` | - | `指标字典` |

---

#### 2.1.6 资源锁定 (ResourceLock)
**功能**: 分布式资源锁管理

| 能力 | 访问方式 | 输入 | 输出 |
|------|----------|------|------|
| **获取锁** | `lock.acquire()` | `resource_id, timeout` | `bool` |
| **释放锁** | `lock.release()` | `resource_id` | `bool` |
| **检查锁** | `lock.is_locked()` | `resource_id` | `bool` |

---

### 2.2 执行层 (D-Execution)

#### 2.2.1 任务执行协调器 (ExecutionCoordinator)
**功能**: 任务生命周期管理、执行编排

| 能力 | 访问方式 | 输入 | 输出 |
|------|----------|------|------|
| **创建任务** | `coordinator.create_task()` | `task_def` | `task_id` |
| **提交任务** | `coordinator.submit_task()` | `task_id` | `执行结果` |
| **取消任务** | `coordinator.cancel_task()` | `task_id` | `bool` |
| **查询状态** | `coordinator.get_task_status()` | `task_id` | `状态字典` |
| **任务列表** | `coordinator.list_tasks()` | `filters` | `任务列表` |

**任务生命周期**:
```
CREATED → SUBMITTED → PENDING → RUNNING → COMPLETED/FAILED/CANCELLED
```

---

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

---

#### 2.2.3 工作空间管理 (WorkspaceManager)
**功能**: 隔离的执行环境管理

| 能力 | 访问方式 | 输入 | 输出 |
|------|----------|------|------|
| **创建工作空间** | `wm.create()` | `name, config` | `workspace_id` |
| **激活工作空间** | `wm.activate()` | `workspace_id` | `bool` |
| **清理工作空间** | `wm.cleanup()` | `workspace_id` | `bool` |
| **文件同步** | `wm.sync_files()` | `src, dst` | `同步报告` |

---

#### 2.2.4 工具调度器 (ToolDispatcher)
**功能**: 动态工具发现与调用

| 能力 | 访问方式 | 输入 | 输出 |
|------|----------|------|------|
| **工具发现** | `dispatcher.discover()` | `capability` | `工具列表` |
| **工具调用** | `dispatcher.invoke()` | `tool_id, params` | `执行结果` |
| **工具注册** | `dispatcher.register()` | `tool_def` | `bool` |

---

#### 2.2.5 知识提取器 (KnowledgeExtractor)
**功能**: 从代码/文档中提取结构化知识

| 能力 | 访问方式 | 输入 | 输出 |
|------|----------|------|------|
| **代码分析** | `extractor.analyze_code()` | `file_path` | `知识图谱` |
| **语义嵌入** | `extractor.embed()` | `content` | `向量表示` |
| **实体识别** | `extractor.extract_entities()` | `text` | `实体列表` |

---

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

---

#### 2.3.2 代谢优化器 (EnergyOptimizer)
**功能**: 能量使用优化建议

| 能力 | 访问方式 | 输入 | 输出 |
|------|----------|------|------|
| **效率分析** | `optimizer.analyze()` | `time_range` | `效率报告` |
| **优化建议** | `optimizer.suggest()` | `target` | `建议列表` |
| **预算设置** | `optimizer.set_budget()` | `budget` | `bool` |

---

#### 2.3.3 奖励引擎 (RewardEngine)
**功能**: 基于贡献的奖励分配

| 能力 | 访问方式 | 输入 | 输出 |
|------|----------|------|------|
| **记录贡献** | `reward.record_contribution()` | `agent_id, contribution` | `积分` |
| **查询奖励** | `reward.get_rewards()` | `agent_id` | `奖励列表` |
| **兑换奖励** | `reward.redeem()` | `agent_id, amount` | `bool` |

---

### 2.4 记忆层 (D-Memory)

#### 2.4.1 全息记忆 (HoloMemory)
**功能**: 分层记忆存储 (工作记忆 + 长期记忆)

| 能力 | 访问方式 | 输入 | 输出 |
|------|----------|------|------|
| **写入记忆** | `memory.write()` | `key, value, importance, ttl` | None |
| **读取记忆** | `memory.read()` | `key` | `value/None` |
| **工作记忆存储** | `memory.wm_store()` | `key, value` | `bool` |
| **记忆巩固** | `memory.consolidate()` | `strategy` | `报告` |
| **遗忘记忆** | `memory.forget()` | `key` | `bool` |
| **统计信息** | `memory.get_stats()` | - | `统计字典` |

**记忆分层**:
- **WM (Working Memory)**: 热数据，内存存储，1000 条目上限
- **LTM (Long-Term Memory)**: 冷数据，SQLite 存储

---

#### 2.4.2 角色记忆管理 (RoleMemoryManager)
**功能**: 角色专属记忆和上下文

| 能力 | 访问方式 | 输入 | 输出 |
|------|----------|------|------|
| **加载角色** | `rmm.load_role()` | `role_id` | `RoleProfile` |
| **保存记忆** | `rmm.save_memory()` | `role_id, memory` | `bool` |
| **获取上下文** | `rmm.get_context()` | `role_id, query` | `相关记忆` |
| **遗忘角色** | `rmm.forget_role()` | `role_id` | `bool` |

---

#### 2.4.3 会话存储 (SessionStorage)
**功能**: 多轮对话状态管理

| 能力 | 访问方式 | 输入 | 输出 |
|------|----------|------|------|
| **创建会话** | `session.create()` | `session_id, metadata` | `句柄` |
| **追加消息** | `session.append()` | `session_id, message` | `bool` |
| **获取历史** | `session.get_history()` | `session_id` | `消息列表` |
| **清空会话** | `session.clear()` | `session_id` | `bool` |

---

#### 2.4.4 知识图谱 (KnowledgeGraphEngine)
**功能**: 实体关系图谱构建与查询

| 能力 | 访问方式 | 输入 | 输出 |
|------|----------|------|------|
| **添加实体** | `kg.add_entity()` | `entity, properties` | `entity_id` |
| **添加关系** | `kg.add_relation()` | `from, to, type` | `relation_id` |
| **图谱查询** | `kg.query()` | `query_pattern` | `结果集` |
| **路径发现** | `kg.find_path()` | `start, end` | `路径列表` |

---

#### 2.4.5 向量记忆网关 (VectorMemoryGateway)
**功能**: 语义相似度搜索

| 能力 | 访问方式 | 输入 | 输出 |
|------|----------|------|------|
| **存储向量** | `vmg.store()` | `content, embedding` | `vector_id` |
| **语义搜索** | `vmg.search()` | `query_embedding, top_k` | `相似结果` |
| **最近邻** | `vmg.nearest()` | `vector_id, top_k` | `邻居列表` |

---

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

---

#### 2.5.2 语法审计器 (SyntaxAuditor)
**功能**: 代码安全扫描

| 能力 | 访问方式 | 输入 | 输出 |
|------|----------|------|------|
| **代码扫描** | `auditor.scan()` | `file_path/code` | `漏洞报告` |
| **合规检查** | `auditor.check_compliance()` | `code, standard` | `合规报告` |
| **修复建议** | `auditor.suggest_fix()` | `issue_id` | `修复方案` |

---

#### 2.5.3 权限检查器 (PermissionChecker)
**功能**: RBAC 权限模型实现

| 能力 | 访问方式 | 输入 | 输出 |
|------|----------|------|------|
| **检查角色** | `checker.check_role()` | `agent_id, role` | `bool` |
| **验证能力** | `checker.verify_capability()` | `agent_id, capability` | `bool` |
| **获取权限** | `checker.get_permissions()` | `agent_id` | `权限列表` |

---

#### 2.5.4 审计账本 (AuditLedger)
**功能**: 不可篡改的操作日志

| 能力 | 访问方式 | 输入 | 输出 |
|------|----------|------|------|
| **记录事件** | `ledger.record()` | `event_type, payload` | `record_id` |
| **查询日志** | `ledger.query()` | `filters, time_range` | `日志列表` |
| **导出审计** | `ledger.export()` | `format, range` | `审计文件` |

---

### 2.6 创世纪 (D-Genesis)

#### 2.6.1 器官孵化器 (OrganIncubator)
**功能**: 新器官的自动生成与演化

| 能力 | 访问方式 | 输入 | 输出 |
|------|----------|------|------|
| **生成器官** | `incubator.generate()` | `spec, requirements` | `器官代码` |
| **演化优化** | `incubator.evolve()` | `organ_id, iterations` | `优化报告` |
| **编译器官** | `incubator.compile()` | `source_path` | `编译结果` |

---

#### 2.6.2 重构引擎 (RefactoringEngine)
**功能**: 自动代码重构与优化

| 能力 | 访问方式 | 输入 | 输出 |
|------|----------|------|------|
| **分析代码** | `refactor.analyze()` | `file_path` | `问题列表` |
| **执行重构** | `refactor.execute()` | `file_path, operations` | `重构报告` |
| **验证重构** | `refactor.verify()` | `original, refactored` | `验证报告` |

---

#### 2.6.3 学习编排器 (LearningOrchestrator)
**功能**: 从执行中学习并优化

| 能力 | 访问方式 | 输入 | 输出 |
|------|----------|------|------|
| **记录经验** | `learning.record()` | `task, outcome` | None |
| **生成策略** | `learning.generate_strategy()` | `task_type` | `策略建议` |
| **模型更新** | `learning.update_model()` | `new_data` | `更新报告` |

---

### 2.7 网关层 (D-Gateway)

#### 2.7.1 MCP Server
**功能**: Model Context Protocol 服务，供外部 AI 工具调用

| 能力 | 访问方式 | 输入 | 输出 |
|------|----------|------|------|
| **Agent 消息** | `agent_send()` | `source, target, phase, content` | `msg_id` |
| **Agent 发现** | `agent_discover()` | `role_id` | `可用 Agents` |
| **消息查询** | `agent_inbox()` | `agent_id, status` | `消息列表` |
| **标记已读** | `agent_mark_done()` | `agent_id, msg_id` | `bool` |

**消息阶段 (Phase)**:
- 1: ANCHORING
- 2: SCAFFOLDING
- 3: IMPLEMENTATION
- 4: POLISHING
- 5: COMPLETION

---

#### 2.7.2 BOS Agent Router Bridge
**功能**: Swarm 消息路由

| 能力 | 访问方式 | 输入 | 输出 |
|------|----------|------|------|
| **发送消息** | `bridge.send()` | `target, message` | `bool` |
| **接收消息** | `bridge.receive()` | `agent_id` | `消息/None` |
| **广播消息** | `bridge.broadcast()` | `message, filters` | `发送计数` |

---

### 2.8 清理层 (D-Excretion)

#### 2.8.1 溶酶体 (Lysosome)
**功能**: 垃圾回收与熵减

| 能力 | 访问方式 | 输入 | 输出 |
|------|----------|------|------|
| **清理任务** | `lysosome.cleanup_tasks()` | `status, age` | `清理计数` |
| **归档记忆** | `lysosome.archive_memory()` | `age_threshold` | `归档报告` |
| **压缩存储** | `lysosome.compress()` | `target_path` | `压缩率` |
| **熵报告** | `lysosome.entropy_report()` | - | `系统熵值` |

---

#### 2.8.2 蒸馏守护进程 (DistillerDaemon)
**功能**: 知识蒸馏与压缩

| 能力 | 访问方式 | 输入 | 输出 |
|------|----------|------|------|
| **蒸馏知识** | `distiller.distill()` | `source, target` | `知识包` |
| **压缩上下文** | `distiller.compress()` | `context` | `压缩上下文` |

---

## 3. 业务流程图谱

### 3.1 任务执行完整流程

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        任务执行业务流程 (Task Execution Flow)                 │
└─────────────────────────────────────────────────────────────────────────────┘

[外部请求]
    ↓
┌─────────────────┐
│ 1. URI 路由      │ bos://execution/task/create
│    (URIRouter)  │
└────────┬────────┘
         ↓
┌─────────────────┐
│ 2. 权限检查      │ ImmunityGuard.check_permission()
│    (Immunity)   │
└────────┬────────┘
         ↓ (通过)
┌─────────────────┐
│ 3. 能量预扣      │ EnergyLedger.deduct_eu()
│    (Economy)    │
└────────┬────────┘
         ↓ (余额充足)
┌─────────────────┐
│ 4. 任务创建      │ ExecutionCoordinator.create_task()
│    (Execution)  │
└────────┬────────┘
         ↓
┌─────────────────┐
│ 5. Agent 匹配    │ CapabilityRegistry.find_best_agent()
│    (Microkernel)│
└────────┬────────┘
         ↓
┌─────────────────┐
│ 6. 任务派遣      │ AgentOrchestrator.dispatch()
│    (Execution)  │
└────────┬────────┘
         ↓
┌─────────────────┐
│ 7. 执行监控      │ HealthCheck.update_component_status()
│    (Health)     │
└────────┬────────┘
         ↓
┌─────────────────┐
│ 8. 结果存储      │ HoloMemory.write()
│    (Memory)     │
└────────┬────────┘
         ↓
┌─────────────────┐
│ 9. 能量结算      │ EnergyLedger.credit_eu()/deduct_eu()
│    (Economy)    │
└────────┬────────┘
         ↓
┌─────────────────┐
│ 10. 审计日志     │ AuditLedger.record()
│    (Immunity)   │
└─────────────────┘
    ↓
[返回结果]
```

### 3.2 Agent 生命周期流程

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         Agent 生命周期 (Agent Lifecycle)                      │
└─────────────────────────────────────────────────────────────────────────────┘

[Agent 启动]
    ↓
┌─────────────────────────────────────┐
│ 1. 注册                              │
│    CapabilityRegistry.register()    │
│    - 提交 AgentCard                 │
│    - 声明 capabilities              │
└──────────────┬──────────────────────┘
               ↓
┌─────────────────────────────────────┐
│ 2. 激活                              │
│    - 开始心跳                        │
│    - heartbeat() every 30s          │
└──────────────┬──────────────────────┘
               ↓
┌─────────────────────────────────────┐
│ 3. 任务接收                          │
│    - 订阅 capability 频道            │
│    - 接收 TaskRequest               │
└──────────────┬──────────────────────┘
               ↓
┌─────────────────────────────────────┐
│ 4. 执行中                             │
│    - 更新 load                       │
│    - 定期 heartbeat                  │
│    - 状态: ONLINE                    │
└──────────────┬──────────────────────┘
               ↓
┌─────────────────────────────────────┐
│ 5. 任务完成                          │
│    - 提交结果                        │
│    - 记录贡献                        │
│    - 获得 EU 奖励                    │
└──────────────┬──────────────────────┘
               ↓
┌─────────────────────────────────────┐
│ 6. 注销/超时                         │
│    - deregister() / 心跳超时         │
│    - 状态: OFFLINE                   │
└─────────────────────────────────────┘
```

### 3.3 认知处理流程

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        认知处理流程 (Cognitive Processing)                    │
└─────────────────────────────────────────────────────────────────────────────┘

[用户输入/任务]
    ↓
┌─────────────────────────────────────┐
│ 1. 人格选择                          │
│    CognitiveBus.set_persona()       │
│    - @Builder: 构建模式             │
│    - @Devil: 批判模式               │
│    - @Sage: 分析模式                │
│    - @Keeper: 维护模式              │
└──────────────┬──────────────────────┘
               ↓
┌─────────────────────────────────────┐
│ 2. 上下文加载                        │
│    RoleMemoryManager.get_context()  │
│    HoloMemory.read()                │
└──────────────┬──────────────────────┘
               ↓
┌─────────────────────────────────────┐
│ 3. 推理执行                          │
│    CognitiveBus.think()             │
│    - Possession 模式: 等待外部 AI   │
│    - Self 模式: 调用内部 LLM        │
└──────────────┬──────────────────────┘
               ↓
┌─────────────────────────────────────┐
│ 4. 知识存储                          │
│    HoloMemory.write()               │
│    KnowledgeGraphEngine.add_*()     │
└──────────────┬──────────────────────┘
               ↓
┌─────────────────────────────────────┐
│ 5. 结果输出                          │
│    CognitiveBus.scribe()            │
│    CognitiveBus.distill()           │
└─────────────────────────────────────┘
    ↓
[输出/行动]
```

### 3.4 安全审计流程

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        安全审计流程 (Security Audit)                          │
└─────────────────────────────────────────────────────────────────────────────┘

[系统调用/文件访问/网络请求]
    ↓
┌─────────────────────────────────────┐
│ 1. 拦截                              │
│    ImmunityGuard.immunity_audit_hook│
└──────────────┬──────────────────────┘
               ↓
┌─────────────────────────────────────┐
│ 2. 威胁评估                          │
│    - TL1: import 检查               │
│    - TL2: compile 检查              │
│    - TL3: 文件写保护                │
│    - TL4: 网络访问                  │
│    - TL5: 子进程                    │
└──────────────┬──────────────────────┘
               ↓
┌─────────────────────────────────────┐
│ 3. 决策                              │
│    ├─ 允许 → 继续执行               │
│    ├─ 记录 → 审计日志               │
│    └─ 阻止 → 抛出异常               │
└──────────────┬──────────────────────┘
               ↓
┌─────────────────────────────────────┐
│ 4. 日志记录                          │
│    AuditLedger.record()             │
│    - 时间戳                          │
│    - Agent ID                        │
│    - 事件类型                        │
│    - 威胁等级                        │
└─────────────────────────────────────┘
```

---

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

---

## 5. 附录

### 5.1 环境变量

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `BOS_ROOT` | 项目根目录 | 自动检测 |
| `BOS_DAEMON_URL` | 守护进程地址 | `http://127.0.0.1:7420` |
| `BOS_REGISTRY_DB` | 注册中心数据库 | `nucleus/Z-Microkernel/data/registry.db` |
| `BOS_MEMORY_DB` | 记忆数据库 | `organs/D-Memory/data/ACT-memory.db` |
| `BOS_LEDGER_DB` | 能量账本数据库 | `organs/D-Economy/data/ACT-metabolic.db` |
| `BOS_AUDIT_DB` | 审计数据库 | `organs/D-Immunity/data/audit_log.db` |

### 5.2 数据库 Schema

**agents 表**:
```sql
instance_id TEXT PRIMARY KEY
agent_id TEXT NOT NULL
persona TEXT NOT NULL
capabilities TEXT (JSON)
max_concurrency INTEGER
current_load INTEGER
endpoint TEXT
status TEXT (ONLINE/OFFLINE)
last_seen REAL
```

**pending_tasks 表**:
```sql
task_id TEXT PRIMARY KEY
required_capabilities TEXT (JSON)
priority INTEGER
payload TEXT (JSON)
created_at REAL
expires_at REAL
```

---

*文档结束*
