---
Type: LeafNavigator
Status: DRAFT
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-05-17'
Authority: docs/AGENTS.md
Layer: L3
Domain: docs/superpowers/specs
Summary: Design draft for adding a recommendation-first ecosystem CLI flow that helps users choose plugin, mcp, federation, or the runtime core path.
Tags:
  - ecosystem
  - onboarding
  - recommendation
  - cli
  - design
---

# Ecosystem Surface Recommendation UX Design

## 🗺️ 位置与职责

本文件用于冻结 `bos ecosystem` 下一轮体验优化的设计边界。  
这一轮不再回答“选了 surface 之后下一步做什么”，而是更上游地回答：**我现在到底该选 plugin、mcp、federation，还是根本不该离开 runtime core。**

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|---|---|---|
| `docs/90-internal/archive/superpowers/specs/2026-05-17-ecosystem-surface-recommendation-design.md` | 本设计草案 | 需要确认 recommendation slice 边界时 |
| `bin/bos_cli/ecosystem_cmd.py` | 当前 ecosystem CLI 入口 | 需要查看 list/show/doctor 已有职责时 |
| `docs/04-releases/_truth/ecosystem-surface-manifest.json` | per-surface onboarding source-map | 需要读取每个 surface 的 starter / rollback / readiness / guidance 时 |
| `docs/01-users/03-guides/role-ecosystem-packaging.md` | 当前 human-facing choose-when narrative | 需要对齐 CLI recommendation 与 narrative guidance 时 |
| `docs/04-releases/_truth/ecosystem-adoption-gate.json` | rollout posture | 需要表达 adoption / maturity boundary 时 |
| `docs/04-releases/_truth/ecosystem-operator-readiness.json` | readiness posture | 需要表达 operator-facing trust threshold 时 |

## Problem

`bos ecosystem` 现在已经能回答：

1. 有哪些 surface（`list`）
2. 某个 surface 的 onboarding card 长什么样（`show`）
3. 某个 onboarding packet 是否可信（`doctor`）

但它还不能回答第一次进入时最关键的问题：

1. **我该不该离开 runtime core？**
2. **如果要离开，应该选 plugin、mcp 还是 federation？**
3. **为什么推荐这个，而不是另外两个？**

当前这些答案分散在 narrative docs 和 table 里，CLI 还没有把它们组织成一个真正的决策入口。  
这意味着产品虽然已经更“可用”，但还没有真正形成 **decision-first UX**。

## Assumption

本设计基于一个默认假设：  
**在用户离线的情况下，下一轮优先级选择 `surface_recommendation`，而不是继续深化 diagnostics 或 starter handoff。**

如果用户回来后改选别的方向，这份 spec 可以废弃或拆分，不要求当前直接进入实现。

## Design goals

1. 让 CLI 直接回答 “我该选哪个 surface？”
2. 把 `runtime core` 也纳入 recommendation 结果，而不是假设用户一定应该进入 ecosystem
3. 给出推荐理由、明确不推荐理由、以及下一条建议命令
4. 保持离线优先、只读、无副作用
5. 保持现有 manifest 仍负责 per-surface onboarding，不让 recommendation 逻辑把它重新膨胀成万能 truth

## Non-goals

本轮设计 **不** 包含：

1. 交互式 wizard / TUI / browser UI
2. 自动执行 smoke commands 或 starter scaffolding
3. 基于 telemetry / usage history 的动态推荐
4. 重新设计 `show` / `doctor` 的核心 contract
5. 把 recommendation 做成自由文本问答 agent

## Approaches considered

### Option A — 新增 `bos ecosystem recommend`，并引入独立 decision rubric（**Recommended**）

增加一个新的 recommendation subcommand，并新增一份 machine-readable decision rubric，用来表达：

1. 哪些 use-case 对应哪个 surface
2. 哪些条件下应该继续留在 runtime core
3. 每个推荐的 rationale / cautions / next command

**Pros**

- recommendation 是新职责，单独成命令最清晰
- 可以把 `runtime_core` 作为合法 outcome，而不污染 `VALID_SURFACES`
- 决策逻辑是 cross-surface 语义，单独 truth 比继续塞进 manifest 更清晰

**Cons**

- 命令面会再长一点
- 需要新增一份 truth artifact

