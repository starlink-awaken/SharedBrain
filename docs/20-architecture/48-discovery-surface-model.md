---
Type: LeafNavigator
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Updated: '2026-05-24'
Authority: docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md
Layer: L3
Domain: docs
Summary: Architecture companion for the discovery surface model used by Runtime Console discovery and CLI/MCP help convergence.
Tags:
- architecture
- discovery-surface
- control-plane
- runtime-console
- cli
- mcp
---

## 0. 形式化摘要 ≝

```logic
Document(SharedBrainDiscoverySurfaceModelV1) :
    Define(Goal)  : 给出 operator-facing discovery surface 的统一 read-model
    Define(Scope) : discovery label, first surface, first verb, linked docs/commands, stage, integration boundary
□ (Discovery_Surface_Useful ↔ CLI_help_MCP_help_and_discovery_docs_reuse_one_projection_without_redefining_truth)
Constraint: "[!!] Discovery surface is a projection layer, not a new truth owner"
```

## 🗺️ 位置与职责

本文件是 discovery-surface SSOT 的架构 companion：它解释为什么 Runtime Console discovery、
CLI help 与 MCP help 需要共享一层 operator-facing projection，以及这层 projection 如何消费
capability map、integration model、verbs taxonomy 与 operator journey。

## 📁 路由表

- active program：`../99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`
- discovery surface SSOT：`../99-internal/05-wip/active/20260524-ecosystem-discovery-surface.yaml`
- capability map SSOT：`../99-internal/05-wip/active/20260524-ecosystem-capability-map.yaml`
- integration model SSOT：`../99-internal/05-wip/active/20260524-ecosystem-integration-model.yaml`
- verbs taxonomy SSOT：`../99-internal/05-wip/active/20260524-ecosystem-control-plane-verbs.yaml`
- operator journey SSOT：`../99-internal/05-wip/active/20260524-ecosystem-operator-journey.yaml`

## ✍️ 操作规范

- discovery surface 只回答“operator 现在该从哪里开始 discover capability”，不重新定义 runtime ownership。
- CLI help、MCP help、`docs/01-users/03-guides/cli-guide.md` 与 `docs/02-developers/03-api/66-mcp-resources-and-prompts.md` 必须共用这份 projection。
- `discover_capability` stage 现在要显式回指 discovery surface model，而不是只停留在泛化 tutorial。
- MCP 继续是 ecosystem growth surface，不得被 discovery prose 写成 runtime core default path。

## 🔗 依赖关系

- 依赖 `docs/99-internal/05-wip/active/20260524-ecosystem-discovery-surface.yaml`
- 依赖 `docs/99-internal/05-wip/active/20260524-ecosystem-capability-map.yaml`
- 依赖 `docs/99-internal/05-wip/active/20260524-ecosystem-integration-model.yaml`
- 依赖 `docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-verbs.yaml`
- 依赖 `docs/99-internal/05-wip/active/20260524-ecosystem-operator-journey.yaml`
- 依赖 `docs/01-users/03-guides/cli-guide.md`
- 依赖 `docs/02-developers/03-api/66-mcp-resources-and-prompts.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/20-architecture/48-discovery-surface-model.md
.venv/bin/python -m pytest tests/unit/test_discovery_surface_model.py -q --override-ini="addopts=" --timeout=60
```

## 📚 文档位置

- discovery surface SSOT：`docs/99-internal/05-wip/active/20260524-ecosystem-discovery-surface.yaml`
- capability map SSOT：`docs/99-internal/05-wip/active/20260524-ecosystem-capability-map.yaml`
- integration model SSOT：`docs/99-internal/05-wip/active/20260524-ecosystem-integration-model.yaml`
- verbs taxonomy SSOT：`docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-verbs.yaml`
- operator journey SSOT：`docs/99-internal/05-wip/active/20260524-ecosystem-operator-journey.yaml`
- CLI guide：`docs/01-users/03-guides/cli-guide.md`
- MCP API reference：`docs/02-developers/03-api/66-mcp-resources-and-prompts.md`

## 🔄 如何更新本文件

- 当 discovery label、first surface、first command 或 first verb 变化时更新。
- 当 CLI/MCP help 入口变化时同步更新 linked docs/commands。
- 修改后运行 `context_compiler --validate` 和 focused pytest。

# SharedBrain Discovery Surface Model

## 1. Why this exists

SharedBrain 现在已经有 capability map、integration model、verbs taxonomy 和 operator journey 四层
SSOT，但 operator-facing surface 仍缺少一层统一的 discovery projection。结果就是：

- CLI help 用一套 prose
- MCP help 用另一套 bridge 描述
- discovery docs 只能模糊地说“先看看 capability map”

这份 discovery surface model 解决的是 **discover capability** 这一步的统一入口。

## 2. Relationship to the other SSOTs

- capability map：回答 `what exists`
- integration model：回答 `how it integrates`
- verbs taxonomy：回答 `what the operator is trying to do`
- operator journey：回答 `where discover fits in the mainline`
- discovery surface model：回答 `which doc/command/surface should be the first discovery hop`

因此 discovery surface model 是 projection layer，而不是新的 truth owner。

## 3. Projection semantics

- `discovery_label`：operator 在 discover capability 阶段看到的统一名字
- `primary_surface`：第一入口是 runtime console、CLI help、MCP help 还是 docs
- `primary_docs`：最应该打开的 canonical docs
- `primary_commands`：最小 first-hop commands
- `recommended_first_verb`：当前 discovery 语境下最合适的 operator verb
- `journey_stage`：必须落在 operator journey 允许的 canonical stage
- `integration_mode` / `trust_boundary`：直接从 integration model 投影，不允许重写

## 4. Boundary rules

1. discovery surface 可以简化说明，但不能改写 integration truth。
2. CLI/MCP help 必须把 `discover capability` 当成 first-hop 问题，而不是一串未分层的命令列表。
3. MCP discovery 必须保留 `CLI/API/core call path` 作为 fallback 语义。
4. planned capability 可以被 discover，但不能伪装成 live runtime surface。

## 5. Immediate use

这份 discovery-surface SSOT 是 Surface Convergence 子项目的第一实现切片。后续
`bin/bos_cli/help_cmd.py`、`bin/bos_cli/mcp_cmd.py`、`docs/01-users/03-guides/cli-guide.md`、
`docs/02-developers/03-api/66-mcp-resources-and-prompts.md` 都应该复用它，而不是各自生成新的
discovery 语言。
