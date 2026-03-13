---
Type: Document
Status: ARCHIVED
Layer: L1
Authority: nucleus/Z-Core/L1-Intent/
Owner: '@Prime'
Created: 2026-03-08
Version: 1.0.0
Phase: 7
Summary: 流程固化 — 将产品委员会+执行委员会协同机制内化进 B-OS 架构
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



# Phase 7 复盘：流程固化与元编排引擎

> *将人工流程变成可执行代码，让 B-OS 能自己运行我们刚才做的一切。*

---

## 交付摘要

| 工作流 | Agent | 核心交付 | 测试 | SHA |
|--------|-------|---------|------|-----|
| WS-A | agent-128 | `nucleus/governance/committee.py` — CommitteeFactory + 13 RoleType + 7 domain presets | 52 | 95b130a2 |
| WS-α | agent-129 | `conductor/committee.py` + `phase_plan.py` + `cycle_runner.py` | 48 | 9c992eae |
| WS-B | agent-130 | `nucleus/workflow/workflow_engine.py` + `phase_manager.py` | 47 | 9c992eae |
| WS-β | agent-131 | `conductor/execution_strategy.py` — 6策略 + StrategySelector | 52 | 4c835a68 |
| WS-C | agent-132 | `nucleus/governance/execution_strategy.py` + `thinking_paths.py` | 51 | b93ae48e |
| WS-D | agent-133 | `nucleus/governance/collab_protocol.py` + `bos committee`/`bos workflow` CLI | 40 | f6a01d98 |
| WS-γ | agent-134 | `conductor/thinking_paths.py` + `conductor/collaboration_protocol.py` + `docs/protocols/` | 60 | 4e43ea8e |
| WS-δ | agent-135 | `roles/` ×6 新角色 + `tests/integration/test_conductor_pipeline.py` | 45 | b270bd5c |
| fix | Copilot | singleton 污染修复 | — | 3d1b87f4 |

**总计：395 new tests | ruff 0 errors | 8/8 WS 完成**

---

## Gate Review 结果

| 检查项 | 结果 |
|--------|------|
| Phase 7 新增测试全绿 | ✅ 395/395 passed |
| ruff errors (Phase 7 代码) | ✅ 0 errors |
| conductor/ 可 import | ✅ 35 个符号导出 |
| ThinkingPathLibrary 7 paths | ✅ |
| bos committee / bos workflow CLI | ✅ |
| 历史遗留失败未新增 | ✅ (12 个失败均为历史遗留) |

---

## 新增架构组件

### conductor/ — 元编排引擎
```
conductor/
├── __init__.py            # 35 符号统一导出
├── committee.py           # CommitteeFactory (product/execution/advisory/full 模板)
├── phase_plan.py          # PhasePlan + WorkstreamSpec + GateCriteria (DAG 依赖解析)
├── cycle_runner.py        # CycleRunner (plan→dispatch→gate→retro→archive)
├── execution_strategy.py  # 6 策略 + StrategySelector (score-based 推荐)
├── thinking_paths.py      # 7 思考路径 + ThinkingPathLibrary
└── collaboration_protocol.py  # 5 协作协议
```

### nucleus/governance/ — 治理包
```
nucleus/governance/
├── committee.py           # 13 RoleType + CommitteeFactory (7 domains)
├── execution_strategy.py  # priority-ladder 策略选择器
├── thinking_paths.py      # ThinkingPathLibrary.recommend(problem_type)
└── collab_protocol.py     # GateReviewProtocol + RetrospectiveProtocol + ADRRecord
```

### nucleus/workflow/ — 工作流引擎
```
nucleus/workflow/
├── workflow_engine.py     # WorkflowEngine + PhaseContext (context manager)
└── phase_manager.py       # PhaseManager + build_from_history()
```

### roles/ — 角色目录（新增6个）
- security_engineer, devops_lead, ui_designer, domain_expert, scrum_master, data_scientist

### docs/protocols/ — 协作规范文档
- README.md, gate-review-protocol.md, retro-protocol.md

---

## 执行策略全景（6种）

| 策略 | 最适场景 | 我们用过吗 |
|------|---------|-----------|
| ParallelWorkstream | 无依赖、独立工作流（默认） | ✅ Phase 1-7 全程 |
| Waterfall | 严格顺序依赖 | — |
| AgileSprint | 大 backlog、持续交付 | — |
| Swarm | 开放探索、发散研究 | — |
| DebateCouncil | 高风险决策、对抗性审查 | — |
| HarnessEvaluation | 多方案竞争评估 | — |

---

## 思考路径全景（7条）

| 路径 | 最适场景 |
|------|---------|
| First Principles | 架构决策、全新设计 |
| Adversarial Review | 方案验证、安全审查 |
| Constraint First | 技术规划、容量规划 |
| Multi-Perspective | 委员会决策、利益相关方对齐 |
| Scientific Validation | A/B 决策、性能声明 |
| Retrospective Extraction | 阶段复盘、经验沉淀 |
| Creative Divergence | 头脑风暴、功能创意 |

---

## ✅ 什么进展顺利

- **8 个并行 Agent 零冲突落地**：独立 WS 分层设计避免了 git 冲突
- **stdlib-only 约束严格执行**：所有新模块零外部依赖
- **双层架构（conductor + nucleus/governance）自然互补**：conductor 是执行引擎，governance 是治理语义层
- **CommitteeFactory 模板机制**：4 行代码即可动态生成委员会
- **395 new tests 全绿**：TDD 思维贯穿始终
- **singleton 污染快速定位修复**：从发现到修复 < 2 分钟

## ❌ 什么值得改进

- **两个层都有 ExecutionStrategy / ThinkingPaths**：conductor/ 和 nucleus/governance/ 存在部分重复，未来需要明确分工边界
- **singleton 没有 reset 机制**：ThinkingPathLibrary 缺少 `reset_to_defaults()` 方法，测试需要手动 save/restore
- **CycleRunner 的 gate_review() 依赖真实 subprocess**：单元测试需要 mock，略不便

## 🤔 什么令人意外

- **agent-130 和 129 的 commit 合并**：两个 agent 写入了相同提交，parallel workstream 的竞争条件，但内容都存在了
- **roles/ 使用 `.md` 而非 `.yaml`**：agent-135 先调研发现后才创建正确格式，说明 survey-first 策略有效

---

## 📖 提炼原则

1. **先 survey 再创建**：在并行 agent 开始之前，先读取现有结构，避免格式错误
2. **singleton 需要 reset 接口**：凡是类级别的可变注册表，必须提供 `reset_to_defaults()` 或 `with_saved_state()` 上下文管理器
3. **双层分工需要边界文档**：conductor（元编排）vs nucleus/governance（治理语义）需要在 README 中明确
4. **6 策略 + 7 路径 = 42 种组合**：下一周期应以真实场景驱动选择，而非全覆盖实现
5. **395 tests in 0.23s**：纯 stdlib + dataclass 架构带来极快的测试速度，是正确方向

---

## 下一周期方向

- [ ] `CommitteeFactory.from_role_registry()` — 从 roles/ 目录动态生成委员会
- [ ] `CycleRunner` + `StrategySelector` 集成 — 根据 phase 特征自动选择策略
- [ ] ThinkingPathLibrary + committee deliberation 集成 — 委员会使用思考路径作为议事框架
- [ ] `conductor/retrospective.py` — 自动将 retro 原则写入 AGENTS.md
- [ ] 实战验证 3 种非 Parallel 策略（Waterfall/DebateCouncil/Swarm）