### Option B — 继续强化 `list`，让 `list --for <intent>` 返回推荐结果

不新增命令，而是在 `list` 上增加筛选 / 推荐参数。

**Pros**

- 入口数不变
- 与现有 surface list 比较关系更近

**Cons**

- `list` 会同时承担 catalog 和 decision engine 两种职责
- 参数会变得更难理解，help 也更容易膨胀

### Option C — 只增强 docs，不做 CLI recommendation

继续把 choose-when 判断放在 `role-ecosystem-packaging.md` 与 landing docs 中。

**Pros**

- 改动最小
- 没有新的 CLI contract

**Cons**

- 不能解决 CLI-first onboarding 的决策缺口
- 仍然要求用户自己从 narrative 里拼判断

## Selected design

选择 **Option A**。

下一轮只做一个清晰切片：**新增 `bos ecosystem recommend`，把 ecosystem decision-first UX 产品化。**

核心原则：

1. per-surface onboarding 继续留在 manifest / show
2. cross-surface decision logic 使用单独的 `decision rubric`
3. recommendation 输出必须同时包含：
   - recommended target
   - rationale
   - why-not / caution
   - next suggested command

## UX shape

### 新命令

新增：

```bash
bos ecosystem recommend --use-case <use_case>
```

第一轮只支持有限、明确的 use-case catalog，不做自由文本解析。

建议第一批 use cases：

1. `local_extension`
2. `external_bridge`
3. `topology_rollout`
4. `stay_core`

### 输出结构

文本模式建议输出顺序：

1. **Recommendation**
   - `plugin` / `mcp` / `federation` / `runtime_core`
2. **Choose this when**
   - 一句话总结推荐原因
3. **Why not the others**
   - 1-2 条明确的 boundary / anti-fit
4. **Rollout posture**
   - adoption class / readiness cue
5. **Next suggested command**
   - 通常是 `bos ecosystem show <surface>` 或返回 core route hint

JSON 模式建议字段：

1. `use_case`
2. `recommended_target`
3. `recommended_surface`（若目标是 runtime core，可为 `null`）
4. `rationale`
5. `why_not`
6. `rollout_posture`
7. `next_suggested_command`

## Data model strategy

本轮推荐新增：

- `docs/04-releases/_truth/ecosystem-decision-rubric.json`

而不是继续扩展 `ecosystem-surface-manifest.json`。

理由：

1. manifest 负责 **per-surface onboarding contract**
2. recommendation 是 **cross-surface decision logic**
3. `runtime_core` 不是一个 ecosystem surface，但它必须成为 recommendation outcome

如果强行把 recommendation 逻辑塞进 manifest，会出现两个问题：

1. manifest 被迫承载 runtime core 的对照逻辑
2. per-surface source-map 与 cross-surface decision logic 混在一起，边界反而更差

## Proposed decision rubric shape

建议结构：

```json
{
  "artifact": "ecosystem-decision-rubric",
  "version": 1,
  "runtime_core_default_path": "CLI -> daemon / control plane -> BOS-URI routing -> execution / swarm / workers",
  "use_cases": {
    "local_extension": {
      "recommended_target": "plugin",
      "rationale": "Use plugin for local package-style extension flows with explicit lifecycle control.",
      "why_not": [
        "mcp is a bridge, not the fastest local packaging path",
        "federation is about topology promotion, not local extension packaging"
      ],
      "rollout_posture": "Start with a bounded pilot and keep fallback to the core task/call route.",
      "next_suggested_command": "bos ecosystem show plugin"
    }
  }
}
```

其中：

- `recommended_target` 允许值：
  - `plugin`
  - `mcp`
  - `federation`
  - `runtime_core`

## Component design

### 1. CLI shape

在 `bin/bos_cli/ecosystem_cmd.py` 中新增：

- `recommend` subparser
- `--use-case` 参数（第一轮必填）

不新增新的 top-level command，继续保持 `bos ecosystem` 作为统一入口。

### 2. Loading boundary

建议新增一个小的 loader/helper：

- 读取 `ecosystem-decision-rubric.json`
- 校验 `use_case`
- 若 recommendation target 是 surface，则允许复用现有 manifest/adoption/readiness truths 去 enrich posture

### 3. Presentation boundary

