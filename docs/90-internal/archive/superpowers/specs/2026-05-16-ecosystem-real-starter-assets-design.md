---
Type: LeafNavigator
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-05-16'
Authority: docs/AGENTS.md
Layer: L3
Domain: docs/superpowers/specs
Summary: Design for promoting MCP and federation from doc-as-starter entrypoints to real starter asset directories while preserving the existing plugin starter path.
Tags:
  - ecosystem
  - starter-kit
  - mcp
  - federation
  - design
---

# Ecosystem Real Starter Assets Design

## 🗺️ 位置与职责

本文件位于 `docs/superpowers/specs/`，属于单次功能切片的设计规格文档。  
它的职责是冻结“把 MCP 与 federation 从 doc-as-starter 提升为 real starter assets”的设计边界、文件落点和验证要求，为后续实现与计划提供单一设计依据。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|---|---|---|
| `docs/90-internal/archive/superpowers/specs/2026-05-16-ecosystem-real-starter-assets-design.md` | 本设计规格 | 需要确认真实 starter 资产方案时 |
| `docs/04-releases/_truth/ecosystem-starter-kit-baseline.json` | starter-kit 基线真值 | 需要修改 starter mode / starter path contract 时 |
| `docs/04-releases/_truth/ecosystem-supported-journeys.json` | 统一 journey source map | 需要同步入口与 starter 路由时 |
| `docs/02-developers/03-api/66-mcp-resources-and-prompts.md` | MCP 入口叙事文档 | 需要同步 MCP starter narrative 时 |
| `docs/03-operations/federation-productization-profile.md` | Federation 入口叙事文档 | 需要同步 federation starter narrative 时 |
| `tests/unit/test_ecosystem_starter_kit_baseline.py` | starter contract 回归门 | 需要验证 truth 不漂移时 |
| `tests/unit/test_ecosystem_starter_pack_docs.py` | starter-pack 文档回归门 | 需要验证 narrative 不漂移时 |

## Problem

Phase 2 finished the ecosystem starter-kit contract, per-surface starter-pack normalization, and routing/tests for plugin, MCP, and federation.

The remaining asymmetry is that:

1. plugin already has a real starter asset at `config/plugins/examples/file_reader/`
2. MCP still uses `docs/02-developers/03-api/66-mcp-resources-and-prompts.md` as the starter asset
3. federation still uses `docs/03-operations/federation-productization-profile.md` as the starter asset

That means the contract is normalized, but the actual starter experience is not yet equally reusable across all three surfaces.

## Design goals

1. Give MCP and federation a **real starter directory** in the repository.
2. Keep the current plugin starter path unchanged.
3. Update truth and narrative routing so docs point to the new starter assets instead of remaining the starter assets themselves.
4. Preserve the current ecosystem boundary: no runtime-core changes, no new platform abstraction, no governance automation in this wave.
5. Add regression tests so MCP/federation cannot drift back to doc-only starters.

## Approaches considered

### Option A — Real starter directories under `demos/examples/ecosystem/` (**Recommended**)

Create one new directory for MCP and one for federation under a neutral examples area, then route truth/docs to those directories.

**Pros**

- Produces real reusable starter assets, not just richer docs
- Keeps MCP/federation out of `config/` ownership where they do not naturally belong
- Leaves room for later smoke/readiness automation to consume real assets

**Cons**

- Introduces a new ecosystem examples subtree that must be kept routed and tested

### Option B — Machine-readable starter packets only

Add JSON/YAML starter packets but keep the practical starter experience anchored in docs.

**Pros**

- Lowest implementation cost
- Fastest way to add machine-readable structure

**Cons**

- Still behaves like doc-as-starter in practice
- Improves maintainability more than actual adopter experience

### Option C — Config-first examples for every surface

Mirror plugin by creating new `config/.../examples/` paths for MCP and federation.

**Pros**

- Superficial symmetry with plugin
- Easy to explain as “all starters live under config”

**Cons**

- Pushes MCP/federation into a config ownership model they do not naturally use
- Risks implying stronger runtime/config coupling than intended

## Selected design

Use **Option A**.

This wave promotes MCP and federation to real starter assets without changing runtime behavior:

1. Add `demos/examples/ecosystem/mcp_minimal/`
2. Add `demos/examples/ecosystem/federation_single_node/`
3. Keep plugin at `config/plugins/examples/file_reader/`
4. Repoint starter truth and docs to the two new directories
5. Tighten tests around starter existence, starter mode, and cross-document consistency

## Starter asset structure

### MCP starter

Directory: `demos/examples/ecosystem/mcp_minimal/`

Contents:

1. `README.md` — what the starter demonstrates, minimal modification points, smoke commands, rollback/readiness references
2. `resources_list_request.json` — bounded example request for `resources/list`
3. `prompts_get_request.json` — bounded example request for `prompts/get`

This starter is intentionally minimal. It demonstrates the smallest reusable request flow, not a full MCP client framework.

### Federation starter

Directory: `demos/examples/ecosystem/federation_single_node/`

Contents:

1. `README.md` — single-node-first path, promotion boundary, smoke commands, rollback/readiness references
2. `single_node_checklist.yaml` — minimal starter packet for the single-node baseline

Federation stays **single-node-first** in this wave. Promotion to higher tiers remains documented and governed, but does not become a separate starter asset yet.

## Routing and truth updates

