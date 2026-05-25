---
Type: LeafNavigator
Status: DRAFT
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-05-17'
Authority: docs/AGENTS.md
Layer: L3
Domain: docs/superpowers/specs
Summary: Design draft for turning the task submit/list/status/results flow into a clearer guided CLI journey.
Tags:
  - cli
  - task
  - ux
  - journey
  - onboarding
  - design
---

# Task Journey UX Design

## 🗺️ 位置与职责

本文件用于冻结 `bos task` 下一轮产品化边界。  
目标不是新增一层 runtime，而是把已经可用的 `submit -> list/status -> results` 主链，提升成更像“顶级 CLI 工具”的 guided journey。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|---|---|---|
| `docs/90-internal/archive/superpowers/specs/2026-05-17-task-journey-ux-design.md` | 本设计草案 | 需要确认 task journey UX 范围时 |
| `bin/bos_cli/task_cmd.py` | task CLI 入口 | 需要查看 submit/list/status/watch 当前行为时 |
| `bin/bos_cli/help_cmd.py` | CLI help / quick-start 入口 | 需要对齐 discoverability 时 |
| `docs/01-users/03-guides/cli-guide.md` | CLI narrative contract | 需要让文档与 CLI 输出一致时 |
| `docs/01-users/01-getting-started/03-first-task.md` | first task narrative | 需要对齐第一次提交任务后的 follow-up guidance 时 |
| `tests/integration/test_bos_cli_contracts.py` | live daemon / task flow contract | 需要锁住 `submit/list/status/results` 真实行为时 |
| `tests/integration/test_cli_journey.py` | CLI journey regression | 需要锁住 help / onboarding 主链时 |

## Problem

`bos task` 已经是 runtime main chain 的核心入口，但当前体验仍偏“命令可用”，而不是“路径清晰”：

1. `bos task submit` 成功后只返回 `Task ID`，对第一次进入的用户来说，下一步仍需要回忆文档
2. `bos task list`、`bos task status`、`bos results list/show` 各自可用，但缺少统一的 action-oriented guidance
3. help / quickstart / guide 文档里已经隐含了 `submit -> list -> status -> results`，CLI 自身却没有把这条路径显式讲出来
4. 离线场景、daemon 离线场景、任务未完成场景的“下一步建议”目前不够一致

换句话说：**task 主链已经稳定，但还没有被组织成一个真正清晰的产品旅程。**

## Assumption

本设计基于一个默认假设：  
**用户在“继续下一轮”时，接受把下一轮聚焦到 `Task Journey UX Slice`，而不是转向 ecosystem automation 或 operator adoption view。**

如果用户后续改选其他方向，这份 spec 可以暂停，不要求当前直接进入实现。

## Design goals

1. 让 `bos task submit` 在成功后明确回答“下一步该执行哪条命令”
2. 让 `task list` / `task status` / `results` 形成一条更连续的 guided path
3. 保持离线优先和边界诚实：不把 `task list`、`results`、daemon reachability 说成比实际更强
4. 不新增新的 runtime orchestration 逻辑，只优化 CLI journey 与 presentation
5. 让 docs / help / CLI 输出对同一条 task journey 使用更一致的话术

## Non-goals

本轮设计 **不** 包含：

1. 新增复杂 daemon API 或 worker orchestration 行为
2. 引入新的 dashboard/TUI/browser UI
3. 自动执行 `status` / `results` follow-up 命令
4. 新增一个独立的 `bos task guide` / `bos task doctor` 命令面
5. 重新定义 task persistence / result storage contract

## Approaches considered

### Option A — 强化现有 `submit/list/status/results` 输出，把 journey guidance 内聚进去（**Recommended**）

保留现有命令面不变，只把输出结构升级为更明确的 “what happened / what to do next”。

**Pros**

- 不新增命令，学习成本最低
- 与现有 docs 主链天然一致
- 可以复用最近已经打稳的 live task flow contract

**Cons**

- `task_cmd.py` 的 presentation 责任会更重，需要控制边界

### Option B — 新增 `bos task guide` 或 `bos task doctor`

专门加一个新子命令来解释 task journey。

**Pros**

- 概念上更显式
- 未来可继续加 richer diagnostics

**Cons**

