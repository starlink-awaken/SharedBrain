# 📚 SharedBrain B-OS 文档体系完整解析

**阅读日期**: 2026-03-13  
**阅读范围**: `docs/` 目录下全部核心文档  
**分析师**: Qoder AI (配备 PUA + Unified-Workflow-Hub)

---

## 🗺️ 文档地图总览

```
docs/
├── 00-overview/          # 📖 项目概览（入口层）
│   ├── 01-product-overview.md      # 产品定位与技术栈
│   ├── 02-quick-start.md           # 5 分钟快速上手（含 3 个实战任务）
│   ├── 03-contributing.md          # 贡献指南
│   ├── 04-code-of-conduct.md       # 行为准则
│   ├── 05-agents.md                # Agent 架构参考
│   ├── 05-getting-started.md       # 完整入门指南
│   ├── 06-roadmap.md               # M1-M4 实施路线图 ✅
│   ├── 07-product-vision.md        # 产品愿景与北极星目标 ✅
│   ├── 08-repository-boundaries.md # 仓库边界定义
│   └── feature-maturity.md         # 功能成熟度评估
│
├── 10-strategy/          # 🎯 战略层 - 为什么做、做什么
│   ├── 11-product-requirements.md  # PRD
│   ├── 12-product-roadmap.md       # 产品路线图
│   └── 13-operations-strategy.md   # 运营策略
│
├── 20-architecture/      # 🏛️ 架构层 - 怎么设计（核心）
│   ├── 20-system-architecture.md   # 四视图模型
│   ├── 21-b-os-architecture.md     # B-OS 标准架构
│   ├── 22-intent-metabolism-system.md    # 意图代谢系统
│   ├── 23-cognitive-injection-pipeline.md # 认知注入管道
│   ├── 24-autonomous-phagocytosis-loop.md # 自吞噬进化环
│   ├── 25-functional-architecture.md     # 功能架构
│   ├── 26-universal-synapse-analysis.md  # 通用突触分析
│   ├── 27-microkernel-decoupling-design.md # 微内核解耦
│   ├── 28-rule-matrix-architecture.md    # 规则矩阵
│   ├── 29-universal-synapse-architecture.md # 通用突触架构
│   ├── 30-bos-uri-contract-protocol.md   # BOS-URI 协议
│   ├── 32-rule-layer-restructuring.md    # 规则层重构
│   ├── 33-role-worker-decoupling.md      # 角色 - 工作者解耦
│   ├── 35-file-management-architecture.md # 文件管理架构
│   ├── 36-possession-swarm-architecture.mmd # 附身蜂群架构图
│   ├── 38-technical-blueprint.md     # 技术蓝图 (75KB) ✅
│   └── 39-phase10-architecture-spec.md # Phase10 架构规范
│
├── 25-implementation/    # 🔨 实施层 - 怎么执行
│   └── milestones/             # 里程碑实施文档
│       └── tech-debt-tracker.md      # 技术债追踪
│
├── 30-user-guides/       # 📘 用户指南 - 怎么使用
│   ├── 31-holo-swarm-manual.md     # 全息蜂群手册
│   ├── 32-operator-manual.md       # 操作员手册 (18KB)
│   ├── 33-cli-guide.md             # CLI 完整命令参考 (29KB) ✅
│   └── 34-meta-swarm-guide.md      # 元蜂群指南
│
├── 40-operations/        # ⚙️ 运维层 - 怎么维护
│   ├── 40-prerequisites.md         # 部署前置条件
│   ├── 41-bootstrap-usage.md       # Bootstrap 使用指南
│   ├── 42-deployment-guide.md      # 部署指南 (推荐入口)
│   ├── 43-slo-baseline.md          # SLO 基线指标
│   ├── 46-health-check-guide.md    # 健康检查指南
│   ├── 46-runbook.md               # 运维操作手册
│   └── 60-troubleshooting-guide.md # 故障排查指南
│
├── 50-reference/         # 📚 参考层 - 技术参考
│   ├── whitepapers/                # 白皮书
│   └── technical-notes/            # 技术笔记
│
├── 60-api/               # 🔌 API 文档
│   ├── 00-api-versioning-policy.md # API 版本策略
│   ├── 60-bos-capabilities-catalog.md  # BOS 能力目录 (32KB)
│   ├── 61-nks-api-reference.md     # NKS API 参考 (36KB)
│   ├── 62-worker-pool-scaling-guide.md # Worker 池扩展指南
│   ├── 63-llm-provider-integration.md  # LLM 提供商集成
│   ├── 64-tool-registry-and-tool-calling.md # Tool 注册与调用
│   ├── 65-monitoring-and-observability.md # 监控与可观测性
│   ├── 66-mcp-resources-and-prompts.md   # MCP 资源与 Prompts
│   └── 67-memory-api-reference.md  # Memory API 参考
│
└── 90-internal/          # 🔒 内部文档
    ├── governance/                 # 治理文档
    │   └── adr/                    # ADR 决策记录
    └── archive/                    # 归档文档
```

