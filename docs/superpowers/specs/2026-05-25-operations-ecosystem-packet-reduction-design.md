---
Type: LeafNavigator
Status: DRAFT
Version: 1.0.0
Owner: '@Copilot'
Created: 2026-05-25
Updated: '2026-05-25'
Layer: L2
Domain: product-strategy
Summary: Design for reducing overlap inside the operations-facing ecosystem packet by sharpening the roles of the profile, governance readiness, and rollback runbook pages.
---

# SharedBrain Operations Ecosystem Packet Reduction Design

## 🗺️ 位置与职责

本设计定义 entry-surface reduction 之后的下一轮减法：先收敛 operations-facing 的 **ecosystem packet**，也就是：

- `docs/03-operations/ecosystem-productization-profile.md`
- `docs/03-operations/ecosystem-governance-readiness.md`
- `docs/03-operations/ecosystem-rollback-runbook.md`

目标不是改写 ecosystem truth，而是让这三页不再重复承载同一段 runtime-core default path、readiness gate、proof bundle、rollback posture narrative。

## 📁 路由表

- operations router：`../../../docs/03-operations/README.md`
- ecosystem boundary model：`../../../docs/03-operations/ecosystem-productization-profile.md`
- governance readiness：`../../../docs/03-operations/ecosystem-governance-readiness.md`
- rollback runbook：`../../../docs/03-operations/ecosystem-rollback-runbook.md`
- federation profile：`../../../docs/03-operations/federation-productization-profile.md`
- truth artifacts：`../../../docs/04-releases/_truth/`

## ✍️ 操作规范

- 本轮只处理 **ecosystem packet** 三页，不同时重写 `docs/03-operations/README.md` 或 federation profile。
- 每页只回答一个主问题；同一段 narrative 若同时出现在两页，只保留在职责最直接的一页。
- 机读 truth 仍然优先：human docs 只解释，不复制 JSON 字段全集。
- 不改变 runtime core default path、journey IDs、proof artifact refs 或 fail-close policy 本身，只收敛表达边界。

## 🔗 依赖关系

- 依赖 `docs/04-releases/_truth/ecosystem-supported-journeys.json`
- 依赖 `docs/04-releases/_truth/ecosystem-fail-close-contract.json`
- 依赖 `docs/04-releases/_truth/ecosystem-operator-readiness.json`
- 依赖 `docs/04-releases/_truth/ecosystem-scenario-proof-bundle.json`
- 依赖 `tests/unit/test_ecosystem_scenario_proof_bundle.py` 等现有守卫

## 1. Problem

当前 operations-facing ecosystem packet 已经有清晰内容，但三页之间仍有明显重叠：

1. `ecosystem-productization-profile.md`、`ecosystem-governance-readiness.md`、`ecosystem-rollback-runbook.md` 都在重复写 runtime core default path 和 growth surface framing
2. profile、readiness 两页都在解释 proof/readiness artifact map
3. readiness、rollback 两页都在重复 fallback / rollback rehearsal / owner-oncall / approval 语义

结果是：

- operator 难以快速判断哪页是 **boundary model**
- governance owner 难以快速判断哪页是 **release gate**
- on-call 难以快速判断哪页是 **可执行 rollback 手册**

## 2. Scope assumption

用户此轮未在线回复，我按默认推荐继续，采用：

> **ecosystem packet first**

也就是：本轮只压缩 ecosystem packet 三页的内部职责；`docs/03-operations/README.md` 和 `federation-productization-profile.md` 留到下一轮。

## 3. Approaches considered

### Approach A — Keep the three-page packet, reduce overlap aggressively (**recommended**)

- `ecosystem-productization-profile.md` 只保留 boundary model + minimum supported journeys + operator acceptance view
- `ecosystem-governance-readiness.md` 只保留 readiness / promotion / approval gate
- `ecosystem-rollback-runbook.md` 只保留 fail-close triggers + rollback execution + post-rollback verification

**优点：**

- 最小破坏，不改 packet 数量
- 与现有 truth artifact 和测试最容易对齐
- 为后续 router/federation reduction 提供稳定上游边界

**缺点：**

- 仍要维持三份文档，需要更严格的 bridge wording

### Approach B — Fold readiness into profile,保留 boundary + rollback 两页

- profile 同时承担 boundary model 和 promotion gate
- rollback 独立保留

**优点：**

- 页数更少

**缺点：**

