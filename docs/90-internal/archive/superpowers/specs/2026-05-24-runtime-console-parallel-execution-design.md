---
Type: LeafNavigator
Status: DRAFT
Version: 1.0.0
Owner: '@Copilot'
Created: 2026-05-24
Updated: '2026-05-24'
Layer: L1
Domain: product-strategy
Summary: Parallel execution design for the next Runtime Console Productization lanes after capability map, verbs taxonomy, and operator journey SSOTs.
---

# Runtime Console Parallel Execution Design

## 🗺️ 位置与职责

本文件定义 SharedBrain `Runtime Console Productization for Ecosystem Control Plane` 的下一轮并行执行设计。它不直接实现功能，而是把你列出的 5 项工作拆成可以并行推进、又不会互相踩模型边界的执行程序。

## 📁 路由表

- 当前 active program：`docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`
- capability map SSOT：`docs/99-internal/05-wip/active/20260524-ecosystem-capability-map.yaml`
- control-plane verbs taxonomy：`docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-verbs.yaml`
- unified operator journey：`docs/99-internal/05-wip/active/20260524-ecosystem-operator-journey.yaml`
- ecosystem control-plane model：`docs/20-architecture/43-ecosystem-control-plane-model.md`

## ✍️ 操作规范

- 不把 5 项剩余工作硬塞进一个单一 implementation plan。
- 先定义哪些 lane 可以并行，哪些 lane 必须串行依赖。
- 任何 surface 工作必须消费已经冻结的 SSOT，而不是重新发明 integration / verb / journey language。
- gate expansion 必须放在 contract 基本冻结之后，而不是提前把模糊模型写死进 CI。

## 🔗 依赖关系

- 依赖 `docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`
- 依赖 capability map / verbs taxonomy / operator journey 三个已冻结 SSOT
- 被后续各 lane 的 implementation planning 与 parallel execution 使用

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/90-internal/archive/superpowers/specs/2026-05-24-runtime-console-parallel-execution-design.md
```

## 📚 文档位置

- 主 program：`docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`
- product model：`docs/20-architecture/43-ecosystem-control-plane-model.md`
- 已完成 SSOT：capability map / verbs taxonomy / operator journey

## 🔄 如何更新本文件

- 当剩余 lane 列表、并行关系、或 phase sequencing 变化时更新
- 当其中某条 lane 被单独拆成更大的子项目时更新
- 修改后运行 `context_compiler --validate`

## 1. Problem statement

在 capability map、control-plane verbs taxonomy、unified operator journey 已经落地之后，当前剩余的工作是：

1. Unified integration model
2. Runtime Console discovery surface
3. CLI / MCP help convergence
4. Guided operator flows
5. Gate expansion

这些工作不能再用“一个 spec + 一个 implementation plan”粗暴覆盖。原因是它们跨越了：

- model/contract 层
- read-model / discovery surface 层
- CLI / MCP help surface 层
- guided workflow 层
- governance / CI gate 层

如果继续把这些工作当成一个单体项目来做，最可能发生的问题是：

1. discovery surface 抢先发明 integration model
2. CLI / MCP help 各自解释一套 verb / journey
3. guided flows 写出另一条“更顺手”的操作顺序
4. gate expansion 提前把未冻结语义钉死进 tests/workflows

## 2. Scope assessment and decomposition

这 5 项工作应被拆成 **3 个子项目 + 2 个横切 lane**，而不是一个单体项目：

### Subproject A — Integration Model Core

包含：

- Unified integration model

职责：

- 定义 SharedBrain 如何描述外部 ecosystem capability 的接入形态、trust posture、runtime ownership boundary、read/write path 和 fallback rule

为什么它必须先行：

- discovery surface、CLI/MCP help、guided flows 都需要一个比 capability map 更细的 integration truth

### Subproject B — Discovery and Surface Convergence

包含：

- Runtime Console discovery surface
- CLI / MCP help convergence

职责：

- 把 capability map + verbs taxonomy + integration model 映射成一个 operator-facing read model
- 让 CLI / MCP help 使用同一套 discovery language

为什么这两项要放在一起：

- 两者都属于“surface-facing explanation layer”
- 它们共享同一份 discovery/read-model truth

### Subproject C — Guided Operator Flows

包含：

- Guided operator flows

职责：

- 把 unified operator journey 变成可执行的 guided chain / hints / handoff surface

为什么它晚于 B：

- guided flows 需要依赖 discovery surface 和 help convergence 已经统一术语与入口

### Cross-cutting lane X — Gate expansion

职责：

- 把 integration model、discovery/read-model、guided flows 的 contract 收进 docs/tests/workflow guard

为什么它是横切 lane：

- 它不应该先于 model/surface 实体存在
- 但也不能拖到最后完全失去约束力

## 3. Approaches considered

### Approach A — Layered parallel program **(recommended)**

顺序：

1. 先做 Subproject A
2. 再并行做 Subproject B 的两个 surface lanes
3. 然后做 Subproject C
4. gate expansion 贯穿其后半程，分两次落地

**优点**

- 依赖关系清晰
- 可以并行，但不让 surface 先于 truth
- 最符合前面三轮 SSOT-first 的节奏

**缺点**

- 需要更多明确的 lane 边界

### Approach B — Surface-first acceleration

先做 Runtime Console discovery surface 和 CLI/MCP help convergence，再倒推 integration model。

**优点**

- 更快看到“用户可见”结果

**缺点**

- 高概率把 discovery/read-model 直接写成第二套 truth
- 后面 integration model 会变成补文档而不是系统真相

### Approach C — Gate-first hardening

先把 gate expansion 做掉，再逼迫 model/surface 收敛。

**优点**

- 很快增加约束

**缺点**

- 容易把尚未定稿的模型提前写死
- 低质量 gate 会制造噪音，而不是收敛

## 4. Chosen design

选择 **Approach A — Layered parallel program**。

原因：

1. 我们前面已经连续建立了 capability map、verbs taxonomy、operator journey 三层 SSOT。
2. 下一步最合理的动作是继续补上 **integration model**，而不是跳去 surface。
3. 一旦 integration model 冻结，discovery surface 与 help convergence 就可以真正并行。
4. guided flows 必须建立在 discovery + help 已经统一之后，否则会把早期 surface 假设固化成主流程。

## 5. Parallel execution program

### Phase 1 — Truth expansion

**Single lane**

- Lane A1: Unified integration model

Deliverables:

- machine-readable integration model SSOT
- architecture companion
- focused tests
- active / architecture router wiring

Exit condition:

- future surfaces no longer need to guess how a capability is integrated

### Phase 2 — Surface convergence

**Parallel lanes**

- Lane B1: Runtime Console discovery surface
- Lane B2: CLI / MCP help convergence

Shared input:

- capability map SSOT
- verbs taxonomy
- operator journey
- integration model

Shared rule:

- both lanes consume the same discovery/read-model truth

Exit condition:

- discovery language is consistent across runtime-console-oriented surface and CLI/MCP help surface

### Phase 3 — Guided execution

**Single lane**

- Lane C1: Guided operator flows

Shared input:

- operator journey
- discovery surface
- help convergence outputs

Exit condition:

- operators can move through discover → route → observe → govern/approve → inspect with explicit guided handoff surfaces

### Phase 4 — Guardrail closure

**Cross-cutting lane**

- Lane X1: Gate expansion

Apply in two passes:

1. after Phase 1, add model-level guards
2. after Phase 2/3, add surface/journey-level guards

Exit condition:

- docs/tests/workflows prevent the newly converged truth from drifting again

## 6. Component boundaries

### Integration model

唯一职责：定义 capability 如何接入 SharedBrain control plane。

### Discovery/read-model layer

唯一职责：把 capability/integration/verb/journey truth 投影成 operator-facing discovery surface。

### Help convergence layer

唯一职责：让 CLI / MCP help 使用统一 discovery language，而不是复制实现。

### Guided flows layer

唯一职责：把 operator journey 变成 guided handoff chain。

### Gate layer

唯一职责：防止上述四层 truth 再次漂移。

## 7. Dependency graph

```text
Integration Model
    ↓
