---
Type: LeafNavigator
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Updated: '2026-05-28'
Authority: docs/superpowers/specs/2026-05-28-workspace-portfolio-control-plane-strategy-design.md
Layer: L3
Domain: docs
Summary: Architecture companion for the Workspace portfolio project-card registry used by SharedBrain as the family runtime host and control plane.
Tags:
- architecture
- portfolio
- registry
- control-plane
- workspace
---

# Workspace Portfolio Registry

## 🗺️ 位置与职责

本文件解释 Workspace project-card registry 的语义：

1. project cards 负责定义 sibling project 在 portfolio 里的角色
2. capability cards 继续由 `20260524-ecosystem-capability-map.yaml` 提供
3. SharedBrain 后续所有 portfolio discovery / routing / maturity work 都应消费这两层真相，而不是重新发明项目边界

## 📁 路由表

- active program：`../99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`
- project registry：`../99-internal/05-wip/active/20260528-workspace-portfolio-registry.yaml`
- capability registry：`../99-internal/05-wip/active/20260524-ecosystem-capability-map.yaml`
- ecosystem control-plane model：`43-ecosystem-control-plane-model.md`
- workspace product-line blueprint：`49-workspace-product-line-blueprint.md`
- flagship journey blueprint：`52-flagship-research-result-home-journey.md`

## ✍️ 操作规范

- project card 只负责 project-level role、entrypoint、journey 和 maturity，不复制 capability metadata。
- capability 归属与接入语义必须继续从 `20260524-ecosystem-capability-map.yaml` 读取。
- SharedBrain 作为 host project 可以拥有 project card，但 sibling systems 仍按 external / governed posture 建模。
- 新 portfolio surface 必须先链接 project card，再链接 capability card，避免 family story 与 capability truth 脱节。

## 🔗 依赖关系

- 依赖 `docs/99-internal/05-wip/active/20260528-workspace-portfolio-registry.yaml`
- 依赖 `docs/99-internal/05-wip/active/20260524-ecosystem-capability-map.yaml`
- 依赖 `docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`
- 依赖 `docs/20-architecture/43-ecosystem-control-plane-model.md`
- 依赖 `docs/20-architecture/49-workspace-product-line-blueprint.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/20-architecture/53-workspace-portfolio-registry.md
.venv/bin/python -m pytest tests/unit/test_workspace_portfolio_registry.py -q --override-ini="addopts=" --timeout=60
```

## 📚 文档位置

- project-card SSOT：`docs/99-internal/05-wip/active/20260528-workspace-portfolio-registry.yaml`
- capability-card SSOT：`docs/99-internal/05-wip/active/20260524-ecosystem-capability-map.yaml`
- active program：`docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`
- ecosystem control-plane companion：`docs/20-architecture/43-ecosystem-control-plane-model.md`

## 🔄 如何更新本文件

- 当 project card schema、maturity ladder、或 primary journey 分层变化时更新。
- 当 portfolio 新增 family-level project card 或 capability-map 交叉引用变化时同步更新。
- 修改后运行 `context_compiler --validate` 与 focused pytest。

## 1. Why project cards exist

Capability cards already describe what a capability is, how it integrates, and how visible it is to operators. Project cards add the missing family-level view: which project owns a role in the Workspace portfolio, what its default surface is, how mature it is in SharedBrain’s product story, and which capabilities it contributes.

## 2. Project card vs capability card

Project cards and capability cards are intentionally separate:

1. **Project card** — portfolio role, default entrypoint, maturity, primary journey, and linked capabilities.
2. **Capability card** — concrete capability classification, integration shape, operator visibility, status, and governance notes.

This keeps the family story readable without creating a second capability SSOT.

`default_entrypoint` is a **workspace-root-relative** path contract. Consumers should resolve it from the Workspace root rather than from the registry file location or the current working directory inside a git worktree, and entries must not be absolute paths or escape the workspace root via `..`.

## 3. First-slice portfolio shape

The first slice freezes five bounded portfolio layers:

- `family_program` for the umbrella narrative and governance shell
- `control_plane` for SharedBrain as runtime host
- `substrate_engine` for execution and cognition backplanes
- `knowledge_reasoning` for flagship research-chain systems
- `tooling_protocol` for ingress and builder-facing protocol surfaces

These layers are descriptive product boundaries, not runtime merge instructions.

## 4. Maturity and posture rules

`integration_posture` explains how SharedBrain should relate to a project:

- `owned` for SharedBrain-native host truth
- `governed_external` for explicit, integrated sibling systems
- `external_visible_only` for family-visible assets that should not be treated as owned runtime components

`maturity_stage` explains how far a project has been stabilized in the current portfolio story, from `blueprint` to `first_class`.
