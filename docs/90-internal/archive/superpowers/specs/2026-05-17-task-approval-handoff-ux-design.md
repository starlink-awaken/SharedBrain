---
Type: LeafNavigator
Status: DRAFT
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-05-17'
Authority: docs/AGENTS.md
Layer: L3
Domain: docs/superpowers/specs
Summary: Design draft for making bos task surfaces hand off cleanly into the approval journey when a governed action is blocked.
Tags:
  - cli
  - task
  - approval
  - ux
  - journey
  - design
---

# Task Approval Handoff UX Design

## 🗺️ 位置与职责

本文件用于冻结 `bos task` 主链里的一个小型产品切片：  
当 task 相关操作遇到 `approval_required` 时，CLI 应该把用户平滑送进 `approval` journey，而不是只留下一个失败结果。

它不改变 governance 规则，也不改变 approval backend；只解决 **task surface 到 approval surface 的 handoff clarity**。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|---|---|---|
| `docs/90-internal/archive/superpowers/specs/2026-05-17-task-approval-handoff-ux-design.md` | 本设计草案 | 需要确认本轮 task→approval handoff 边界时 |
| `bin/bos_cli/task_cmd.py` | task CLI 入口 | 需要查看 `submit/list/status/watch` 当前行为时 |
| `bin/bos_cli/approval.py` | approval journey helper | 需要复用现有 guide/doctor/show/submit hints 时 |
| `bin/bos_cli/memory.py` | 已有 approval-required handoff 样例 | 需要参考现有 CLI presenter 模式时 |
| `tests/unit/bin/test_omni_ux_phase2.py` | task UX focused regression | 需要锁住 text/json task handoff 时 |
| `tests/unit/bin/test_approval_cli.py` | approval contract regression | 需要确认 handoff 目标命令仍稳定时 |
| `tests/integration/test_bos_cli_contracts.py` | live/offline CLI contract | 需要锁住 task surface 的真实行为时 |

## Problem

当前 `approval` surface 已经有比较清晰的 `guide / doctor / pending / show / submit` journey，  
但 `task` surface 还没有把这条路接上。

这会留下一个主链断点：

1. `bos task submit` 如果收到 `approval_required`，当前只会走通用失败路径，用户不知道该先去 `approval doctor` 还是 `approval pending`
2. `bos task status` 目前只处理 `success` / 普通 `error`，没有对 governed blockage 做专门 handoff
3. 同仓库内 `memory.py`、`federation.py`、`governance.py` 已经有 approval-required 的 action-oriented presenter，`task_cmd.py` 仍然是缺口

换句话说：  
**approval journey 已经存在，但 task 这条高频主链还没有把用户送进去。**

## Assumption

由于用户当前离线，本设计默认做一个最小、明确、低风险的收口：

**下一轮继续沿着 task 主链深挖，但只做 approval-required handoff，不同时扩展新的 task command surface。**

如果用户回来后希望改成更大的 governance/task convergence，这份 spec 可以作为更小的先行切片。

## Design goals

1. 当 `bos task submit` / `bos task status` 收到 `approval_required` 时，明确告诉用户：
   - 发生了什么
   - proposal id / scope / blast radius（如果已知）
   - 下一条建议命令
2. 复用现有 approval journey helper，避免 task surface 自造一套命令文案
3. 保持 JSON 输出诚实：不隐藏原始 `approval_required` payload，只在文本模式增加 guidance
4. 不新增 daemon call，不改变 approval backend contract
5. 让 task CLI 与 memory/federation/governance 的 approval-required 体验更一致

## Non-goals

本轮 **不** 包含：

1. 新增 `bos task doctor` / `bos task guide`
2. 自动帮用户批准 proposal
3. 修改 approval backend、proposal schema、governance routing
4. 在 task list 中加入 approval queue 视图
5. 新增新的 machine-readable truth artifact

## Approaches considered

### Option A — 在 `task_cmd.py` 内直接复用 approval helper，并为 `approval_required` 增加专门 presenter（**Recommended**）

保留 `task submit/status` 现有命令面，只在文本模式检测 `approval_required`，然后输出 task 上下文 + approval next steps。

