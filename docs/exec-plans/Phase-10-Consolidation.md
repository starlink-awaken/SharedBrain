---
Type: Document
Status: ACTIVE
Layer: L1
Authority: nucleus/Z-Core/L1-Intent/
Owner: '@Prime'
Created: 2026-03-08
Version: 1.0.0
Phase: 10
Summary: 整合阶段 — 从功能完整到流程闭环，串联已有组件建立端对端业务流程
Tags:
  - phase-10
  - consolidation
  - integration
  - product-committee
---

# Phase 10 执行计划：整合阶段（Consolidation）

> *"我们已经拥有一台功能完备的引擎，但司机不知道如何开动它。Phase 10 的核心任务是接线。"*  
> — @Prime, 产品委员会 2026-03-08

---

## 背景与定位

Phase 9 完成了重大架构重组（P9 Consolidation）：`conductor/`、`roles/`、`plugins/` 等目录归位，新增 `organs/D-Governance/` 治理域。

**系统现状（2026-03-08）**：
- 2862 个 Python 模块，10 个功能域，5258 个测试通过
- 7 层架构清晰，各层职责分明
- **最大问题**：大量优秀基础设施各自工作良好，但缺乏将它们串联为完整业务流程的协调层

**Phase 10 使命**：**从"功能完整"到"流程闭环"**

---

## 12 维度成熟度评估（产品委员会 2026-03-08）

| # | 维度 | 分数 | 已有基础 | 核心缺口 |
|---|------|------|---------|---------|
| 1 | 系统功能/架构 | 72 | 7层架构、10域、BOS-URI、BaseMembrane | 跨域BOS-URI实际覆盖率~20% |
| 2 | 突触发现/注册/执行 | 68 | SynapseRegistry+Router、5个适配器 | 动态健康检查、AgentCard标准化不足 |
| 3 | 规范/约束/治理/门禁 | 72 | RBAC、RuleEngine、DevilAuditGate、ArchitectureValidator | ArchitectureValidator 未接入 CI |
| 4 | 任务编排/调度/上下文 | 65 | Symphony状态机、TaskOrchestrator、TraceContext | TraceContext 实际使用率~5% |
| 5 | 立项/审议/提案流转 | 65 | CommitteeFactory、DeliberationItem、ADRRecord | ADR 完全内存存储（重启丢失） |
| 6 | 可观测/日志/监控 | 65 | SLODashboard、AlertManager、TraceContext | TD-015：SLO record() 无调用点 |
| 7 | 记忆/知识收割/检索 | 62 | HoloMemory+VectorGateway、FactGraph、NKS | 收割调度机制缺失 |
| 8 | 组织/角色/身份/经验 | 60 | RoleRegistry(10角色)、PossessionSession | 激活时知识自动注入链路不完整 |
| 9 | 通信/广播/邮箱/脉冲 | 58 | DomainBus(完整pub/sub)、MessageBroker(邮箱) | 事件溯源缺失、跨域订阅未接D-Governance |
| 10 | 调研/感知/思考/决策 | 55 | ThinkingPathLibrary(17模式)、Committee、4个Synapse | 感知→思考→决策管道缺协调层 |
| 11 | 愿景/目标/项目/激励 | 52 | CycleRunner+PhaseManager、EnergyLedger | EU奖惩未与任务完成自动关联 |
| 12 | 分化/进化/演化/逆转录 | 50 | AutonomousEvolver、MetaLearningEngine、MemRL | 演化结果版本管理缺失 |

**综合成熟度：62.2 / 100**

---

## Phase 10A 工作流（近期，基础连通）

### WS-SEC：修复 TD-014 安全漏洞

| 项目 | 详情 |
|------|------|
| 负责域 | `config/plugins/examples/calculator/` |
| 工作 | `eval()` → `ast.literal_eval` + 白名单运算符解析器 |
| 门禁 | Calculator 测试 100% 通过；无 `eval()` 调用 |
| 优先级 | **P0 — Phase 10A 第一周必须完成** |

### WS-GOV：ADR + 提案 SQLite 持久化

