---
Type: LeafNavigator
Status: DRAFT
Version: 1.0.0
Owner: '@Copilot'
Created: 2026-05-24
Updated: '2026-05-24'
Layer: L1
Domain: product-strategy
Summary: Design for the next Runtime Console productization slice: a shared discovery read-model feeding both discovery surface and CLI/MCP help convergence.
---

# Discovery Surface and CLI/MCP Help Convergence Design

## 🗺️ 位置与职责

本文件定义 `Runtime Console Productization for Ecosystem Control Plane` 在 Integration Model Core 之后的下一子项目设计。它聚焦两件事：

1. 建立一层 **shared discovery read-model**
2. 让 **Runtime Console discovery surface** 与 **CLI / MCP help** 同时消费这层 read-model

它不直接实现 guided operator flows，也不提前把 gate expansion 写死进 CI。

## 📁 路由表

- active program：`docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`
- parallel execution design：`docs/90-internal/archive/superpowers/specs/2026-05-24-runtime-console-parallel-execution-design.md`
- capability map SSOT：`docs/99-internal/05-wip/active/20260524-ecosystem-capability-map.yaml`
- integration model SSOT：`docs/99-internal/05-wip/active/20260524-ecosystem-integration-model.yaml`
- verbs taxonomy SSOT：`docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-verbs.yaml`
- operator journey SSOT：`docs/99-internal/05-wip/active/20260524-ecosystem-operator-journey.yaml`
- CLI guide：`docs/01-users/03-guides/cli-guide.md`
- MCP API reference：`docs/02-developers/03-api/66-mcp-resources-and-prompts.md`

## ✍️ 操作规范

- discovery/help surface 只能消费已有 SSOT，不得重新定义 capability、integration、verb 或 journey truth。
- CLI help、MCP help、CLI guide、MCP API reference 必须使用同一套 discovery language。
- MCP 继续保持 ecosystem growth surface，不得被描述成 runtime core default path。
- guided flows 要等 discovery/help 收敛后再做，避免把早期 help prose 固化成主流程。

## 🔗 依赖关系

