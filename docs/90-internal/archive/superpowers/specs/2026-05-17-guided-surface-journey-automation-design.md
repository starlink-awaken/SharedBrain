---
Type: LeafNavigator
Status: DRAFT
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-05-17'
Authority: docs/AGENTS.md
Layer: L3
Domain: docs/superpowers/specs
Summary: Design draft for turning the new federation/approval/knowledge guide surfaces into actionable doctor/checklist journeys.
Tags:
  - cli
  - productization
  - journey
  - diagnostics
  - onboarding
  - design
---

# Guided Surface Journey Automation UX Design

## 🗺️ 位置与职责

本文件用于冻结下一轮 CLI 产品化设计边界。  
上一轮已经把 `federation`、`approval`、`knowledge` 三条入口做成了 **可读 guide**；这一轮要解决的问题是：**读完 guide 以后，用户如何知道自己现在是否 ready，以及下一步到底该执行哪条命令。**

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|---|---|---|
| `docs/90-internal/archive/superpowers/specs/2026-05-17-guided-surface-journey-automation-design.md` | 本设计草案 | 需要确认“guide → doctor/checklist”产品化边界时 |
| `bin/bos_cli/federation.py` | federation 当前 CLI 入口 | 需要查看 `guide/status/connect/ping` 现状时 |
| `bin/bos_cli/approval.py` | approval 当前 CLI 入口 | 需要查看 `guide/pending/show/submit` 现状时 |
| `bin/bos_cli/knowledge.py` | knowledge 当前 CLI 入口 | 需要查看 `guide/stats/health/history` 现状时 |
| `bin/bos_cli/memory.py` | 记忆查询第一跳 | 需要确认 knowledge 路由如何从 `memory query` 回指时 |
| `docs/03-operations/federation-productization-profile.md` | federation operator narrative | 需要对齐 tier / rollout / rollback 叙事时 |
| `docs/01-users/03-guides/cli-guide.md` | CLI 命令面总览 | 需要对齐 discoverability 入口时 |

## Problem

当前的 guided entry 已经能回答：

1. 这条路径是什么（`guide`）
2. 什么时候应该选它（choose-when）
3. 第一跳应该看哪个命令或文档

但它还不能回答更关键的产品问题：

1. **我现在是否 ready？**
2. **哪一个前置条件阻塞了我？**
3. **我下一条最应该执行的命令是什么？**

这意味着入口虽然已经“可读”，但还没有形成真正的 **actionable product surface**。  
用户仍然需要自己把 guide、docs、health、approval、memory/knowledge surface 手工拼起来。

## Assumption

由于用户当前离线，本设计默认收敛到一个高杠杆方向：  
**把新引入的 guide surface 进一步推进为 read-only journey automation（doctor/checklist/next-step），而不是继续扩 persona 包装或 dashboard。**

如果用户回来后希望改成 persona packaging 或 visibility dashboard，这份 spec 可以作为备选，不要求当前直接实现。

## Design goals

1. 把 `guide` 从“解释入口”推进到“可判断下一步”的产品面
2. 保持 **只读、离线优先、无副作用**
3. 让 `federation`、`approval`、`knowledge` 三条路径共享相似的 doctor/checklist 语言
4. 对每条路径都输出：
   - 当前状态
   - blockers / missing prerequisites
   - next suggested command
   - fix hint
5. 尽量复用现有 truth stack、现有 CLI surface 和现有 docs，不引入新的“大一统 router”

## Non-goals

本轮设计 **不** 包含：

1. 交互式 wizard / TUI / browser UI
2. 自动执行任何 side-effectful 命令
3. 自适应 telemetry / history personalization
4. 改写 runtime core 默认路径
5. 新增一个抽象过度的“万能 journey 平台”

## Approaches considered

### Option A — 在现有 surface 上新增 `doctor` / checklist 子命令（**Recommended**）

在 `federation`、`approval`、`knowledge` 各自已有的命令组内，新增 read-only `doctor` 子命令，并让它们共享相似的输出 contract。

**Pros**

- 用户不需要学习新的顶层入口
- 与刚完成的 `guide` 形成自然递进：`guide -> doctor -> next command`
- 可以按 surface 复用现有 runtime probes 和 docs truth

**Cons**

- 三条命令面都要各自补一层 doctor 逻辑
- 需要控制 contract 一致性，避免 wording drift

### Option B — 新增统一的 `bos journey` 路由器

增加一个新的顶层 router，统一承载 `federation/approval/knowledge` 的 readiness 和 next-step。

**Pros**

- 形式上最统一
- 后续扩新 surface 时入口明确

**Cons**

- 会和已经存在的 `ecosystem` / `federation` / `approval` / `knowledge` 入口形成职责重叠
- 用户仍要先学一个新的 meta-surface
- 对当前代码库而言抽象过早

### Option C — 只补 docs checklist，不新增 CLI doctor

继续在 narrative docs 里补 checklist 和 next-step tables。

**Pros**

- 改动最小
- 不新增 CLI contract

**Cons**

- 无法解决 CLI-first 产品面的 readiness 缺口
- 仍然要求用户自己手工跨文档拼下一步

## Selected design

选择 **Option A**。

下一轮只做一个清晰切片：  
**把 `guide` 进一步升级成 `guide + doctor` 的双层产品面。**

具体上：

1. `guide` 继续负责“为什么走这条路径”
2. `doctor` 负责“我现在能不能走、卡在哪、下一步做什么”
3. 所有 doctor 输出都遵守同一套最小 contract

## UX shape

### Federation

新增：

```bash
bos federation doctor
```

它回答：

1. 当前是否满足 `single-node` baseline 的最小前置条件
2. 是否缺少 node identity / config / proof / docs route
3. 下一条建议命令是什么（通常是 `bos health`、`bos pulse --follow --metrics --slo` 或继续阅读 promotion profile）

