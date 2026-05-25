---
Type: LeafNavigator
Status: DRAFT
Version: 1.0.0
Owner: '@Copilot'
Created: 2026-05-25
Updated: '2026-05-25'
Layer: L2
Domain: product-strategy
Summary: Design for reducing overlap between the operations router and federation profile after the ecosystem packet has been narrowed.
---

# SharedBrain Operations Router and Federation Profile Reduction Design

## 🗺️ 位置与职责

本设计定义 operations ecosystem packet reduction 之后的下一轮减法：收敛这两个相邻 surface：

- `docs/03-operations/README.md`
- `docs/03-operations/federation-productization-profile.md`

目标不是改变 federation policy，而是让 ops router 只做 operator route / handoff，让 federation profile 只做 federation tier / golden path / demotion policy，不再重复 ecosystem packet 已经压清的边界与 readiness/rollback 叙事。

## 📁 路由表

- ops router：`../../../docs/03-operations/README.md`
- federation profile：`../../../docs/03-operations/federation-productization-profile.md`
- ecosystem boundary model：`../../../docs/03-operations/ecosystem-productization-profile.md`
- governance readiness：`../../../docs/03-operations/ecosystem-governance-readiness.md`
- rollback runbook：`../../../docs/03-operations/ecosystem-rollback-runbook.md`

## ✍️ 操作规范

- 本轮只处理 ops router 与 federation profile 两页，不重写 ecosystem packet 三页。
- `README.md` 只负责 operator route / route-to-route handoff，不复制 federation tier policy 细节。
- `federation-productization-profile.md` 只负责 federation tier model、golden path、demotion/verification，不重复 ecosystem packet 的高层 boundary model。
- 不改变 federation truth artifact、tier names、golden path steps 或 rollback policy，只收敛表达边界。

## 🔗 依赖关系

- 依赖 `docs/03-operations/ecosystem-productization-profile.md` 已经压清的 boundary model
- 依赖 `docs/03-operations/ecosystem-governance-readiness.md` 已经压清的 promotion / approval gate
- 依赖 `docs/03-operations/ecosystem-rollback-runbook.md` 已经压清的 rollback execution
- 依赖 `tests/unit/test_public_docs_quality.py`

## 1. Problem

当前 ops router 与 federation profile 还存在两类重叠：

1. `docs/03-operations/README.md` 在 router 层重复解释 runtime core default path / ecosystem growth surface framing
2. `federation-productization-profile.md` 在专项页层又重复解释 fail-close / readiness / boundary model，而这些已经在 ecosystem packet 三页中分别落位

结果是：

- operator 从 `docs/03-operations/README.md` 进入时，容易把 router 当成 boundary model 详情页
- federation profile 容易从“federation 专页”漂成“ecosystem packet 的第四份摘要”

## 2. Scope assumption

用户此轮未在线回复，我按默认推荐继续，采用：

> **combine router and federation**

也就是：本轮一起压 `docs/03-operations/README.md` 和 `federation-productization-profile.md`，因为它们正好是同一跳里的上层路由页与下层专项页。

## 3. Approaches considered

### Approach A — Reduce router and federation together (**recommended**)

- ops router 只保留 operator route / route matrix / quick “I need to…” navigation
- federation profile 只保留 federation tier / golden path / acceptance checks

**优点：**

- 可以一次压清 “上层路由页 vs 下层专项页” 的职责边界
- 最适合承接刚完成的 ecosystem packet reduction

**缺点：**

- 需要同时小心 public-docs 入口测试和 federation 专页 wording

### Approach B — Reduce ops router only

- 先把 README 路由层压干净
- federation profile 延后

**优点：**

- 范围更小

**缺点：**

- router 压完后，federation 专页仍会继续重复 packet narrative

### Approach C — Reduce federation profile only

- 先把 federation 专页压成纯专项页
- ops router 延后

**优点：**

- 专页边界会更纯

**缺点：**

- ops router 仍会继续重复一些 boundary framing，handoff 仍不够清楚

## 4. Design decision

采用 **Approach A**。

这轮不减少页面数量，先减少 **route-layer / profile-layer 职责漂移**。原则是：ops router 只回答“运维用户该去哪”，federation profile 只回答“federation 这一条专项路怎么工作”。

## 5. Target responsibility split

### 5.1 `docs/03-operations/README.md`

主问题：

> operator/SRE 进入运维文档后，应该先走哪条 canonical route？

保留内容：

- canonical operator entrypoint surfaces
- quick operator navigation
- route class / canonical source map / role entry
- 对 ecosystem packet 的简短 handoff

应弱化/移出：

- runtime core default path 与 ecosystem growth surface 的详细 framing
- federation tier / promotion / demotion 细节
- ecosystem packet 三页已经承担的 boundary / readiness / rollback narrative

### 5.2 `docs/03-operations/federation-productization-profile.md`

主问题：

> federation 这条专项 growth surface 的 tier model、golden path、demotion path 和 acceptance checks 是什么？

保留内容：

- tier summary
- federation golden path
- demotion path
- acceptance checks per step
- operational expectations by tier

应弱化/移出：

- ecosystem packet 的高层 boundary model 复述
- readiness / approval gate 的长篇解释
- fail-close contract 的通用叙事复述

## 6. Editing strategy

本轮只做三类动作：

1. **router 只留 handoff**
   - `docs/03-operations/README.md` 保留一到两句 bridge，指向 ecosystem packet 与 federation 专页，不再自己解释 packet 内容。
2. **profile 只留 federation-specific truth**
   - federation profile 只解释 federation 这一条 surface 的 tier/golden path/demotion。
3. **补 focused guardrails**
   - 让测试开始区分 router-level wording 和 federation-specific wording。

## 7. Non-goals

- 不重写 `ecosystem-productization-profile.md`
- 不重写 `ecosystem-governance-readiness.md`
- 不重写 `ecosystem-rollback-runbook.md`
- 不修改 `docs/04-releases/_truth/federation-productization-profile.json`

## 8. Success criteria

本轮完成后，读者应能快速回答：

1. 为什么 `docs/03-operations/README.md` 是 route / handoff 页，而不是 ecosystem boundary explainer
2. 为什么 `federation-productization-profile.md` 是 federation 专项页，而不是 ecosystem packet 的再摘要

同时应满足：

- ops router 继续保持 operator 入口功能
- federation profile 继续保持 federation tier / golden path truth
- 两页不再大段重复 ecosystem packet 的 framing

## 9. Validation

应重点复用的守卫：

- `tests/unit/test_public_docs_quality.py`
- `tests/unit/test_docs_role_entry_routing.py`（如果会碰 ops router route labels）

本轮可能需要新增更细的 focused boundary tests，但优先复用已有 public-docs 守卫。

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/superpowers/specs/2026-05-25-operations-router-federation-reduction-design.md
```

## 📚 文档位置

- spec：本文件
- target surface：`docs/03-operations/README.md`
- target surface：`docs/03-operations/federation-productization-profile.md`

## 🔄 如何更新本文件

- 如果下一轮决定把 releases truth 或 ops governance workflow 并进来，先更新 scope assumption 与 non-goals
- 如果 router / federation 的主问题边界变化，先更新 target responsibility split
- 修改后重新执行 `context_compiler --validate`