| 项目 | 详情 |
|------|------|
| 交付文件 | `organs/D-Governance/organs/adr_storage.py` |
| 功能 | SQLiteADRStorage: ADR创建/查询/状态流转（DRAFT→REVIEW→DECIDED→SUPERSEDED） |
| CLI | `bos committee adr list/show/create` |
| 门禁 | `bos committee adr list` 可查历史 ADR |

### WS-OBS：SLO 数据通道（修复 TD-015）

| 项目 | 详情 |
|------|------|
| 修改文件 | `nucleus/Z-Microkernel/organs/uri_router.py` |
| 工作 | 在 `route()` 中注入 `SLODashboard.record()` 调用（AOP 方式） |
| 新增文件 | `organs/D-Monitoring/slo_pipeline.py` — 5分钟快照写入 SQLite |
| 门禁 | `bos status` 显示真实 P95 延迟数据 |

### WS-CI：架构合规 CI 门禁

| 项目 | 详情 |
|------|------|
| 新增文件 | `bin/devtools/ci_gate.sh` |
| 工作 | Pre-commit hook 运行 `ArchitectureValidator.validate_all()` + `metadata_audit.py --strict` |
| 门禁 | 所有新 PR 通过 CI 架构检查 |

### WS-INT：集成测试扩充（修复 TD-012）

| 项目 | 详情 |
|------|------|
| 目标 | `tests/integration/domains/` 30+失败测试修复；集成测试总数 15 → 50+ |
| 工作 | 修复 async API 不匹配；每个新功能附带 integration test |
| 门禁 | `pytest tests/integration/ -q` 无失败 |

### WS-BOS：BOS-URI 使用率审计

| 项目 | 详情 |
|------|------|
| 新增文件 | `bin/devtools/bos_uri_auditor.py` |
| 功能 | 扫描直接跨域 import（`from organs.D_X import` 模式），生成迁移报告 |
| 目标 | BOS-URI 覆盖率从 ~20% 提升至 40%+ |

---

## Phase 10B 工作流（中期，流程闭环）

### WS-POSS：Possession 2.0

**交付**：`nucleus/Z-Microkernel/orchestrator/possession_orchestrator.py`

激活角色时自动执行（`bos possess --role <id>`）：
1. 加载 `config/roles/<role>.md` → 解析能力边界
2. 查询 `D-Memory` 角色历史记忆 → 注入上下文
3. 启动 EU 监控 (`D-Economy.EnergyLedger.start_session()`)
4. 向 `D-Execution.MessageBroker` 注册角色邮箱
5. 发布 `ROLE_ACTIVATED` 事件到 `DomainBus`
6. 返回完整 `PossessionSession`（含记忆切片 + EU 余额 + 邮箱 ID）

### WS-BRIDGE：感知-决策协调器

**交付**：`organs/D-Governance/organs/perception_decision_bridge.py`

```python
bridge = PerceptionDecisionBridge()
result = await bridge.process(
    intent="分析这个架构决策的风险",
    context={"files": [...]},
    thinking_mode=ThinkingMode.RED_TEAM
)
# result.decision, result.reasoning, result.adr_draft
```

自动链路：用户意图 → Synapse 感知 → ThinkingPathLibrary 路由 → Committee 审议 → `DeliberationResult` 输出

### WS-LOOP：项目管理端对端闭环

**交付**：`organs/D-Governance/organs/project_loop_orchestrator.py`

闭环流程：
```
bos conductor cycle --phase 10 --title "Consolidation"
  → WorkflowEngine.start()
  → PhaseManager.track_progress()
  → GateReview/DevilAuditGate.check()
  → CycleRunner.retrospective()
  → EnergyLedger.reward(role_id, nectar)
  → DomainBus.emit(PHASE_COMPLETE)
```

### WS-HARVEST：知识收割调度器

**交付**：`organs/D-Memory/organs/harvest_scheduler.py`

- 每 24 小时自动触发 NKS 代码提取 + KnowledgeDistiller
- 结果持久化到 `FactGraph`（D-Memory SQLite）
- 可配置 `harvest_schedule.yaml`

---

## Phase 10C 工作流（远期，自主演化）