### Approval

新增：

```bash
bos approval doctor [--proposal-id <id>]
```

它回答：

1. daemon 是否可达
2. 当前是否存在 pending proposal
3. 如果传入 `proposal_id`，该 proposal 是否缺字段、scope 是否明确、下一步应该 `show` 还是 `submit`

### Knowledge

新增：

```bash
bos knowledge doctor [--goal <goal>]
```

它回答：

1. 当前更适合先走 `memory query` 还是 `knowledge health`
2. warm/cold/graph 相关数据是否可读
3. 当前 goal 下最合适的 next command 是什么

## Shared doctor contract

文本模式统一建议包含：

1. **Status**
2. **Ready checks**
3. **Blocking findings**
4. **Next suggested command**
5. **Fix hint**

JSON 模式统一建议字段：

1. `journey`
2. `status` (`pass` / `warn` / `fail`)
3. `ready_checks`
4. `blocking_findings`
5. `next_suggested_command`
6. `fix_hint`

其中：

- `ready_checks` 是已经满足的前置条件
- `blocking_findings` 是阻止用户进入下一步的缺口
- `fix_hint` 必须直接告诉用户先补什么，不给模糊建议

## Data model strategy

本轮 **不新增新的 canonical truth artifact**。

原因：

1. `federation` 已有 productization profile 与 rollback/readiness docs
2. `approval` 的 readiness 主要来自 runtime proposal payload 与已有 scope ladder
3. `knowledge` 的 readiness 主要来自本地可读性与当前 CLI surface

因此 doctor/checklist 首轮应优先：

1. 复用现有 truth / docs / runtime probe
2. 在 CLI 层做轻量 payload 聚合
3. 只有当 wording drift 开始重复出现时，再提炼统一 truth artifact

## Component design

### `bin/bos_cli/federation.py`

- 新增 `doctor` subcommand
- 复用 `guide` 的 single-node 默认语义
- 检查本地 identity/config/proof/docs route

### `bin/bos_cli/approval.py`

- 新增 `doctor` subcommand
- 复用 `guide` 的 canonical command copy
- 聚合 daemon reachability / pending proposal / required_fields completeness

### `bin/bos_cli/knowledge.py`

- 新增 `doctor` subcommand
- 复用 `guide` 的 goal routing
- 聚合 graph availability / import health / recommended first command

### Shared presentation

建议新增一个小型 shared presenter/helper（或在三个 presenter 中保持完全一致的 output order），避免三条 doctor surface 再次漂移。

## Error handling

1. 保持只读：doctor 不自动执行 side-effectful route
2. 若依赖不可达，不吞错误，而是转成明确 blocker
3. `status=warn` 仅用于“可继续但应注意”的情形
4. `status=fail` 只在下一步不可安全继续时使用

## Testing strategy

最小验证闭环：

1. `tests/unit/bin/test_federation_cli.py`
   - parser registers `doctor`
   - text output shows `status` / `next suggested command`
2. `tests/unit/bin/test_approval_cli.py`
   - parser registers `doctor`
   - proposal blocker path gives `fix_hint`
3. `tests/unit/bin/test_knowledge_cli.py`
   - parser registers `doctor`
   - goal-based output chooses the right next command
4. `tests/unit/test_public_docs_quality.py`
   - `help` / `cli-guide` / ops guide surface the new doctor commands

## Rollout plan

建议顺序：

1. federation doctor
2. approval doctor
3. knowledge doctor
4. help/docs regression sync

理由：

- federation 最接近当前 capability radar 的 remaining gap
- approval 第二，因为它最能提升 non-expert governance UX
- knowledge 第三，因为它依赖前两轮已经形成的 route chooser 语义

## Success criteria

如果本轮完成，用户应该可以用 CLI 直接回答：

1. 我为什么走这条路径（`guide`）
2. 我现在能不能安全地往下走（`doctor`）
3. 我缺什么、下一条命令是什么（`fix_hint` + `next_suggested_command`）

这会把当前产品从“入口存在”进一步推进到“入口可判断、可继续前进”。

## ✍️ 操作规范

- 本页只定义下一轮 `guide -> doctor/checklist` 的设计边界，不直接充当 implementation plan。
- 设计默认保持只读、离线优先、无副作用，不把 doctor 变成 side-effectful wizard。
- 如果后续发现 wording drift 严重，再评估是否需要新增 canonical truth artifact；首轮不预先抽象。

## 🔗 依赖关系

- 当前入口：`bin/bos_cli/federation.py`、`bin/bos_cli/approval.py`、`bin/bos_cli/knowledge.py`
- 现有 narrative：`docs/03-operations/federation-productization-profile.md`、`docs/01-users/03-guides/cli-guide.md`
- 上一轮成果：`docs/superpowers/plans/2026-05-17-guided-surface-usability-wave.md`
- session context：`docs/superpowers/plans/2026-05-17-guided-surface-journey-automation.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/90-internal/archive/superpowers/specs/2026-05-17-guided-surface-journey-automation-design.md
```

## 📚 文档位置

- 本设计草案：`docs/90-internal/archive/superpowers/specs/2026-05-17-guided-surface-journey-automation-design.md`
- 相关实现计划（上一轮）：`docs/superpowers/plans/2026-05-17-guided-surface-usability-wave.md`

## 🔄 如何更新本文件

- 若下一轮焦点从 `journey_automation` 改为 `persona_packaging` 或 `visibility_dashboard`，应显式改写 `Assumption` 与 `Selected design`。
- 若 doctor contract 字段发生变化，必须同步修改 `Shared doctor contract` 与 `Testing strategy`。
- 修改后重新运行本页列出的结构校验。