- 会把 operator-facing boundary model 和 governance-facing gate 混回同一页

### Approach C — Fold rollback into readiness,保留 boundary + governance/runbook 两页

- readiness 同时承担 promotion gate 与 rollback policy
- profile 保留 boundary model

**优点：**

- approval 与 rollback 关系更近

**缺点：**

- runbook 会失去“可执行 operator 手册”的纯度
- 容易把执行细节重新带回治理叙事

## 4. Design decision

采用 **Approach A**。

这轮不减少文件数，先减少 **职责漂移**。原则是：profile 只回答“边界是什么”，readiness 只回答“能不能升”，rollback 只回答“出事了怎么退”。

## 5. Target responsibility split

### 5.1 `ecosystem-productization-profile.md`

主问题：

> runtime core default path 与 plugin / MCP / federation 三条 growth surfaces 的边界模型是什么？

保留内容：

- runtime core default path
- ecosystem growth surfaces
- minimum supported journeys
- fail-close posture summary（高层）
- operator acceptance view / artifact map（高层索引）

应弱化/移出：

- readiness level 定义与 promotion criteria 细节
- rollback execution 命令链
- owner/on-call/approval record 的逐字段说明

### 5.2 `ecosystem-governance-readiness.md`

主问题：

> 某条 ecosystem route 能否提升 readiness level 或进入 production-critical use？

保留内容：

- readiness level definitions
- promotion rules
- adoption gate / promotion criteria
- required readiness fields
- approval decision template

应弱化/移出：

- growth surface 边界模型长篇解释
- rollback 具体命令链与 containment 步骤
- 与 profile 重复的 acceptance view 总表

### 5.3 `ecosystem-rollback-runbook.md`

主问题：

> 当 ecosystem route 出现 fail-close trigger 时，operator/on-call 应该如何 containment、rollback、verification？

保留内容：

- shared fail-close triggers
- plugin/MCP/federation rollback execution
- verification commands
- evidence to capture

应弱化/移出：

- readiness level / rollout class 解释
- growth surface boundary model 长段说明
- promotion criteria 和 adoption gate narrative

## 6. Editing strategy

本轮只做三类动作：

1. **缩短 shared framing**
   - runtime core default path 和 growth-surface framing 只保留在最该负责的页，其余页用短桥接句回指。
2. **收紧 artifact narration**
   - profile 负责“有哪些 artifact”；readiness 负责“哪些 artifact 是 gate 必需”；rollback 负责“回滚时要抓哪些证据”。
3. **补 focused guardrails**
   - 让测试开始区分 boundary model / readiness gate / rollback execution 三种职责。

## 7. Non-goals

- 不重写 `docs/03-operations/README.md`
- 不重写 `docs/03-operations/federation-productization-profile.md`
- 不修改 JSON truth artifacts
- 不改变 production policy、本轮只改 human-facing wording 边界

## 8. Success criteria

本轮完成后，读者应能快速回答：

1. 为什么 `ecosystem-productization-profile.md` 是 boundary model，而不是 readiness checklist
2. 为什么 `ecosystem-governance-readiness.md` 是 approval gate，而不是 rollback runbook
3. 为什么 `ecosystem-rollback-runbook.md` 是可执行 containment 手册，而不是 promotion guide

同时应满足：

- 三页继续引用同一批 truth artifacts
- 但不再大段重复同一段 framing
- focused tests 能抓住 packet 职责漂移

## 9. Validation

应重点复用的守卫：

- `tests/unit/test_ecosystem_scenario_proof_bundle.py`
- `tests/unit/test_ecosystem_adoption_gate.py`
- `tests/unit/test_public_docs_quality.py`（如果会碰 operations router 相关措辞）

本轮可能需要新增更细的职责边界测试，但优先复用现有 ecosystem truth 守卫。

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/superpowers/specs/2026-05-25-operations-ecosystem-packet-reduction-design.md
```

## 📚 文档位置

- spec：本文件
- target packet：`docs/03-operations/ecosystem-productization-profile.md`
- target packet：`docs/03-operations/ecosystem-governance-readiness.md`
- target packet：`docs/03-operations/ecosystem-rollback-runbook.md`

## 🔄 如何更新本文件

- 如果下一轮决定把 ops router/federation profile 合并进来，先更新 scope assumption 与 non-goals
- 如果 ecosystem packet 的主问题边界变化，先更新 target responsibility split
- 修改后重新执行 `context_compiler --validate`