---

## 📖 核心文档深度解析

### 1. 快速开始指南 (02-quick-start.md)

**关键内容**:
- **3 个实战任务**，从 Hello World 到完整功能开发
- **Task 1**: Synapse Mesh 路由机制（代码示例完整可运行）
- **Task 2**: 创建 Organ 并使用 OrganIncubator 管理生命周期
- **Task 3**: D-Memory 统一 API（HoloMemory + MemoryGateway）

**亮点代码**:
```python
# Task 1: Worker 注册与路由
class HelloWorker(ISynapseWorker):
    def execute(self, envelope: MessageEnvelope) -> MessageEnvelope:
        name = envelope.payload.get("name", "World")
        return MessageEnvelope(
            type="RESULT",
            payload={"greeting": f"Hello, {name}!"}
        )

# Task 2: Organ 生命周期管理
incubator = OrganIncubator()
incubator.register(organ_id="notepad", organ_class=NotepadOrgan)
notepad = incubator.incubate("notepad")  # → RUNNING
notepad.write_note("title", "body")
incubator.dispose("notepad")  # → DISPOSED

# Task 3: Memory Gateway token 控制
token = gateway.issue_access_pass(worker_id="agent:001", role="read_write")
gateway.write_memory(uri="bos://...", token=token, content="...")
gateway.revoke_token(token)  # 权限回收
```

**故障排查章节**包含 6 大场景：
1. Daemon 启动失败
2. 端口冲突 (7420/8080/7421)
3. Import 错误
4. `bos doctor` 报错
5. 测试失败
6. MCP Server 不可达

---

### 2. 产品愿景文档 (07-product-vision.md) ⭐⭐⭐⭐⭐

**核心洞察**:

#### 本体论差异 - B-OS vs Agent 框架

| 维度 | 工具范式 (LangChain/CrewAI) | 生命范式 (B-OS) |
|------|---------------------------|----------------|
| **存在方式** | 被调用时存在，调用后消亡 | 持续存在，跨会话 |
| **身份连续性** | 每次运行是全新执行单元 | 身份持久化，记忆跟随 |
| **资源消耗** | 计算成本，无意义 | 新陈代谢，有意义 |
| **优化方向** | 完成这次调用 | 成为更好的系统 |
| **迭代结果** | 每次从零开始 | 经验积累，越用越强 |

**哲学宣言**:
> *"工具的版本是人为递增的；生命的演化是经验积累的自然结果。"*

#### MEMRL 进化机制

```
任务结果评估（奖励信号）
     ↓
经验写入 HoloMemory（带时间戳、来源角色、置信度）
     ↓
下次同类任务自动召回相关经验
     ↓
决策质量提升 → 更高质量奖励信号
```

**专化属性**: 不同 Worker 发展出差异化「专长记忆域」
- `@SecurityReviewer` → 安全模式知识
- `@PerfReviewer` → 性能优化知识
- 彼此独立，可在 ResultAggregator 合并升华

#### 价值主张矩阵