**Pros**

- 最小改动，最贴近当前缺口
- 可直接复用 `emit_approval_preflight()` / `emit_approval_journey_hints()`
- 与 memory/federation/governance 的现有风格一致

**Cons**

- `task_cmd.py` 的 presenter 责任会再增一点

### Option B — 把 approval-required renderer 抽成新的共享 presenter 模块

在 `bin/bos_cli/` 下新增统一 `approval_block_presenter.py`，让多 surface 共用。

**Pros**

- 理论上最统一
- 后续更多 surface 也能复用

**Cons**

- 当前只需要补 `task_cmd.py` 一个缺口，立刻抽象容易过早
- memory/federation/governance 现有代码已经分散，短期不值得一起回收

### Option C — 只在 docs/help 里解释 task 可能跳到 approval

不改 task CLI，只补文档说明 governed blockage 应该怎么处理。

**Pros**

- 改动最小
- 风险最低

**Cons**

- 不能解决 CLI-first 断点
- 真正触发 blockage 的当下，用户仍然拿不到 action-oriented next step

## Selected design

选择 **Option A**。

下一轮只做一个清晰切片：  
**让 `bos task submit` 和 `bos task status` 在 `approval_required` 时，平滑 hand off 到现有 approval journey。**

原则：

1. 不新增命令
2. 不改变 approval payload
3. 文本模式补 guidance，JSON 模式保留原始状态

## UX shape

### `bos task submit --intent ... --yes`

当 daemon 返回：

```json
{
  "status": "approval_required",
  "proposal_id": "...",
  "approval_type": "...",
  "governance_scope": "...",
  "blast_radius": "...",
  "required_fields": [...]
}
```

文本模式应输出三层信息：

1. **What happened**
   - task submission 被 governance gate 拦截
   - 如果有 proposal id / approval type / scope / blast radius，就直接打印
2. **Preflight context**
   - 复用 approval scope ladder / preflight 提示
3. **What to do next**
   - `bos approval doctor`
   - `bos approval pending --limit 10`
   - 如果拿到了 proposal id，再额外建议 `bos approval show <proposal_id>`

### `bos task status <task_id>`

当 status 查询本身返回 `approval_required` 时，也走同样的 handoff：

1. 先说明 task 当前不是普通失败，而是 **等待 approval**
2. 如果有 proposal id，优先建议 `bos approval show <proposal_id>`
3. 否则建议 `bos approval pending --limit 10`
4. 始终补一条 `bos approval doctor`，用于 readiness / next-step summary

### JSON mode

`--json` 模式不重写 approval payload，不包一层 success-shaped schema。  
原则是：

1. `status` 继续保持 `approval_required`
2. 原始 `proposal_id` / `approval_type` / `governance_scope` / `required_fields` 保持可见
3. 可以附加 `next_suggested_command`，但不能删减原字段

## Component design

### 1. `task_cmd.py` approval-required branch

建议在 `handle_task_submit()` 和 `handle_task_status()` 中增加显式分支：

1. `result.get("status") == "approval_required"` 时不再落到通用 error payload
2. 统一走一个小 helper，例如 `_emit_task_approval_required(...)`
3. helper 负责：
   - 打印 task-specific failure message
   - 展开可用 metadata
   - 复用 `emit_approval_preflight()` / `emit_approval_journey_hints()`

### 2. 复用 `approval.py` 的现有 contract

推荐直接依赖现有命令常量与 helper，而不是在 task 模块里硬编码第二套 wording：

1. `APPROVAL_GUIDE_COMMAND`
2. `APPROVAL_DOCTOR_COMMAND`
3. `APPROVAL_SHOW_COMMAND`
4. `APPROVAL_SUBMIT_COMMAND`
5. `emit_approval_preflight()`
6. `emit_approval_journey_hints()`

这样可以保证 task surface 与 approval surface 的 next-step copy 不漂移。

### 3. 测试承载面

最合适的现有测试面：

1. `tests/unit/bin/test_omni_ux_phase2.py`
   - 补 task submit/status 的 approval-required focused tests
