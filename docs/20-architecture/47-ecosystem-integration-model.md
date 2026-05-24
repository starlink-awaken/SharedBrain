---
Type: LeafNavigator
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Updated: '2026-05-24'
Authority: docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md
Layer: L3
Domain: docs
Summary: Architecture companion for the ecosystem integration model SSOT used by Runtime Console productization.
Tags:
- architecture
- ecosystem
- integration-model
- control-plane
- runtime-console
---

## 0. 形式化摘要 ≝

```logic
Document(SharedBrainEcosystemIntegrationModelV1) :
    Define(Goal)  : 给出 ecosystem capability 如何接入 SharedBrain control plane 的统一 integration truth
    Define(Scope) : integration mode, trust boundary, read/write path, fallback posture, approval, evidence
□ (Integration_Model_Useful ↔ future_surfaces_reuse_one_integration_truth_without_redefining_connectivity_and_governance_rules)
Constraint: "[!!] Integration truth must stay distinct from capability identity, verb semantics, and journey order"
```

## 🗺️ 位置与职责

本文件是 integration-model SSOT 的架构 companion：它解释 machine-readable integration registry
中的接入方式、信任边界、读写路径和治理要求，并把 integration model 明确放在
capability map、verbs taxonomy 和 operator journey 之间的职责缝里。

## 📁 路由表

- active program：`../99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`
- integration model SSOT：`../99-internal/05-wip/active/20260524-ecosystem-integration-model.yaml`
- capability map SSOT：`../99-internal/05-wip/active/20260524-ecosystem-capability-map.yaml`
- verbs taxonomy SSOT：`../99-internal/05-wip/active/20260524-ecosystem-control-plane-verbs.yaml`
- operator journey SSOT：`../99-internal/05-wip/active/20260524-ecosystem-operator-journey.yaml`

## ✍️ 操作规范

- capability map 继续回答 `what exists`，integration model 回答 `how it integrates`。
- verbs taxonomy 继续定义 operator intent，不替代 integration boundary 与 trust posture。
- operator journey 继续定义阶段顺序，不替代 read/write path 与 fallback policy。
- 新 discovery/help/guided-flow surface 必须消费这份 integration truth，而不是私造第二套 adapter 叙事。

## 🔗 依赖关系

- 依赖 `docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`
- 依赖 `docs/99-internal/05-wip/active/20260524-ecosystem-integration-model.yaml`
- 依赖 `docs/99-internal/05-wip/active/20260524-ecosystem-capability-map.yaml`
- 依赖 `docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-verbs.yaml`
- 依赖 `docs/99-internal/05-wip/active/20260524-ecosystem-operator-journey.yaml`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/20-architecture/47-ecosystem-integration-model.md
.venv/bin/python -m pytest tests/unit/test_ecosystem_integration_model.py -q --override-ini="addopts=" --timeout=60
```

## 📚 文档位置

- integration model SSOT：`docs/99-internal/05-wip/active/20260524-ecosystem-integration-model.yaml`
- capability map SSOT：`docs/99-internal/05-wip/active/20260524-ecosystem-capability-map.yaml`
- verbs taxonomy SSOT：`docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-verbs.yaml`
- operator journey SSOT：`docs/99-internal/05-wip/active/20260524-ecosystem-operator-journey.yaml`

## 🔄 如何更新本文件

- 当 integration mode、trust boundary 或 fallback posture 语义变化时更新。
- 当某个 capability 的 read/write path、approval 或 evidence posture 变化时同步更新。
- 修改后运行 `context_compiler --validate` 和 focused pytest。

# SharedBrain Ecosystem Integration Model

## 1. Why this exists

SharedBrain 现在已经有 capability map、verbs taxonomy 和 operator journey 三层 SSOT，但后续
Runtime Console 的 discovery surface、CLI/MCP help 和 guided flows 还缺一层统一的
integration truth：这些 ecosystem capabilities 到底是 native、adapter、MCP surface，
还是 CLI tool，它们分别跨过了什么 trust boundary，又该如何降级和留痕？

这份 companion 文档与 `20260524-ecosystem-integration-model.yaml` 一起回答这个问题。

## 2. Relationship to the other SSOTs

- capability map：回答 `what capability exists`
- integration model：回答 `how the capability integrates into the control plane`
- verbs taxonomy：回答 `what action the operator is taking`
- operator journey：回答 `in what order the operator moves across the control plane`

四者一起构成 Runtime Console productization 的最小 truth stack，但仍保持单一职责。

## 3. Integration semantics

- `integration_mode` 冻结技术接入形态：native、service adapter、MCP surface、CLI tool 或 planned path。
- `trust_boundary` 说明 SharedBrain 是直接持有、受治理接入，还是仅可见外部能力。
- `read_path` / `write_path` 把 operator surface 和 capability boundary 的数据流/动作流讲清楚。
- `fallback_posture` 明确 capability 不可达时是 fail closed、bounded degrade、read only 还是仍属 planned。
- `approval_requirement` / `evidence_requirement` 冻结治理与留痕门槛，避免后续 surface 把高风险动作包装成“直接成功”。

## 4. Boundary rules

1. integration model 不重新定义 capability owner，也不重命名 operator verbs。
2. planned integration 不得伪装成当前 live runtime truth。
3. external_visible_only 的能力可以出现在 control plane 中，但不能被描述成 SharedBrain-owned execution path。
4. write path 一旦跨治理边界，就必须保留 approval/evidence posture。

## 5. Immediate use

这份 integration-model SSOT 是 capability map、verbs taxonomy 和 operator journey 之后的第四个
productization slice。后续 Runtime Console discovery、CLI/MCP help convergence、guided operator
flows 和 gate expansion 都应该复用这份 integration truth，而不是分别重新解释“怎么接进来”。