| 特性 | B-OS | LangChain | AutoGPT | CrewAI | 差异化点 |
|------|------|-----------|---------|--------|---------|
| **任务编排** | 蜂群模式，自动分解 | 手动 Chain | 自主循环，难控 | 角色固定 | 🤖 自动判断复杂度 |
| **角色系统** | 附身模式，秒切 | Prompt 模板 | 单一 Agent | 固定角色 | 🎭 意识附身，记忆跟随 |
| **记忆系统** | HoloMemory 持久化 | 外挂向量库 | 文件系统 | 无原生 | 🧠 生命记忆，角色绑定 |
| **跨进程通信** | MCP + BOS-URI | 无 | 无 | 无 | 🔗 独有神经突触 |
| **自主进化** | MEMRL 闭环 | 无 | 无 | 无 | 🌱 唯一「越用越强」 |

---

### 3. 实施路线图 (06-roadmap.md) ⭐⭐⭐⭐⭐

**当前状态**: v5.4.1 Beta - Phase: Immune & Dreaming

**关键发现**: 约 **20-25% 关键功能待实现**

#### 四大里程碑（已完成 M1-M3，M4 进行中）

```
M1 执行管道打通 ✅  →  M2 安全可靠性 ✅  →  M3 分布式联邦 ✅  →  M4 自治进化 🟡
（解锁任务运行）       （加固现有功能）        （跨节点协作）         （自学习进化）
```

#### M1 执行管道打通 ✅

**工作项**:
- T1: Domain Bus 6 核心方法（publish/subscribe/request/unsubscribe/history/shutdown）
- T2: Z-Spore 4 Archetype 接口（ToolDispatcher/AgentOrchestrator/URIRouter/ExecutionCoordinator）
- T3: CAPABILITY_MATCH 路由策略
- T4: AtomicStateManager 持久化（SQLite backend）
- T5: BosURIRouter 具体实现（正则解析 + fnmatch 静态路由 + SynapseRegistry fallback）

**验收标准**:
- ✅ `test_domain_bus.py` 全覆盖
- ✅ `test_capability_match.py` 验证匹配率排序
- ✅ `test_uri_router.py` 端到端路由成功
- ✅ `test_synapse_integration.py` 18 passed
- ✅ Ruff lint: 0 errors

#### M2 安全与可靠性加固 ✅

**工作项**:
- T1: AuditLedger 哈希链完整性校验（verify_integrity）
- T2: Permission Guard TTL 缓存（TTL=300s）
- T3: Role Runtime State 持久化（SQLiteRoleRuntimeStateStorage）
- T4: BaseMembrane Security Gateway 动态发现
- T5: MetabolicWatchdog 自愈闭环（freeze_agent + postmortem）

**验收标准**:
- ✅ 篡改日志后 verify_integrity() 返回 False
- ✅ 过期权限不被缓存命中
- ✅ checkpoint 恢复数据一致
- ✅ EU 耗尽时 agent 被冻结

#### M3 分布式联邦 ✅

**工作项**:
- T1: D-Gateway FederationRouter（HTTP POST 转发 + circuit-breaker）
- T2: RemoteSynapseProxy（远端 Worker 包装为本地对象）
- T3: URIRouter 跨节点扩展（`bos://node-{id}/...`）
- T4: UnifiedMemoryAPI（并行查询 HoloMemory + FactGraph + NKS）
- T5: 向量搜索 ANN 索引（部分完成，待接入 sentence-transformers）

**验收标准**:
- ✅ 跨节点 URI 解析链路完整
- ✅ query() 同时命中三个子系统
- ⚠️ 向量搜索性能：10k 记录 < 50ms（待完成）
- ✅ 远端节点宕机优雅降级

#### M4 自治进化 🟡（进行中）

**工作项**:
- T1: L2-Law RFC 执行管道（propose/vote/enforce/revoke/audit_trail）✅
- T2: MEMRL 强化学习核心（Q-Learning + replay buffer）✅
- T3: GeneStitcher 基因缝合（Q 表策略→Archetype 提案）✅
- T4: Arena 评估框架（run_benchmark + score 智能密度评分）✅

**验收标准**:
- ✅ RFC 完整流程跑通
- ✅ Q-Learning 核心逻辑实现
- ✅ GeneStitcher 生成合法提案
- ✅ Arena 智能密度评分

---

### 4. CLI 指南 (33-cli-guide.md) ⭐⭐⭐⭐

**命令可用性矩阵**:

