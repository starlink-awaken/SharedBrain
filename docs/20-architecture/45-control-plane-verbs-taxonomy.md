---
Type: LeafNavigator
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Updated: '2026-05-24'
Authority: docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md
Layer: L3
Domain: docs
Summary: Architecture companion for the control-plane verbs taxonomy used by Runtime Console productization.
Tags:
- architecture
- control-plane
- verbs
- taxonomy
- operator
---

## 0. 形式化摘要 ≝

```logic
Document(ControlPlaneVerbsTaxonomyV1) :
    Define(Goal)  : 给出 SharedBrain control-plane operator verbs 的统一语义和接线路由
    Define(Scope) : submit, observe, inspect, approve, route, register, sync, govern
□ (Verb_Taxonomy_Useful ↔ future_surfaces_reuse_one_operator_language_without_redefining_runtime_actions)
Constraint: "[!!] Verbs describe operator intent; they do not replace capability ownership"
```

## 🗺️ 位置与职责

本文件是 control-plane verbs taxonomy 的架构 companion：它解释 machine-readable verbs taxonomy 的语义、边界和与 runtime surfaces 的关系，并把 verbs taxonomy 明确放在 capability map 之后、operator journey 之前。

## 📁 路由表

- active program：`../99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`
- verbs taxonomy SSOT：`../99-internal/05-wip/active/20260524-ecosystem-control-plane-verbs.yaml`
- capability map SSOT：`../99-internal/05-wip/active/20260524-ecosystem-capability-map.yaml`
- CLI guide：`../01-users/03-guides/cli-guide.md`
- governance workflow：`../03-operations/ops-governance-workflow.md`

## ✍️ 操作规范

- verbs taxonomy 定义的是 operator intent 语言，不是 subsystem ownership。
- capability map 继续回答 “是什么能力”；verbs taxonomy 回答 “操作员以什么动词与它交互”。
- 新 surface 必须复用这份 verbs taxonomy，而不是重新起一套 submit/inspect/observe 同义词。
- `approve` 与 `govern` 不能脱离 governance workflow 的 evidence chain。

## 🔗 依赖关系

- 依赖 `docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`
- 依赖 `docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-verbs.yaml`
- 依赖 `docs/99-internal/05-wip/active/20260524-ecosystem-capability-map.yaml`
- 依赖 `docs/01-users/03-guides/cli-guide.md`
- 依赖 `docs/03-operations/ops-governance-workflow.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/20-architecture/45-control-plane-verbs-taxonomy.md
.venv/bin/python -m pytest tests/unit/test_control_plane_verbs_taxonomy.py -q --override-ini="addopts=" --timeout=60
```

## 📚 文档位置

- verbs taxonomy SSOT：`docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-verbs.yaml`
- capability map SSOT：`docs/99-internal/05-wip/active/20260524-ecosystem-capability-map.yaml`
- CLI guide：`docs/01-users/03-guides/cli-guide.md`
- governance workflow：`docs/03-operations/ops-governance-workflow.md`

## 🔄 如何更新本文件

- 当 operator verbs 改名、拆分或新增时更新。
- 当某个 verb 的 primary command 或 approval posture 发生变化时同步更新。
- 修改后运行 `context_compiler --validate` 和 focused pytest。

# SharedBrain Control-Plane Verbs Taxonomy

## 1. Why this exists

`Runtime Console Productization for Ecosystem Control Plane` 已经冻结了 capability map 的第一份 SSOT，但后续 operator journey 仍然需要统一语言：操作员到底是在 **submit**、**observe**、**inspect**，还是在 **govern**？

这份 companion 文档和 `20260524-ecosystem-control-plane-verbs.yaml` 共同回答这个问题。

## 2. Taxonomy boundaries

- capability map：定义 “what exists”
- verbs taxonomy：定义 “what the operator is trying to do”
- operator journey：以后再定义 “in what sequence they do it”

因此 verbs taxonomy 既不能替代 capability map，也不应该直接跳成整套 journey 设计。

## 3. Verb semantics

- `submit` — 把工作显式送入 control plane
- `observe` — 看 live runtime state 和 evidence
- `inspect` — 深入查看特定对象或状态
- `approve` — 对受治理动作提交显式决策
- `route` — 把请求导向特定 capability/subsystem boundary
- `register` — 把外部 surface 显式纳入 ecosystem workflow
- `sync` — 同步跨系统状态（当前仍属 planned）
- `govern` — 走完 evidence-aware 的治理闭环

## 4. Surface rules

1. 一个 verb 可以有多个 primary commands，但只能有一个统一语义。
2. 如果一个 command 只是 compatibility alias，它不能重新定义 verb semantics。
3. `approve` 和 `govern` 必须显式保留 evidence chain，不得退化成“按钮式成功”。
4. planned verbs 可以先冻结命名，但不能伪装成现成 runtime truth。

## 5. Immediate use

这份 verbs taxonomy 是 capability map 之后的第二个 productization SSOT。后续 Runtime Console、CLI help、MCP discovery 和 operator journey 都应该复用这里的 verb language，而不是在不同 surface 上各自发明 submit / inspect / sync 的同义词。