- 会继续扩 CLI 面
- 当前 `task` 已有 submit/list/status/results，多一层 guide 容易让用户困惑
- 这轮主要问题是反馈不清晰，不是命令缺失

### Option C — 只更新 help/docs，不动 CLI 输出

继续靠 `help`、`quickstart`、`first-task` 文档解释 journey。

**Pros**

- 改动最小
- 风险低

**Cons**

- 无法解决 CLI-first 体验问题
- 用户在终端里仍然拿不到即时的下一步 guidance

## Selected design

选择 **Option A**。

下一轮只做一个清晰切片：  
**把 `bos task` 现有命令面升级成一个更连贯的 guided journey，而不是新增命令。**

核心原则：

1. 命令保持不变
2. 成功/失败/空态都必须给出 action-oriented next step
3. CLI 输出优先，docs/help 同步跟上

## UX shape

### `bos task submit`

成功后输出建议分成三层：

1. **What happened**
   - Task ID
   - 当前 phase / progress（如果已知）
2. **What to do next**
   - `bos task status <task_id>`
   - `bos task list`
   - 如果结果已经可读，再指向 `bos results show <task_id>`
3. **When things go wrong**
   - daemon unreachable 时明确建议 `bos daemon start` / `bos doctor`
   - headless 模式继续保持当前快速本地执行心智，不和 daemon path 混淆

### `bos task list`

按三种状态输出一致的 next-step guidance：

1. **空列表**
   - 明确告诉用户先用 `bos task submit --intent ... --yes`
2. **有任务**
   - 表格/JSON 维持当前 contract
   - 文本模式在列表后补一句：选一个 task id 去 `bos task status <id>`
3. **daemon 离线**
   - 保持诚实边界：只说明远端任务历史不可用，并提示如何恢复

### `bos task status`

根据 task 状态映射出不同 next step：

1. **Pending / Queued**
   - 下一步：稍后重试 `bos task status <id>` 或用 `bos task list` 看整体队列
2. **Running / In progress**
   - 下一步：继续看 `status`，如需看整体活跃度则转 `bos pulse --limit 10`
3. **Completed**
   - 下一步：`bos results show <id>`，如需横向看结果再用 `bos results list`
4. **Failed / Error**
   - 下一步：先看 `bos results show <id>` 或回到 `bos task list` 选其他任务

如果 task 不存在，错误提示继续保留 “先跑 `bos task list` 挑一个有效 ID” 这种 action-first hint。

### `bos results list/show`

本轮不改底层结果 contract，但在文本模式上与 task journey 对齐：

1. `results list` 强调它是 task 完成后的下一跳
2. `results show <id>` 强调它对应 `task status` 中的 completed/failed follow-up

## Data / contract strategy

本轮 **不新增新的 truth artifact**。

原因：

1. task journey 是 runtime core CLI surface，不像 ecosystem 那样需要单独 truth packet
2. 所需变化主要是 presentation 与 docs/help 同步，而不是新增一份 machine-readable source-map
3. 任务状态与结果来源已经有现成 contract，本轮只做 UX 层的“下一步组织”

## Component design

### 1. `task_cmd.py` presentation helper

推荐在 `bin/bos_cli/task_cmd.py` 内增加小型 presenter helper，而不是立刻拆一个新命令模块。

建议边界：

1. **data normalization**
   - 继续兼容 live daemon 可能返回的双层 success envelope
2. **next-step formatting**
   - 统一成功、空态、错误态的 next-step 文案
3. **status-to-guidance mapping**
   - 把 task status -> recommended next command 收敛到一个小 helper

如果实现过程中 `task_cmd.py` 明显继续膨胀，再考虑拆出 `task_presenter.py`；本轮不强制。

### 2. `help_cmd.py` quick-start sync

`bos help` 的 quick-start / group view 应把 task 主链表达得更像一条 journey，而不只是列出 `task` 命令。

建议：

1. quick-start 中显式加入 `bos task submit --intent ... --yes`
2. 在 “Swarm & Execution” 组里给出更明确的 task journey 描述
3. 避免与现有 federation / approval / knowledge guided surfaces 产生语义冲突

### 3. docs sync

推荐同步更新：

1. `docs/01-users/03-guides/cli-guide.md`
2. `docs/01-users/01-getting-started/03-first-task.md`
3. 如有必要，再补 `QUICKSTART.md`