| 命令 | Offline | Daemon Required |
|------|---------|----------------|
| `status` | ✅ Yes | ❌ No |
| `health` | ✅ Yes | ❌ No |
| `init` | ✅ Yes | ❌ No |
| `task list` | ✅ Yes | ❌ No |
| `memory query` | ✅ Yes | ❌ No |
| `call` | ❌ No | ✅ Yes |
| `task submit` | ❌ No | ✅ Yes |
| `task status` | ❌ No | ✅ Yes |
| `swarm radar` | ❌ No | ✅ Yes |
| `swarm nodes` | ❌ No | ✅ Yes |

**核心命令详解**:

#### bos possess（附身模式）
```bash
bin/bos possess nucleus/Z-Spore/archetypes/workers/cli_agents.yaml
# 输出：Session ID 保存到 .bos_session
```

#### bos call（直接 URI 调用）
```bash
bin/bos call bos://agent/kiro-cli/start
bin/bos call bos://execution/status
bin/bos call bos://memory/facts/query?q=authentication
```

#### bos dashboard（实时 TUI）
```
┌─ SharedBrain B-OS Holographic Dashboard ─ System: ACTIVE ─┐
│ Subsystems          │ Swarm Radar                          │
│ ● D-Execution: ACTIVE│ 🤖 @Sisyphus [ACTIVE]               │
│ ● D-Economy: ACTIVE │    EU: ████████░░░░ 8.2/20.0         │
│ ● D-Memory: ACTIVE  │ 🤖 @Kiro [ACTIVE]                    │
└─────────────────────┴──────────────────────────────────────┘
```

---

### 5. 技术蓝图 (38-technical-blueprint.md) ⭐⭐⭐⭐⭐

**文档体积**: 75KB - 最详尽的技术文档

**核心内容**:
- 完整系统组件图
- 数据流分析
- 接口契约定义
- 性能基准指标
- 扩展性设计

---

### 6. BOS 能力目录 (60-bos-capabilities-catalog.md) ⭐⭐⭐⭐

**能力分类**:

| 域 | 能力数 | 代表能力 |
|----|--------|---------|
| **Agent Management** | 12 | create/destroy/invoke/monitor |
| **Tool Execution** | 8 | invoke/audit/rollback |
| **Memory Operations** | 15 | write/read/search/consolidate |
| **Economy** | 6 | transfer/audit/reward |
| **Immunity** | 10 | audit/verify/isolate |
| **Gateway** | 8 | discover/route/forward |

**调用示例**:
```python
# Agent 调用
await call_uri("bos://agent/worker_001/invoke", {
    "task": "code_review",
    "payload": {...}
})

# Memory 检索
results = await call_uri("bos://memory/holo/search", {
    "query": "user authentication best practices",
    "limit": 5,
    "semantic": True
})
```

---

## 📊 文档统计

### 文档体量分析

| 分类 | 文档数 | 总大小 | 平均大小 |
|------|--------|--------|---------|
| **00-overview** | 11 | ~150KB | 14KB |
| **20-architecture** | 20+ | ~400KB | 20KB |
| **30-user-guides** | 4 | ~60KB | 15KB |
| **40-operations** | 8 | ~100KB | 12KB |
| **60-api** | 10 | ~200KB | 20KB |
| **总计** | **53+** | **~910KB** | **17KB** |

### 最大文档 TOP 5

1. `38-technical-blueprint.md` - 75KB
2. `36-possession-swarm-architecture.png` - 196KB (图表)
3. `61-nks-api-reference.md` - 36KB
4. `60-bos-capabilities-catalog.md` - 32KB
5. `02-quick-start.md` - 26KB

---

## 🎯 推荐阅读路径

### 新用户（首次接触）
```
01-product-overview.md → 02-quick-start.md → 33-cli-guide.md
```

### 开发者（准备贡献）
```
05-agents.md → 06-roadmap.md → 20-system-architecture.md → 38-technical-blueprint.md
```

### 架构师（深入理解）
```
20-system-architecture.md → 21-b-os-architecture.md → 27-microkernel-decoupling.md → 33-role-worker-decoupling.md
```

### 运维人员（生产部署）
```
40-prerequisites.md → 50-deployment-guide.md → 46-health-check-guide.md → 60-troubleshooting-guide.md
```

