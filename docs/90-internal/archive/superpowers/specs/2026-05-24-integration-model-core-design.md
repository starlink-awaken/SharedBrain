---
Type: LeafNavigator
Status: DRAFT
Version: 1.0.0
Owner: '@Copilot'
Created: 2026-05-24
Updated: '2026-05-24'
Layer: L1
Domain: product-strategy
Summary: Design for the Integration Model Core subproject that will define how ecosystem capabilities are integrated into the SharedBrain control plane.
---

# Integration Model Core Design

## 🗺️ 位置与职责

本文件定义 `Runtime Console Parallel Execution Design` 中的第一个子项目：**Integration Model Core**。它回答的是“一个 capability 如何被 SharedBrain control plane 接入、治理、回退和观察”，而不是 capability 本身是什么，也不是 operator 具体走哪条 journey。

## 📁 路由表

- 执行程序总设计：`docs/90-internal/archive/superpowers/specs/2026-05-24-runtime-console-parallel-execution-design.md`
- 当前 active program：`docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`
- capability map SSOT：`docs/99-internal/05-wip/active/20260524-ecosystem-capability-map.yaml`
- control-plane verbs taxonomy：`docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-verbs.yaml`
- unified operator journey：`docs/99-internal/05-wip/active/20260524-ecosystem-operator-journey.yaml`

## ✍️ 操作规范

- integration model 回答“如何接入”，不重复 capability map 的“是什么”。
- integration model 必须先于 discovery/help/guided flows surface 落地。
- 每个 integration entry 都必须明确 read path、write path、fallback posture 和 governance implication。
- 不能把 surface 暴露误写成 SharedBrain ownership。

## 🔗 依赖关系

