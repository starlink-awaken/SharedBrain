---
Type: Unknown
Status: ACTIVE
Version: 1.0.0
Owner: '@Unassigned'
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Phase: 1
Milestones: M1, M2, M3
Reviewers: '@Prime, @Nyx, @Guardian'
Created: 2026-03-07
Summary: Phase 1 基础设施三位一体 — 生产就绪 + LLM智能集成 + 可观测性升级 (2026 Q2)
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



# Phase 1: 基础设施三位一体 (Foundation Trinity)

> **时间窗口**: 2026-04-01 → 2026-06-30 (Q2)
> **北极星指标**: *「B-OS 可以被真实用户在生产环境中稳定运行，并通过自然语言驱动」*
> **Epoch 目标**: Beta → 生产就绪
## 委员会分工

| 角色 | M1 职责 | M2 职责 | M3 职责 |
|------|---------|---------|---------|
| @Prime (CTO) | Dockerfile 架构审查、ADR-015 MCP工具实现监督 | LLMProviderRegistry ADR-012 落地 | Prometheus 指标体系设计 |
| @Nyx (CPO) | 部署文档 UX 评审 | `bos ask` 命令 UX 设计 | Dashboard 信息架构 |
| @Omega (CGO) | Docker Hub 发布策略 | Ollama 社区集成 | 外部监控工具兼容性 |
| @Guardian (QA) | 容器化集成测试设计 | LLM Fallback 测试 | 告警噪音控制 |
| @Forge (Lead) | Workstream A/B/C/D 协调 | Workstream E/F 协调 | Workstream G/H 协调 |
## 任务分解 — M2: LLM 智能集成

> **启动条件**: M1 Gate Review 通过后立即启动

### Workstream E: LLM 核心能力 (M1完成后启动)

| # | 任务 | 路径 | 优先级 | 验收标准 |
|---|------|------|--------|---------|
| E1 | LLMProviderRegistry (ADR-012) | `organs/D-Execution/llm_registry.py` | P0 | 支持 Ollama/OpenAI/Anthropic/Google 四提供商 |
| E2 | IntentClassifier LLM 增强路径 | `nucleus/Z-Microkernel/` | P0 | COMPLEX任务通过LLM分类，准确率>92% |
| E3 | 自然语言→BOS-URI 转换器 | `organs/D-Gateway/` | P0 | `bos ask "..."` 正确路由 |
| E4 | `bos ask` CLI 命令 | `bin/bos_cli/ask.py` | P0 | 10个典型用例通过e2e测试 |
| E5 | LLM Fallback 机制 (US-29) | `organs/D-Execution/` | P0 | LLM失败时回退规则引擎 |
| E6 | max_iterations 安全约束 (ADR-015) | `nucleus/interfaces/worker_context.py` | P0 | 超限触发Fallback，写审计日志 |

**Agent**: @Forge-E (Engineer)

### Workstream F: LLM 增强功能 (M1完成后启动，可与E并行)

| # | 任务 | 路径 | 优先级 | 验收标准 |
|---|------|------|--------|---------|
| F1 | Worker结果智能摘要 | `organs/D-Execution/` | P1 | LLM对多Worker结果结构化摘要 |
| F2 | 意图分类缓存层 | `nucleus/Z-Microkernel/` | P1 | 相似意图复用，TTL=1h |
| F3 | Prompt模板版本化系统 | `nucleus/Z-Spore/dna/` | P1 | 模板版本化，支持A/B对比 |
| F4 | EU成本追踪(LLM调用) | `organs/D-Economy/` | P1 | LLM调用成本通过EU账本追踪 |
| F5 | LLM集成测试套件 | `tests/integration/test_llm.py` | P0 | 覆盖Ollama/OpenAI双后端 |
| F6 | OODA循环显式化 (M2.15) | `organs/D-Execution/engine/` | P1 | 四阶段审计日志，MCP可查 |

**Agent**: @Forge-F (Engineer)
## 并行执行矩阵