| 工作流 | 交付物 | 成功标准 |
|--------|-------|---------|
| WS-ARENA | Arena 演化闭环端对端验证 | 一次完整 Arena→LLM补丁→Devil审计→热加载 |
| WS-RETRO | 逆转录管道（任务经验→Z-Spore原型） | 10次任务后自动生成新 archetype |
| WS-RL | RL优化器连接 EU 反馈闭环 | 策略成本随训练轮次下降可测量 |
| WS-MARKET | 角色/插件市场 v1 | `bos roles marketplace` 可浏览 |

---

## 里程碑

| ID | 名称 | Phase | 门禁条件 |
|----|------|-------|---------|
| M10-1 | 安全基线达标 | 10A | TD-014 修复；CI 门禁绑定；0 P0 安全漏洞 |
| M10-2 | 可观测性上线 | 10A | SLO 有真实数据；`bos status` 实时仪表盘 |
| M10-3 | 治理持久化 | 10A | ADR SQLite；集成测试 ≥ 50；BOS-URI ≥ 40% |
| M10-4 | Possession 2.0 | 10B | 角色激活完整生命周期；端对端测试通过 |
| M10-5 | 感知-决策管道 | 10B | PerceptionDecisionBridge 可用 |
| M10-6 | 项目管理闭环 | 10B | CycleRunner 端对端触发到 EU 奖励分配 |
| M10-7 | 演化引擎激活 | 10C | Arena 演化一次完整循环；MemRL 有反馈数据 |
| M10-8 | 系统自治度 ≥ 75 | 10C | 12维度成熟度 62 → 75；P0/P1 缺口全部关闭 |

---

## 技术债务偿还计划

| TD | 描述 | Phase 10 优先级 | 解决方案 |
|----|------|---------------|---------|
| TD-002 | 类型注解不完整 | P2 | 新增代码 100% 注解；存量逐步修复 |
| TD-003 | 集成测试不足（~15个）| P1 | WS-INT：目标 50+ |
| TD-004 | 错误消息非结构化 | P1 | 强制使用 `nucleus/interfaces/structured_errors.py` |
| TD-010 | PluginSandbox 内存限制未实现 | P2 | Phase 10B: `resource.setrlimit` 实现 |
| TD-012 | integration/domains/ 30+失败 | P1 | WS-INT 修复 |
| TD-013 | MCP /synapse/hello E2E 缺失 | P1 | WS-INT 补充测试 |
| TD-014 | Calculator `eval()` 安全漏洞 | **P0** | WS-SEC 第一周修复 |
| TD-015 | SLO 无 recording 调用 | P1 | WS-OBS 修复 |

---

## 委员会决议

| ID | 内容 | 投票 |
|----|------|------|
| D-001 | Phase 10 定位为"集成阶段"，禁止新增大型基础设施 | 全票 |
| D-002 | TD-014 为 P0，Phase 10A 第一周修复 | 全票 |
| D-003 | 每个新 PR 必须包含至少 1 个集成测试 | 全票 |
| D-004 | BOS-URI 覆盖率审计启动，目标 Phase 10A 达到 40%+ | 多数 |
| D-005 | Possession 2.0 是 Phase 10B 核心交付，不可延期 | 全票 |
| D-006 | ADR 持久化是治理基础，Phase 10A 必须完成 | 全票 |
| D-007 | Arena 演化闭环在 10C 验证，不强求 10A/B | 多数 |
| D-008 | ArchitectureValidator 接入 CI 作为 Phase 10A 门禁 | 全票 |

---

## 成功指标

| 指标 | 当前 | 10A 目标 | 10C 目标 |
|------|------|---------|---------|
| 综合成熟度 | 62.2 | 68 | 78 |
| 集成测试数量 | ~15 | 50+ | 100+ |
| SLO P95 每日记录数 | 0 | >100 | >1000 |
| BOS-URI 覆盖率 | ~20% | 40% | 70% |
| TraceContext 使用率 | ~5% | 50% | 80% |
| 技术债务数量 | 9 | 5 | ≤2 |
| P0 安全漏洞 | 1 | 0 | 0 |

---

*关联文档：`docs/20-architecture/39-phase10-architecture-spec.md` · `docs/10-strategy/14-committee-resolution.md` · `docs/exec-plans/tech-debt-tracker.md`*  
*下次评审：M10-3 (治理持久化) 完成后*