- 依赖 capability map 提供 `what exists`
- 依赖 integration model 提供 `how it integrates`
- 依赖 verbs taxonomy 提供 `what the operator is trying to do`
- 依赖 operator journey 提供 `discover -> route -> observe -> govern/approve -> inspect` 主链
- 被后续 guided operator flows 与 gate expansion 使用

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/90-internal/archive/superpowers/specs/2026-05-24-discovery-help-convergence-design.md
```

## 📚 文档位置

- 主 program：`docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`
- 共享执行设计：`docs/90-internal/archive/superpowers/specs/2026-05-24-runtime-console-parallel-execution-design.md`
- CLI surface truth：`docs/01-users/03-guides/cli-guide.md`
- MCP surface truth：`docs/02-developers/03-api/66-mcp-resources-and-prompts.md`

## 🔄 如何更新本文件

- 当 discovery read-model 的字段、scope 或 surface boundaries 变化时更新。
- 当 Runtime Console discovery 与 CLI/MCP help 的并行关系变化时更新。
- 修改后运行 `context_compiler --validate`。

## 1. Problem statement

Integration Model Core 已经完成，当前 SharedBrain 有四层可复用真相：

1. capability map
2. integration model
3. verbs taxonomy
4. operator journey

但 operator-facing discovery/help 还没有统一消费它们。

当前 repo 的现实状态是：

- `bin/bos_cli/help_cmd.py` 仍以 hardcoded command groups 和 quick-start prose 为主
- `bin/bos_cli/mcp_cmd.py` 的帮助信息独立描述 MCP surface
- `docs/01-users/03-guides/cli-guide.md` 是 CLI reference truth，但尚未与 MCP help/SSOT 做统一 read-model 投影
- `docs/02-developers/03-api/66-mcp-resources-and-prompts.md` 已明确定义 MCP 最小旅程和 fallback posture，但与 CLI help 没有统一的 operator discovery language
- operator journey 的 `discover_capability` 已经存在，但尚未对应一份明确的 discovery-surface artifact

如果直接修改 help 或 surface，而不补一层 shared read-model，最可能出现的新债务是：

1. CLI help 发明一套 verb/journey 术语
2. MCP help 发明另一套 integration posture
3. Runtime Console discovery doc 再发明第三套 capability entry 解释

## 2. Scope and desired outcome

本子项目的目标不是“把所有 surface 一次做完”，而是交付一个最小可复用的 surface convergence foundation：

1. 定义 machine-readable **discovery read-model**
2. 给出 discovery companion doc
3. 让 CLI/MCP help 与文档入口改为消费该 read-model
4. 为后续 guided operator flows 提供稳定上游

成功状态：

- operator 在 discovery/help surface 上看到的 capability、verb、journey、integration boundary 语言一致
- `discover_capability` 不再只是抽象 stage，而是有明确的 doc/help/read-model 落点
- CLI help 与 MCP help 都能说明 “什么时候走 core path，什么时候只是 ecosystem growth surface”

非目标：

- 不在本轮实现 guided operator flows
- 不在本轮扩写 CI/workflow gate expansion
- 不把 discovery/help 直接做成全量 UI 或 Dashboard 重构

## 3. Approaches considered

### Approach A — Shared discovery read-model first **(recommended)**

先补一份新的 discovery read-model SSOT，再由 discovery docs 与 CLI/MCP help 共同消费。

**优点**

- 单一 truth source，最符合 SSOT-first 节奏
- 后续 guided flows 可以直接复用
- 降低 CLI help 和 MCP help 分叉的风险

**缺点**

- 第一阶段更偏 model/doc 收敛，而不是立刻的 CLI 行为变化

### Approach B — CLI/MCP help first

直接改 `help_cmd.py`、`mcp_cmd.py`、CLI guide、MCP API reference，让用户先看到帮助文本收敛。

**优点**

- 变化更快可见

**缺点**

- 很容易把 help prose 变成第二套 truth
- 之后 discovery surface 仍需要倒推 read-model

### Approach C — Discovery doc first

先写 Runtime Console discovery doc，再让 CLI/MCP help 追随它。

**优点**

- 更贴近“产品 surface”叙事

**缺点**

- 如果 discovery doc 没有 machine-readable projection，CLI/MCP help 最终仍要各自翻译

## 4. Chosen design

选择 **Approach A — Shared discovery read-model first**。

默认假设：用户未在线确认时，继续沿用此前并行执行设计的推荐路径。

### 4.1 New truth object

引入新的 machine-readable artifact：

- `docs/99-internal/05-wip/active/20260524-ecosystem-discovery-surface.yaml`

这不是第五份“泛化真相”，而是前四份 SSOT 的 **operator-facing projection**。它回答的问题是：

- 这个 capability 在 discovery 阶段怎样被看见？
- 它的 recommended first verb 是什么？
- operator 的 canonical first surface 是 CLI、doc、MCP 还是 runtime-console-oriented route？
- 关联的 integration boundary、journey stage、evidence anchor 是什么？

推荐最小字段：

- `capability_id`
- `discovery_label`
- `summary`
- `primary_surface`
- `primary_docs`
- `primary_commands`
- `recommended_first_verb`
- `journey_stage`
- `integration_mode`
- `trust_boundary`
- `status`

字段来源约束：

- `capability_id` / `status` 来自 capability map
- `integration_mode` / `trust_boundary` 来自 integration model
- `recommended_first_verb` 来自 verbs taxonomy
- `journey_stage` 必须固定为 operator journey 中的 canonical stage

### 4.2 Discovery companion

新增 companion：

- `docs/20-architecture/48-discovery-surface-model.md`

职责：

- 解释 discovery read-model 为什么存在
- 说明 projection 与上游 4 份 SSOT 的关系
- 明确 discovery surface 只是 operator-facing read-model，不是新的 runtime truth owner

### 4.3 Surface convergence targets

第一轮实现只收敛最关键的 6 组文件：

1. `docs/99-internal/05-wip/active/20260524-ecosystem-discovery-surface.yaml`
2. `docs/20-architecture/48-discovery-surface-model.md`
3. `docs/01-users/03-guides/cli-guide.md`
4. `docs/02-developers/03-api/66-mcp-resources-and-prompts.md`
5. `bin/bos_cli/help_cmd.py`
6. `bin/bos_cli/mcp_cmd.py`

辅助接线文件：

7. `bin/bos_cli/main.py`
8. `docs/50-reference/cheat-sheets/cli-commands.md`
9. `docs/03-operations/README.md`
10. focused tests under `tests/unit/`

### 4.4 Boundary rules

1. `help_cmd.py` 只能显示 discovery projection，不直接变成 capability/integration truth 源。
2. MCP help 必须保留 “MCP 是 bounded growth surface，不是 runtime core default path”。
3. CLI cheat sheet 只能承接 canonical wording，不额外发明一套 short alias semantics。
4. `discover_capability` stage 要回指 discovery surface model，而不是只回指泛化 onboarding 文档。

## 5. Data flow

目标数据流：

```text
capability map
    + integration model
    + verbs taxonomy
    + operator journey
        -> discovery surface model
            -> CLI guide
            -> CLI help output
            -> MCP API/help narrative
            -> cheat sheet / ops routing hints
```

这里的 discovery surface model 是 projection layer，不反向写回上游 SSOT。

## 6. Testing strategy

最小测试组合：

1. 新增 focused doc/SSOT guard，例如 `tests/unit/test_discovery_surface_model.py`
2. 断言 discovery model 至少覆盖：
   - `sharedbrain.runtime_kernel`
   - `kos.semantic_retrieval`
   - `gateway.ingress_routing`
   - `bos-skill-cli.skill_packaging`
3. 断言 CLI guide、MCP API reference、CLI help targets 共同出现同一批 discovery words
4. 断言 `discover_capability` stage 和 discovery model 互相路由

实现阶段再补的行为测试：

- `help_cmd.py` 输出是否引用统一 wording
- `bos mcp --help` / `bos help mcp` 是否与 MCP reference 对齐

## 7. Parallel execution plan after this spec

一旦这份 spec 被确认，建议拆成两个并行 implementation lanes，但都依赖同一 discovery model：

- Lane B1: discovery model + companion + routers + focused tests
- Lane B2: CLI/MCP help convergence on top of that discovery model

这样可以并行，但不会出现两条 lane 各自发明 discovery truth。

## 8. Immediate next step

下一步不是直接写实现，而是：

1. 基于本 spec 写 implementation plan
2. 把 discovery model 定成第一任务
3. 再拆出 CLI/MCP help convergence 的并行任务

这能保证下一轮迭代继续保持 **truth first, surfaces second, guidance third, gates last** 的节奏。