2. `tests/integration/test_bos_cli_contracts.py`
   - 补一条 daemon-down 之外的 task approval handoff contract
3. `tests/unit/bin/test_approval_cli.py`
   - 不需要大改，只需确认 handoff 目标命令常量仍稳定

## Data flow

1. 用户执行 `bos task submit` 或 `bos task status`
2. CLI 通过现有 daemon RPC 获取结果
3. 如果返回 `success`，继续走现有 task journey
4. 如果返回 `approval_required`，进入 task-specific handoff presenter
5. presenter 输出 approval summary + next steps
6. 用户转入 `bos approval doctor/pending/show/submit`

本轮只改变 **主链断点时的用户引导**，不改变 runtime decision path。

## Error handling

1. **proposal_id 缺失**
   - 不阻塞 handoff；退化到 `bos approval pending --limit 10`
2. **scope/blast radius 缺失**
   - 不捏造字段；只打印可用 metadata
3. **JSON mode**
   - 绝不把 `approval_required` 包装成 success
4. **daemon unreachable**
   - 继续沿用现有 daemon unreachable 分支，不混淆为 approval-required

## Testing strategy

先做 TDD：

1. 写 task submit approval-required 的 focused unit test
2. 写 task status approval-required 的 focused unit test
3. 跑红，确认当前实现没有 handoff
4. 最小实现 helper + branches
5. focused tests 回绿
6. 再补 integration contract，锁住 CLI 文案至少包含：
   - `approval required`
   - `bos approval doctor`
   - `bos approval pending --limit 10`
   - 若有 proposal id，则包含 `bos approval show <proposal_id>`

## Rollout / compatibility

这是一个纯 CLI UX 收口波次：

1. 不改变现有 command contract 的命令名
2. 不改变 daemon API
3. 不影响离线 `task list`
4. 兼容已有 approval guide/doctor/show/submit surfaces

## Open choice made explicit

本设计明确选择：

- **不** 新建共享 approval block presenter
- **先** 在 `task_cmd.py` 内做最小 handoff helper

如果后续第二个以上 surface 仍需要回收，再考虑抽 shared presenter。

## ✍️ 操作规范

- 先补 `approval_required` handoff，再考虑更大范围的 governance/task convergence
- 文本模式可以增强引导，但不能让 JSON 模式偏离真实 backend payload
- 优先复用 `approval.py` 的命令常量与 helper，不新增第二套 wording source

## 🔗 依赖关系

- 依赖于：
  - `bin/bos_cli/task_cmd.py`
  - `bin/bos_cli/approval.py`
  - `bin/bos_cli/memory.py`
  - `tests/unit/bin/test_omni_ux_phase2.py`
  - `tests/integration/test_bos_cli_contracts.py`
- 被依赖于：
  - 下一轮 implementation plan
  - 后续 task CLI approval handoff 实现
  - task / approval 主链 UX 一致性收口

## ✅ 验证与测试

设计文档本身的验证：

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/90-internal/archive/superpowers/specs/2026-05-17-task-approval-handoff-ux-design.md
```

预期实现阶段的聚焦验证：

```bash
python3 -m pytest tests/unit/bin/test_omni_ux_phase2.py -q --override-ini="addopts=" --tb=no
python3 -m pytest tests/unit/bin/test_approval_cli.py -q --override-ini="addopts=" --tb=no
python3 -m pytest tests/integration/test_bos_cli_contracts.py -q --override-ini="addopts=" --tb=no -k "task and approval"
```

## 📚 文档位置

- 上一轮主链 spec：`docs/90-internal/archive/superpowers/specs/2026-05-17-task-journey-ux-design.md`
- approval surface：`bin/bos_cli/approval.py`
- task surface：`bin/bos_cli/task_cmd.py`
- 参考样例：`bin/bos_cli/memory.py`

## 🔄 如何更新本文件

- 若 approval payload contract 变化，先同步 Problem / UX shape / JSON mode
- 若改成 shared presenter 方案，先更新 Component design 与 Open choice
- 修改后重新运行 `context_compiler --validate`
