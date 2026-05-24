---
Type: LeafNavigator
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Updated: '2026-05-24'
Authority: docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md
Layer: L3
Domain: docs
Summary: Architecture companion for the unified operator journey SSOT used by Runtime Console productization.
Tags:
- architecture
- operator-journey
- control-plane
- runtime-console
- evidence
---

## 0. 形式化摘要 ≝

```logic
Document(OperatorJourneyModelV1) :
    Define(Goal)  : 给出 SharedBrain control-plane operator journey 的统一阶段模型
    Define(Scope) : discover capability, route task, observe execution, govern/approve, inspect evidence
□ (Journey_Model_Useful ↔ future_surfaces_reuse_one_stage_sequence_without_rewriting_the_runtime_story)
Constraint: "[!!] Journey order must follow runtime truth rather than UI convenience"
```

## 🗺️ 位置与职责

本文件是 unified operator journey 的架构 companion：它解释 machine-readable journey SSOT 的阶段边界、阶段顺序以及它与 public journey docs 的关系。它不替代 public tutorial，也不替代 verbs taxonomy 或 capability map。

## 📁 路由表

- active program：`../99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`
- operator journey SSOT：`../99-internal/05-wip/active/20260524-ecosystem-operator-journey.yaml`
- verbs taxonomy SSOT：`../99-internal/05-wip/active/20260524-ecosystem-control-plane-verbs.yaml`
- capability map SSOT：`../99-internal/05-wip/active/20260524-ecosystem-capability-map.yaml`
- public journey guide：`../01-users/03-tutorials/user-journeys-and-stories.md`

## ✍️ 操作规范

- operator journey 定义的是 control-plane stage order，不是 generic onboarding tutorial。
- public `user-journeys-and-stories.md` 继续面向不同 audience；本文件只冻结 control-plane mainline。
- stage 必须服从 capability map 与 verbs taxonomy，不能跳过 runtime truth owner。
- `govern_and_approve` 只能在 evidence-aware workflow 下成立。

## 🔗 依赖关系

- 依赖 `docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`
- 依赖 `docs/99-internal/05-wip/active/20260524-ecosystem-operator-journey.yaml`
- 依赖 `docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-verbs.yaml`
- 依赖 `docs/99-internal/05-wip/active/20260524-ecosystem-capability-map.yaml`
- 依赖 `docs/01-users/03-tutorials/user-journeys-and-stories.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/20-architecture/46-operator-journey-model.md
.venv/bin/python -m pytest tests/unit/test_operator_journey_model.py -q --override-ini="addopts=" --timeout=60
```

## 📚 文档位置

- operator journey SSOT：`docs/99-internal/05-wip/active/20260524-ecosystem-operator-journey.yaml`
- verbs taxonomy SSOT：`docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-verbs.yaml`
- capability map SSOT：`docs/99-internal/05-wip/active/20260524-ecosystem-capability-map.yaml`
- public journey guide：`docs/01-users/03-tutorials/user-journeys-and-stories.md`

## 🔄 如何更新本文件

- 当 operator mainline stage 顺序变化时更新。
- 当某个阶段的 primary verbs 或 canonical docs 变化时同步更新。
- 修改后运行 `context_compiler --validate` 和 focused pytest。

# SharedBrain Operator Journey Model

## 1. Why this exists

在 capability map 和 verbs taxonomy 之后，Runtime Console productization 需要一个统一的 **stage sequence**，否则不同 surface 会各自发明“先看什么、先做什么、什么时候进入治理”的顺序。

这份 companion 文档与 `20260524-ecosystem-operator-journey.yaml` 的职责是冻结这条 control-plane mainline：

1. discover capability
2. route task
3. observe execution
4. govern / approve
5. inspect evidence

## 2. Relationship to other SSOTs

- capability map：回答“what capability exists”
- verbs taxonomy：回答“what action the operator is taking”
- operator journey：回答“in what order the operator moves across the control plane”

三者合起来才能支撑 Runtime Console productization，但它们仍然各自保持单一职责。

## 3. Stage rules

1. `discover_capability` 先于 routing，避免错误 surface 先行。
2. `route_task` 必须发生在具体 runtime boundary 上，而不是抽象 UI 事件。
3. `observe_execution` 是控制面主链的一部分，而不是可选装饰。
4. `govern_and_approve` 只在跨越治理边界时触发，但一旦触发就必须保留 evidence chain。
5. `inspect_evidence` 是 journey 的 closure step，用来证明结果，而不是事后补充说明。

## 4. Immediate use

这份 operator journey model 是 capability map 与 verbs taxonomy 之后的第三个 SSOT。后续 Runtime Console 信息架构、guided surfaces、CLI journey hints 和 control-plane onboarding 都应该复用这个阶段顺序，而不是重新拼装另一条“看起来更顺”的流程。