Discovery Surface ───┐
                     ├─> Guided Operator Flows
CLI/MCP Help ────────┘
    ↓
Gate Expansion (pass 2)
```

补充规则：

- Gate Expansion pass 1 依赖 Integration Model
- Guided Operator Flows 不直接依赖 capability map 原文档，而依赖 discovery/help 已经统一后的 surface contract

## 8. Risks and guardrails

### Risk: integration model 和 capability map 重复

**Guardrail:** capability map 继续回答“什么能力存在”；integration model 只回答“如何接入与交互”。

### Risk: discovery surface 成为第二套真相

**Guardrail:** discovery surface 只能消费 machine-readable SSOT，不得反向定义 capability / integration / verb semantics。

### Risk: CLI / MCP help 再次分叉

**Guardrail:** help convergence 必须共享 discovery/read-model projection，而不是各写一套 prose。

### Risk: guided flows 绑死到当前 UI 形态

**Guardrail:** guided flows 绑定的是 stage/handoff semantics，不绑定某个具体 UI 实现。

### Risk: gate expansion 过早或过晚

**Guardrail:** 分两次做 gate expansion，而不是一次性全开或最后补票。

## 9. Success criteria

这轮并行执行设计成功的标志是：

1. 剩余 5 项工作被拆成清晰的并行程序，而不是单体 backlog
2. 每条 lane 都知道自己消费哪个上游 SSOT
3. discovery/help/guided/gates 不再有权重新定义 control-plane truth
4. 后续 implementation planning 可以按 lane 分开写，而不是继续膨胀成一份超大 plan

## 10. Recommended next step

下一步不是同时实现这 5 项，而是：

1. 先为 **Integration Model Core** 写专门 spec / implementation plan
2. 再并行起草 **Discovery Surface** 与 **CLI/MCP Help Convergence** 的设计
3. 把 **Guided Operator Flows** 和 **Gate Expansion** 作为后继 lane 接上
