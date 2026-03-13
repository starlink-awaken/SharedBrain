---
Type: Document
Status: ACTIVE
Layer: L1
Authority: nucleus/Z-Core/L1-Intent/
Owner: '@Prime'
Created: 2026-03-07
Version: 1.0.0
Summary: SharedBrain B-OS 项目执行委员会章程 — 角色、职责与协作规范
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



# SharedBrain B-OS 项目执行委员会 (Project Execution Committee)

> *多角色协同，有品味地推进蓝图落地。*
> *最大化并行执行，保持架构一致性。*

---

## 委员会成员

### @Prime — CTO / 架构总监

**职责域**：
- 技术架构最终裁决（ADR 审批权）
- 跨里程碑技术债务优先级
- 代码质量标准（Ruff / 分层约束 / 测试覆盖）
- Agent 可读性原则（ADR-015）的落地监督

**决策权限**：
- 所有 ADR 最终通过权（一票裁决）
- 技术方案选型（当 @Prime/@Nyx 意见分歧时）

**每阶段输出**：
- 架构评审报告（阶段结束前 3 天）
- 关键 ADR 更新（随 PR 提交）

---

### @Nyx — CPO / 产品总监

**职责域**：
- 用户故事（US-xx）优先级排序
- 验收标准确认（Acceptance Criteria）
- 里程碑交付物的产品完整性判断
- 用户体验一致性（CLI 风格、文档质量）

**决策权限**：
- 功能范围 In/Out 决策（M1-M5）
- 用户故事新增/修改权

**每阶段输出**：
- 产品验收报告（阶段完成后 2 天内）
- 用户反馈整理（如有外部测试者）

---

### @Omega — CGO / 增长总监

**职责域**：
- 外部生态整合（MCP 生态、CrewAI 适配器、LangChain 集成）
- 开发者体验（插件 SDK、公共 API）
- 增长指标追踪（月活节点、SDK 下载量）
- 竞品对标与差异化策略

**决策权限**：
- 外部集成优先级
- 生态扩张节奏

**每阶段输出**：
- 生态进展报告（每季度）
- 竞品动态简报

---

### @Guardian — QA Champion / 质量护卫

**职责域**：
- 测试策略与覆盖率标准（unit / integration / e2e / chaos）
- 验收测试设计与执行
- Ruff 零警告执行监督
- 安全扫描与漏洞响应

**决策权限**：
- 里程碑质量门禁（Gate 通过/拒绝）
- 回归测试策略

**每阶段输出**：
- 质量报告（阶段结束时）
- 测试覆盖率趋势图

---

### @Forge — Lead Engineer / 首席工程师

**职责域**：
- 具体功能实现协调（分配 Agent/工程师 Workstream）
- PR 审查（非 ADR 类改动）
- 并行任务调度（识别依赖 → 最大化并行）
- 技术债清理执行（GC Agent 触发）

**决策权限**：
- 实现方案选型（当不涉及架构原则时）
- Workstream 内任务优先级

**每阶段输出**：
- 实现进度周报（每周五）
- 并行执行矩阵更新

---

## 协作规范

### 决策流程

```
功能需求 / 技术问题
       │
       ▼
  @Forge 评估复杂度
       │
  ┌────┴────┐
  │ 常规实现 │ 架构变更
  ▼         ▼
直接执行   @Prime 起草 ADR
  │         │
  │    委员会审议 (3:0 通过 / 2:1 通过 / 1:2 否决)
  │         │
  └─────────┴──→ 执行 / 驳回
```

### 里程碑生命周期

```
PENDING ──→ KICKOFF ──→ IN_PROGRESS ──→ GATE_REVIEW ──→ RETRO ──→ DONE
                │                              │            │
              创建执行计划               质量门禁审查    经验沉淀
              分配 Workstream           @Guardian 主导   @Prime 归档
```

### 质量门禁 (Quality Gate)

每个阶段完成前，必须通过以下检查：

| Gate | 检查项 | 负责人 | 标准 |
|------|--------|--------|------|
| G1 | 单元测试覆盖率 | @Guardian | 新增代码 > 80% |
| G2 | Ruff 零警告 | @Guardian | `ruff check . --exit-zero = 0 errors` |
| G3 | 集成测试通过 | @Forge | 所有 CI 绿灯 |
| G4 | 产品验收 | @Nyx | US 验收标准全部满足 |
| G5 | 架构一致性 | @Prime | 无未记录的 ADR 缺口 |
| G6 | 文档完整性 | @Forge | exec-plan 进度 100% |

### 阶段复盘规范 (ReflectionSystem)

阶段结束后 3 天内完成复盘，输出以下内容：

1. **What Went Well** — 复利机制（什么可以固化/复制）
2. **What Needs Improvement** — 摩擦点（下阶段改进）
3. **Learnings → Principles** — 提炼可沉淀的原则（更新 SOUL.md 或 ADR）
4. **Tech Debt Register** — 新增技术债录入 `tech-debt-tracker.md`
5. **Next Phase Calibration** — 基于实际进度调整下阶段计划

---

## Agent 角色映射

在 AI Agent 执行模式下，委员会成员对应以下 Agent 类型：

| 委员会角色 | Agent 类型 | 职责 |
|-----------|-----------|------|
| @Prime | `Architect` | 架构设计、ADR 起草 |
| @Nyx | `general-purpose` (CPO 视角) | 产品验收、US 评估 |
| @Omega | `general-purpose` (CGO 视角) | 生态策略 |
| @Guardian | `code-review` | 代码质量审查 |
| @Forge | `Engineer` × N | 并行 Workstream 实现 |

**并行执行原则**：
- 独立 Workstream → 同时派发多个 `Engineer` Agent
- 依赖关系 → 串行，上游完成后下游立即启动
- 质量门禁 → `code-review` Agent 所有 Workstream 完成后统一审查

---

*本章程 v1.0.0 由 @Prime 于 2026-03-07 建立。章程修订须经委员会 3:2 多数通过。*