The following surfaces continue to own narrative guidance, but stop acting as the starter asset itself:

- `docs/02-developers/03-api/66-mcp-resources-and-prompts.md`
- `docs/03-operations/federation-productization-profile.md`

The following truth files must point to the real asset directories:

- `docs/04-releases/_truth/ecosystem-starter-kit-baseline.json`
- `docs/04-releases/_truth/ecosystem-supported-journeys.json`

Expected contract changes:

1. MCP `starter_mode`: `entrypoint-as-starter` -> `directory_sample`
2. Federation `starter_mode`: `entrypoint-as-starter` -> `directory_sample`
3. MCP/Federation `starter_sample_ref`: entrypoint doc path -> starter directory path

## File-level implementation scope

Expected touched files:

- `demos/examples/AGENTS.md`
- `demos/examples/ecosystem/mcp_minimal/README.md`
- `demos/examples/ecosystem/mcp_minimal/resources_list_request.json`
- `demos/examples/ecosystem/mcp_minimal/prompts_get_request.json`
- `demos/examples/ecosystem/federation_single_node/README.md`
- `demos/examples/ecosystem/federation_single_node/single_node_checklist.yaml`
- `docs/04-releases/_truth/ecosystem-starter-kit-baseline.json`
- `docs/04-releases/_truth/ecosystem-supported-journeys.json`
- `docs/02-developers/03-api/66-mcp-resources-and-prompts.md`
- `docs/03-operations/federation-productization-profile.md`
- `docs/01-users/03-guides/role-ecosystem-packaging.md`
- `tests/unit/test_ecosystem_starter_kit_baseline.py`
- `tests/unit/test_ecosystem_starter_pack_docs.py`

## Non-goals

This wave does **not**:

1. add governance automation or CI gates
2. execute smoke commands automatically
3. introduce a new runtime API or starter framework
4. create higher-tier federation starter assets
5. move the existing plugin starter

## Validation strategy

Minimum regression coverage:

1. starter directories exist in the repository
2. MCP/federation starter paths in truth files point to real directories
3. MCP/federation `starter_mode` is `directory_sample`
4. starter-pack narrative docs mention the new asset paths
5. baseline and supported-journeys remain aligned

Expected validation commands:

```bash
python3 -m pytest \
  tests/unit/test_ecosystem_starter_kit_baseline.py \
  tests/unit/test_ecosystem_starter_pack_docs.py \
  tests/unit/test_plugin_golden_path.py \
  tests/unit/test_mcp_golden_path.py \
  tests/unit/test_federation_golden_path.py \
  tests/unit/test_release_role_ecosystem_packaging.py \
  tests/unit/test_public_docs_quality.py \
  tests/unit/test_docs_role_entry_routing.py \
  -q --override-ini="addopts=" --tb=no

python3 organs/D-Logos/organs/context_compiler.py --validate docs/02-developers/03-api/66-mcp-resources-and-prompts.md
python3 organs/D-Logos/organs/context_compiler.py --validate docs/03-operations/federation-productization-profile.md
```

## Scope check

This is intentionally a single execution wave. It improves actual adopter reusability without expanding into automation, observability, or governance scoring. Those remain logical follow-on slices after real starter assets exist.

## ✍️ 操作规范

- 本设计只定义真实 starter 资产切片，不扩展到自动 governance gate 或 runtime 行为改造。
- plugin 继续复用现有 `config/plugins/examples/file_reader/`，本轮只补 MCP / federation 的 starter 对称性。
- federation 维持 `single-node-first`，不把更高 tier 抽成新的 starter 目录。

## 🔗 依赖关系

- 上游计划：`docs/superpowers/plans/2026-05-16-ecosystem-real-starter-assets.md`
- 上游评估：`docs/reports/2026-05-16-capability-radar-assessment.md`
- 依赖真值：`docs/04-releases/_truth/ecosystem-starter-kit-baseline.json`
- 依赖真值：`docs/04-releases/_truth/ecosystem-supported-journeys.json`
- 下游实现：`demos/examples/ecosystem/`、入口文档和 starter 回归测试

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/90-internal/archive/superpowers/specs/2026-05-16-ecosystem-real-starter-assets-design.md

python3 -m pytest \
  tests/unit/test_ecosystem_starter_kit_baseline.py \
  tests/unit/test_ecosystem_starter_pack_docs.py \
  tests/unit/test_plugin_golden_path.py \
  tests/unit/test_mcp_golden_path.py \
  tests/unit/test_federation_golden_path.py \
  tests/unit/test_release_role_ecosystem_packaging.py \
  tests/unit/test_public_docs_quality.py \
  tests/unit/test_docs_role_entry_routing.py \
  -q --override-ini="addopts=" --tb=no
```

## 📚 文档位置

- 设计规格目录：`docs/superpowers/specs/`
- 上游计划：`docs/superpowers/plans/2026-05-16-ecosystem-real-starter-assets.md`
- 用户入口：`docs/01-users/03-guides/role-ecosystem-packaging.md`
- 相关真值：`docs/04-releases/_truth/`

## 🔄 如何更新本文件

- 如果 starter 资产目录落点改变，先更新本设计，再更新 truth 和 narrative docs。
- 如果本轮 scope 扩展到 automation / governance gate，必须单独新增后续设计，而不是直接改写本页目标。
- 修改后先运行 `context_compiler --validate`，再继续进入实现计划。