- 依赖 capability map / verbs taxonomy / operator journey 三个已冻结 SSOT
- 被 Runtime Console discovery surface、CLI / MCP help convergence、guided operator flows、gate expansion 消费

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/90-internal/archive/superpowers/specs/2026-05-24-integration-model-core-design.md
```

## 📚 文档位置

- 执行程序总设计：`docs/90-internal/archive/superpowers/specs/2026-05-24-runtime-console-parallel-execution-design.md`
- ecosystem capability map companion：`docs/20-architecture/44-ecosystem-capability-map.md`
- control-plane verbs taxonomy companion：`docs/20-architecture/45-control-plane-verbs-taxonomy.md`
- operator journey model：`docs/20-architecture/46-operator-journey-model.md`

## 🔄 如何更新本文件

- 当 integration model schema、fallback posture 或 trust boundary 变化时更新
- 当 discovery/help/guided flows 对 integration truth 提出新的 contract 需求时更新
- 修改后运行 `context_compiler --validate`

## 1. Problem statement

SharedBrain 已经有了：

1. capability map：回答 ecosystem 里“有哪些能力”
2. verbs taxonomy：回答 operator 在做什么动作
3. operator journey：回答这些动作按什么阶段顺序发生

但还没有一层统一回答：

1. 这个 capability 是通过 native、service adapter、MCP、CLI tool，还是其他方式接入？
2. 它的 canonical read path 和 write path 是什么？
3. 当接入失败时，是 fail-close、bounded degrade，还是 read-only fallback？
4. SharedBrain 对它承担的是 native runtime ownership、governed external control、还是只是 operator-visible surface？
5. 哪些 integration path 需要 approval / governance evidence？

如果没有这层 integration model，后续 discovery surface、CLI/MCP help、guided flows 会不可避免地各自回答这些问题，最终再次形成多套真相。

## 2. Scope

### In scope

- machine-readable integration model SSOT
- integration model architecture companion
- integration classes / trust boundary / fallback posture / evidence posture 定义
- focused tests 与基础 gate wiring

### Out of scope

- Runtime Console discovery UI
- CLI / MCP help 文案重写
- guided operator flow UI / UX
- 实际 daemon/API discovery endpoint

## 3. Approaches considered

### Approach A — Capability-map extension only

直接把 integration fields 塞进 capability map registry。

**优点**
- 文件更少

**缺点**
- 把 “what exists” 和 “how it integrates” 混成一个模型
- 后续 schema 很快膨胀

### Approach B — Dedicated Integration Model Core **(recommended)**

新增单独的 machine-readable integration model registry，并配 architecture companion。

**优点**

- 边界清晰
- 可以被 discovery/help/guided/gates 统一消费
- 不污染 capability map 的职责

**缺点**

- 多一个 SSOT 资产

### Approach C — Surface-first implied model

先做 discovery/help/guided surfaces，再从它们反推出 integration model。

**优点**

- 更快看到 surface 成果

**缺点**

- model 失去独立性
- 很难防止 surface 反向定义 truth

## 4. Design decision

选择 **Approach B — Dedicated Integration Model Core**。

原因：

1. capability map / verbs / journey 已经分别承担不同职责，再把 integration 继续混进去只会让职责重新模糊。
2. discovery/help/guided/gates 四个后继 lane 都需要 integration truth，但不应该拥有它。
3. integration model 是 surface 之前最缺失的一层系统契约。

## 5. Proposed artifacts

### 5.1 Machine-readable SSOT

建议路径：

`docs/99-internal/05-wip/active/20260524-ecosystem-integration-model.yaml`

### 5.2 Architecture companion

建议路径：

`docs/20-architecture/47-ecosystem-integration-model.md`

### 5.3 Focused tests

建议路径：

`tests/unit/test_ecosystem_integration_model.py`

## 6. Data model

每个 integration entry 以 capability 为粒度，并关联 capability map 中的 `capability_id`。

建议字段：

- `capability_id`
- `integration_mode` (`native | service_adapter | mcp_surface | cli_tool | manual_handoff | planned`)
- `trust_boundary` (`sharedbrain_owned | governed_external | external_visible_only`)
- `read_path`
- `write_path`
- `fallback_posture` (`fail_closed | bounded_degrade | read_only | planned`)
- `approval_requirement` (`none | conditional | required | planned`)
- `evidence_requirement` (`none | health_check | approval_receipt | audit_log | planned`)
- `status` (`active | partial | planned | historical`)

示例：

```yaml
- capability_id: kos.semantic_retrieval
  integration_mode: service_adapter
  trust_boundary: governed_external
  read_path: runtime_console.discovery -> retrieval adapter -> KOS query surface
  write_path: none
  fallback_posture: read_only
  approval_requirement: none
  evidence_requirement: health_check
  status: planned
```

## 7. Boundary rules

1. **Capability map != integration model**
2. **Integration mode != ownership**
3. **Read path != write path**
4. **Fallback posture must be explicit**
5. **Governed external != SharedBrain native runtime**

## 8. Testing strategy

第一批 tests 应锁住：

1. integration model registry 中每个条目都引用有效 `capability_id`
2. `integration_mode / trust_boundary / fallback_posture / approval_requirement / evidence_requirement / status` 只能取允许值
3. architecture companion 必须链接 capability map、verbs taxonomy 和 operator journey，而不复制它们
4. active/architecture routers 必须暴露 integration model 入口

## 9. Downstream consumption

### Discovery surface

消费 integration model 来展示“这个 capability 怎么接入、能不能直接操作、失败时怎么办”。

### CLI / MCP help convergence

消费 integration model 来解释 command/help 与 capability integration 的关系，而不是只给出命令列表。

### Guided operator flows

消费 integration model 决定某个 flow 在何处切换到 governance/approval，何处需要 fallback guidance。

### Gate expansion

消费 integration model 定义稳定的 tests/docs/workflow guards。

## 10. Success criteria

这个子项目成功的标志是：

1. SharedBrain 对每个关键 capability 的 integration posture 有单一真相
2. discovery/help/guided/gates 不再需要自行发明 integration semantics
3. newcomer 可以解释“这个 capability 是 native、external governed 还是仅 operator-visible”
4. future surface work 可以在不改 capability map/verbs/journey 职责的前提下推进

## 11. Recommended next step

下一步应当基于本 spec 写出 **Integration Model Core implementation plan**，而不是直接开始 surface 工作。