文档不需要发散讲更多概念，只需要把 CLI 已经决定的 journey wording 同步过去。

## Data flow

1. 用户执行 `bos task submit`
2. CLI 仍通过现有 daemon/headless 路径提交任务
3. 成功响应返回 task id
4. presenter 根据当前结果渲染 next-step commands
5. 后续 `task list/status/results` 继续复用既有 API/result contract，但补统一 guidance

换句话说：  
**本轮只改变“用户如何理解下一步”，不改变“任务如何被执行”。**

## Error handling

本轮错误处理原则：

1. 不吞掉底层错误
2. 不用模糊建议覆盖真实失败原因
3. 每个错误态都至少给一个可执行的下一步命令

典型场景：

1. **daemon unreachable**
   - 明确 `bos daemon start`
   - 如果反复失败，再指向 `bos doctor`
2. **invalid task id**
   - 明确 `bos task list`
3. **results unavailable**
   - 说明任务可能尚未完成，并回指 `bos task status <id>`

## Testing strategy

需要至少覆盖 3 类验证：

1. **CLI unit tests**
   - submit 成功后的 next-step output
   - list 空态 / 有数据 / daemon 离线输出
   - status 不同状态下的 guidance mapping
2. **integration tests**
   - live task flow 仍然稳定
   - mock hello-world demo 仍能走通
3. **docs/help regressions**
   - help / quickstart / cli-guide 中 task journey wording 与 CLI surface 对齐

## Rollout

本轮 rollout 建议保持一次性切片：

1. 先改 `task_cmd.py` 文本输出与小型 helper
2. 再同步 `help_cmd.py`
3. 最后更新 task journey 文档与回归测试

不做 feature flag。  
原因是本轮是 UX 收敛，不是 risky runtime 行为切换。

## Expected outcome

完成后，第一次用 `bos task` 的用户不需要跳出终端查文档，也能自然理解：

1. 任务已经发生了什么
2. 我现在最该执行哪条命令
3. 如果没看到结果，我应该回到哪里

这会把 `task` 从“主链能力”进一步推进到“主链产品体验”。

## ✍️ 操作规范

- 保持命令面最小：优先强化现有 `submit/list/status/results`，不新增 `task guide` / `task doctor`
- 文本输出增强不能破坏现有 JSON contract
- 错误提示必须保持诚实边界：先暴露真实错误，再给 action-oriented next step
- docs/help wording 必须与 CLI 最终输出一致，避免再次漂移

## 🔗 依赖关系

- 依赖于：
  - `bin/bos_cli/task_cmd.py`
  - `bin/bos_cli/help_cmd.py`
  - `docs/01-users/03-guides/cli-guide.md`
  - `docs/01-users/01-getting-started/03-first-task.md`
  - `tests/integration/test_bos_cli_contracts.py`
  - `tests/integration/test_cli_journey.py`
- 被依赖于：
  - 下一步 implementation plan
  - task CLI focused regression

## ✅ 验证与测试

- 设计阶段：
  - `python3 organs/D-Logos/organs/context_compiler.py --validate docs/90-internal/archive/superpowers/specs/2026-05-17-task-journey-ux-design.md`
- 实施阶段建议验证：
  - `python3 -m pytest tests/integration/test_bos_cli_contracts.py tests/integration/test_cli_journey.py -q --override-ini="addopts=" --tb=no`
  - `python3 -m pytest tests/unit/bin/test_main_command_contract.py tests/unit/bin/test_api_client_rpc.py -q --override-ini="addopts=" --tb=no`
  - `ruff check . 2>&1 | grep -v E902`

## 📚 文档位置

- CLI contract：`docs/01-users/03-guides/cli-guide.md`
- First-task onboarding：`docs/01-users/01-getting-started/03-first-task.md`
- Quick help：`bin/bos_cli/help_cmd.py`
- 相关 integration contract：`tests/integration/test_bos_cli_contracts.py`

## 🔄 如何更新本文件

- 若 task journey 范围变化，先更新 Problem / Design goals / Non-goals
- 若决定新增命令面（如 `task guide`），必须先改 Approaches considered 与 Selected design，避免 spec 与实现分叉
- 每次修改后重新运行 `context_compiler --validate`