### 产品经理（把握方向）
```
07-product-vision.md → 11-product-requirements.md → 12-product-roadmap.md → 06-roadmap.md
```

---

## 💡 关键洞察

### 1. 文档即代码 (Documentation as Code)

每个文档都有 YAML frontmatter：
```yaml
---
Type: Architecture
Status: ACTIVE
Layer: 20
Authority: docs/AGENTS.md
Updated: '2026-03-07'
---
```

支持自动化审计：
```bash
python3 bin/devtools/audit/metadata_audit.py
```

### 2. 四层文档体系

| 层级 | 用途 | 示例 |
|------|------|------|
| **L-1 起源** | 哲学基础 | SOUL.md |
| **L0 天道** | 公理法则 | L0-Genome/ |
| **L1 愿景** | 战略方向 | product-vision.md |
| **L2 治理** | 规范约束 | roadmap.md, RFCs |
| **L3 执行** | 操作指南 | user-guides/, api/ |
| **L4 运营** | 实践记录 | operations/, tests/ |

### 3. D-Context 导航体系

**31 个 AGENTS.md 文件**覆盖全局：
- L0: 1 个（根目录）
- L1: 9 个（顶层域）
- L2: 16 个（模块级）
- L3: 6 个（实现层）

验证命令：
```bash
python3 bin/bos-dev contexts --check-all
```

---

## 🔗 文档间引用关系

### 高频被引文档 TOP 5

1. **SOUL.md** - 被引 50+ 次（宪法级）
2. **AGENTS.md** - 被引 40+ 次（操作手册）
3. **20-system-architecture.md** - 被引 30+ 次
4. **06-roadmap.md** - 被引 25+ 次
5. **38-technical-blueprint.md** - 被引 20+ 次

### 引用链示例

```
07-product-vision.md
  ├─→ 01-product-overview.md
  ├─→ 06-roadmap.md
  ├─→ 20-architecture/38-technical-blueprint.md
  └─→ SOUL.md (终极引用)
```

---

## 📈 文档成熟度评估

| 文档类别 | 成熟度 | 更新频率 | 质量评分 |
|---------|--------|---------|---------|
| **Overview** | ✅ Production | 版本发布时 | 9.5/10 |
| **Architecture** | ✅ Production | 架构变更时 | 9.0/10 |
| **User Guides** | 🟡 Beta | 持续更新 | 8.5/10 |
| **Operations** | 🟡 Beta | 持续更新 | 8.0/10 |
| **API Reference** | 🟡 Beta | API 变更时 | 8.5/10 |

---

## 🎭 配合 Qoder 技能使用

### 推荐使用的工作流

```bash
# 理解新文档
→ ThinkPlanWorkflow
  思考：FirstPrinciples (本质是什么？)
  规划：ComprehensivePlan (如何应用？)

# 基于文档开发功能
→ FullCycleWorkflow
  感知：Read relevant docs
  思考：Council (多角度分析)
  规划：TaskDecomposition
  执行：Implementation
  验证：CodeVerification
  复盘：ProjectRetro
```

---

## ✅ 总结

### 文档体系优势

- ✅ **结构清晰**: 9 大分类，层次分明
- ✅ **覆盖全面**: 从哲学到实操，无所不包
- ✅ **自洽一致**: YAML frontmatter + D-Context 导航
- ✅ **可执行**: 大量代码示例，可直接运行
- ✅ **演进中**: Roadmap 清晰，M1-M4 有序推进

### 改进建议

- ⚠️ **部分文档待完善**: 如 Web Dashboard 文档（等实现后补充）
- ⚠️ **示例代码需同步更新**: 随 M1-M4 进展更新
- ⚠️ **中文翻译**: 部分文档仍为英文，需汉化

### 下一步行动

1. ✅ 已完整阅读核心文档
2. 🎯 选择 1-2 个 M4 工作项参与贡献
3. 🎯 基于文档实现一个小型 Organ
4. 🎯 编写使用心得，反哺文档生态

---

**阅读完成时间**: 2026-03-13  
**阅读文档数**: 53+  
**总阅读量**: ~910KB  
**分析师**: Qoder AI 🚀