沿用现在的 presenter 思路，把 recommendation 文本渲染放到独立函数，而不是堆回 `handle_ecosystem()`。

## Data flow

### `recommend --use-case <use_case>`

1. 读取 decision rubric
2. 找到对应 use-case packet
3. 若推荐目标是 surface：
   - 读取 manifest + adoption + readiness 做 posture enrich
4. 若推荐目标是 runtime core：
   - 直接输出 runtime core default path 和 stay-core rationale
5. 输出 recommendation card

## Error handling

1. **Unknown use case**
   - 显式报错并列出允许值
2. **Rubric missing required keys**
   - governance validator 应 fail-close
3. **Rubric points to unknown surface**
   - validator 直接失败
4. **Runtime core recommendation incorrectly mapped as surface**
   - validator 直接失败

## Testing strategy

最小测试集建议：

1. `tests/unit/bin/test_ecosystem_cmd.py`
   - `recommend` parser 注册
   - `recommend --use-case local_extension --json`
   - `recommend --use-case stay_core`
   - unknown use case rejection
2. `tests/unit/scripts/test_governance_gate_scripts.py`
   - decision rubric 结构校验
   - invalid recommended target rejection
3. 新增或扩展 ecosystem truth baseline tests
   - 确保 rubric 覆盖所有 use cases
4. `tests/unit/test_public_docs_quality.py`
   - docs 中暴露 recommendation 命令与 use-case catalog

## File-level scope

预期下一轮实现会触碰：

1. `docs/04-releases/_truth/ecosystem-decision-rubric.json`
2. `scripts/governance/validate_ecosystem_truths.py`
3. `bin/bos_cli/ecosystem_cmd.py`
4. `bin/bos_cli/ecosystem_presenter.py`
5. `tests/unit/bin/test_ecosystem_cmd.py`
6. `tests/unit/scripts/test_governance_gate_scripts.py`
7. 视实现而定：
   - `tests/unit/test_public_docs_quality.py`
   - `docs/01-users/03-guides/role-ecosystem-packaging.md`
   - `demos/examples/ecosystem/README.md`

## Validation commands

```bash
python3 -m pytest \
  tests/unit/bin/test_ecosystem_cmd.py \
  tests/unit/scripts/test_governance_gate_scripts.py \
  tests/unit/test_public_docs_quality.py \
  -q --override-ini="addopts=" --tb=no

python3 scripts/governance/validate_ecosystem_truths.py --truth-dir docs/04-releases/_truth --strict --format text
ruff check bin/bos_cli/ecosystem_cmd.py bin/bos_cli/ecosystem_presenter.py tests/unit/bin/test_ecosystem_cmd.py
```

## Scope check

这仍然是一个单波次、decision-first 的 bounded slice：

- 只回答“该选哪条路径”
- 不进入自动化执行
- 不引入新 UI 形态
- 不改 runtime core ownership

因此它适合作为 guided next-step UX 之后的自然下一轮。

## ✍️ 操作规范

- recommendation 必须允许输出 `runtime_core`
- 推荐结果必须同时给出 why-not / caution，而不是只给 yes
- 不允许把 recommendation 讲成绝对自动决策；它是 bounded guidance，不是强制调度

## 🔗 依赖关系

- 依赖于：`ecosystem-surface-manifest.json`、`ecosystem-adoption-gate.json`、`ecosystem-operator-readiness.json`、新增 `ecosystem-decision-rubric.json`
- 被依赖于：下一轮 ecosystem decision-first UX 实现与回归测试

## ✅ 验证与测试

- 设计阶段：确认 recommendation logic 与 per-surface onboarding 没有职责混淆
- 实现阶段：重点验证 unknown use case、runtime core outcome、surface posture enrich、docs 路由一致性

## 📚 文档位置

- 当前 CLI surface：`bin/bos_cli/ecosystem_cmd.py`
- human-facing choose-when narrative：`docs/01-users/03-guides/role-ecosystem-packaging.md`
- current per-surface source-map：`docs/04-releases/_truth/ecosystem-surface-manifest.json`

## 🔄 如何更新本文件

- 如果用户最终改选 `trust diagnostics++` 或 `starter handoff UX`，不要硬改本 spec，直接新建对应 spec
- 如果继续本方向，优先控制 use-case catalog，不要一开始就做自由文本 recommendation engine