```
        Week 1    Week 2    Week 3    Week 4    Week 5    Week 6
WS-A   [██████]
WS-B   [██████]
WS-C   [██████]
WS-D   [██████]
          │  M1 Gate Review
          ▼
WS-E             [████████████████]
WS-F             [████████████████]
WS-G             [████████████]
WS-H             [████████████]
                              │  Phase 1 Gate Review
                              ▼
                           RETRO ────→ Phase 2 KICKOFF
```

**最大并行度**: 4 Workstreams (M1阶段) / 4 Workstreams (M2+M3阶段)
**关键路径**: WS-A → M1 Gate → WS-E → Phase 1 Gate
## 决策日志

| 日期 | 决策 | 决策人 | 理由 |
|------|------|--------|------|
| 2026-03-07 | M2+M3并行启动（M1完成后）| @Prime | 最大化时间效率，M3不依赖M2 |
| 2026-03-07 | M1.14结构化日志列为P0 | @Prime | ADR-015 Agent可读性依赖结构化日志 |
| 2026-03-07 | WS-A/B/C/D完全并行 | @Forge | 四个Workstream无任何依赖关系 |
| 2026-03-07 | LLM纯httpx实现 (零SDK) | @Prime | 避免沉重依赖，raw HTTP更易Agent理解 |
| 2026-03-07 | Phase 1 Gate通过，TD-006/007登记 | @Guardian | 预存缺陷不阻塞，但需Phase2 W1修复 |
## 阶段复盘 (Phase Retrospective)

**完成时间**: 2026-03-07
**总测试数**: 4231 passed (+143 from Phase 1)
**新代码行**: ~3500 lines (8 WS × avg ~440 lines)
**Gate Review 结论**: ✅ PASSED，3 预存缺陷未新增

### What Went Well

1. **4+4 完全并行执行** — M1 的 A/B/C/D 和 M2+M3 的 E/F/G/H 均全并行，无串行等待
2. **零 SDK 依赖** — LLMProviderRegistry 纯 httpx 实现，避免引入沉重的 openai/anthropic SDK
3. **ADR-015 落地彻底** — MCP 新增 3 个监控工具（get_swarm_health/get_system_resources/get_metrics_snapshot）
4. **结构化日志复用** — M1.14 的 BOSJsonFormatter 被 M3 直接复用，设计前置正确
5. **Agent 自律性高** — 每个 WS Agent 独立运行 ruff --fix + pytest，无需人工干预

### What Needs Improvement

1. **result_aggregator.py 旧 bug** — `test_filters_by_task_id` 预存失败：报告未包含 worker 原始 output 字段（TD-006 登记）
2. **Z-Microkernel 符号链接** — E902 io-error 11 处（预存），影响 ruff 报告整洁度
3. **bos ask 端点依赖** — NLRouter 路由目标 (`/economy/balance`, `/logs/recent`) 尚未在 daemon 实现完整

### Learnings → Principles

1. **"地图优于手册"** — AGENTS.md 保持导航职责，深层知识放 docs/，Agent 按需展开
2. **约束先于实现** — 先建 ruff/lint 规则、先建 max_iterations 边界，再扩功能
3. **测试即文档** — 52+44+17+30=143 新测试是最好的行为规格说明书
4. **并行需要清晰边界** — WS-E 与 WS-F 无交叉，并行无冲突；有依赖时必须串行

### Tech Debt 新增项

- **TD-006**: `result_aggregator.py` markdown 报告未包含 worker 原始 output → `test_filters_by_task_id` 失败
- **TD-007**: `/economy/balance`, `/logs/recent`, `/tasks/submit` 等 `bos ask` 目标端点尚未在 daemon 实现

### Phase 2 校准建议

- M4 P2P Federation 可提前启动 WS-I (Synapse Link 握手协议)
- AlertManager 需接入 daemon 心跳循环才能触发 Webhook（Phase 2 优先）
- TD-006 建议在 Phase 2 Week 1 内修复（影响用户体验）

---

*本计划由 @Forge 执行，@Prime 架构监督，@Guardian 质量把关。
更新频率：每个 Workstream 完成时更新进度追踪表。*
