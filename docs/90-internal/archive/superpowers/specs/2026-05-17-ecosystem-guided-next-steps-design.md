---
Type: LeafNavigator
Status: DRAFT
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-05-17'
Authority: docs/AGENTS.md
Layer: L3
Domain: docs/superpowers/specs
Summary: Design draft for turning bos ecosystem show from a raw packet dump into an action-oriented guided next-step experience.
Tags:
  - ecosystem
  - onboarding
  - cli
  - ux
  - design
---

# Ecosystem Guided Next-Step UX Design

## 🗺️ 位置与职责

本文件位于 `docs/superpowers/specs/`，用于冻结 `bos ecosystem` 下一轮体验优化的设计边界。  
它的目标不是再加一层文档，而是定义如何把当前的 `show` / `doctor` 信息展示，提升为更像“下一步该做什么”的产品体验。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|---|---|---|
| `docs/90-internal/archive/superpowers/specs/2026-05-17-ecosystem-guided-next-steps-design.md` | 本设计草案 | 需要确认 guided next-step UX 范围时 |
| `bin/bos_cli/ecosystem_cmd.py` | 当前 ecosystem CLI 入口 | 需要查看现有 list/show/doctor 行为时 |
| `docs/04-releases/_truth/ecosystem-surface-manifest.json` | canonical source-map | 需要读取 starter / rollback / readiness / proof 基础字段时 |
| `docs/04-releases/_truth/ecosystem-adoption-gate.json` | rollout posture | 需要展示 adoption / promotion posture 时 |
| `docs/04-releases/_truth/ecosystem-operator-readiness.json` | readiness posture | 需要展示 readiness level / operational state 时 |
| `docs/01-users/03-guides/role-ecosystem-packaging.md` | narrative guide | 需要保持 CLI-first routing 与 narrative 一致时 |
| `demos/examples/ecosystem/README.md` | starter landing | 需要保证 human-facing landing 与 CLI packet 对齐时 |

## Problem

`bos ecosystem` 已经完成第一轮 productization：

1. `list` 能比较三条 surface
2. `show <surface>` 能输出单条 surface packet
3. `doctor` 能做离线 contract/path 校验

但现在的体验仍然偏“结构化资料可见”，还不是“下一步行动被清晰指导”：

1. `show` 本质上还是 packet 展示，用户仍需自己理解先做哪一步
2. 缺少“我现在就该做的前三步”这种产品级 guidance
3. `doctor` 能说明 fail/pass，但 fix-hint 和 readiness posture 还不够像一个 onboarding trust surface

换句话说：**当前 CLI 已经可用，但还不够像顶级工具；它知道很多信息，却没有把这些信息组织成行动。**

## Assumption

本设计基于一个默认假设：  
**在用户离线的情况下，下一轮优先级选择 `guided_next_steps`，而不是继续做 recommendation 或更重的 diagnostics 扩展。**

如果用户回来后改选别的方向，这份 spec 可以废弃或拆分，不要求当前直接进入实现。

## Design goals

1. 让 `bos ecosystem show <surface>` 回答 “我下一步具体做什么？”
2. 把 raw source-map 提升为更强的 action-oriented onboarding experience
3. 保持离线优先，不自动执行 smoke commands
4. 保持 ecosystem surfaces 仍是 growth path，而不是 runtime core
5. 让 CLI 输出更适合第一次上手，也更适合 operator/builder 快速决策

## Non-goals

本轮设计 **不** 包含：

1. 自动执行 starter steps 或 smoke commands
2. 新增 daemon/runtime API
3. 引入 TUI、浏览器 UI 或 dashboard 面板
4. 做 surface recommendation engine
5. 重写 manifest consolidation 的基础 contract

## Approaches considered

### Option A — 直接把 `show` 升级为 action-oriented packet（**Recommended**）

保留 `bos ecosystem show <surface>` 入口不变，但把输出从“字段列表”升级为“行动顺序 + 风险边界 + copy-paste next steps”。

需要新增少量 onboarding guidance fields，并把它们作为 `show` 的主展示内容。

**Pros**

- 不增加新命令，学习成本最低
- 用户已经知道 `show`，只需要让它更像“guide”
- 更符合 CLI 工具的渐进增强方式

**Cons**

- `show` 的职责会从 inspect 稍微偏向 guide，需要清晰控制边界

### Option B — 新增 `bos ecosystem guide <surface>`

保留 `show` 做纯 packet inspect，新增 `guide` 负责 action-oriented onboarding。

**Pros**

- inspect 与 guide 分工更清楚
- 可单独打磨交互文案

**Cons**

- 新增命令面，心智又变重
- 当前 CLI 规模已经在增长，不适合太早分裂这个 surface

### Option C — 强化 `doctor`，把 next-step guidance 融进去

让 `doctor` 既做校验，也给出下一步建议，把它变成 onboarding trust surface。

**Pros**

- 与“敢不敢开始用它”强相关
- fix-hint 强化价值明显

**Cons**

- doctor 的核心仍是校验，而不是 onboarding 主入口
- 不能替代 `show` 对 starter path / next actions 的正向引导

## Selected design

选择 **Option A**。

下一轮只做一个清晰切片：**把 `bos ecosystem show <surface>` 从字段输出升级为 guided next-step UX**。

核心原则：

1. 保持命令入口不变
2. 强化输出结构，而不是增加命令数量
3. Guidance 先于 diagnostics；`doctor` 只做辅助增强

## UX shape

### `bos ecosystem show <surface>` 的新结构

建议输出顺序：

1. **Surface summary**
   - surface
   - who it is for
   - readiness level
   - adoption class
2. **Choose this when**
   - 一句话说明适用场景
3. **Start here**
   - canonical entrypoint
   - starter asset
4. **Do these next**
   - 3 个有序 next actions
5. **Smoke path**
   - copy-paste smoke commands
6. **Rollback / boundary**
   - fallback target
   - boundary note
7. **Trust signals**
   - readiness ref
   - proof bundle
   - proof artifacts

### `bos ecosystem doctor` 的轻量增强

本轮不改变其主职责，但补两种输出：

1. 在 pass 场景里，附带 “next suggested command”
2. 在 fail 场景里，把 `missing ref` 变成更可执行的 fix-hint

例如：

- missing starter path -> “restore starter asset or update surface manifest”
- missing readiness doc -> “repair docs routing before presenting this surface as ready”

## Data model strategy

本轮推荐 **扩展 `ecosystem-surface-manifest.json`**，而不是新增第二份 UX truth。

建议新增字段（每个 surface）：

1. `choose_when`
2. `starter_outcome`
3. `next_actions`
4. `risk_note`

理由：

- 这些字段属于 canonical onboarding source-map 的一部分
- 如果单独拆出 `ecosystem-surface-guidance.json`，会重新制造第二份 per-surface truth
- manifest 已经是 CLI 的直接 consumer，继续把 onboarding guidance 收口进去更一致

## Why extend manifest instead of adding a new truth file

当前系统刚完成 manifest consolidation。  
如果下一轮为了 UX copy 再引入独立 truth file，会马上回到“数据分散、交叉约束增多”的问题。  
把少量 guidance fields 加进 manifest，虽然会让 manifest 更像产品 contract，但这是可接受的，因为它本来就承担 per-surface onboarding source-map 的职责。

## Component design

### 1. `ecosystem_cmd.py` split

当前 `bin/bos_cli/ecosystem_cmd.py` 仍然很小，但下一轮一旦增加 richer rendering，建议把职责拆成两层：

1. **contracts / loading**
   - load manifest + readiness + adoption truths
   - build typed surface packet
2. **presentation**
   - render list/show/doctor text output
   - keep JSON shape stable

建议拆分为：

- `bin/bos_cli/ecosystem_cmd.py`
- `bin/bos_cli/ecosystem_presenter.py`

如果最终改动很小，也可以不拆；但设计上要先把边界想清楚。

### 2. Typed packet evolution

`SurfacePacket` 需要扩展为同时包含：

1. current contract fields
2. new guidance fields
3. derived convenience fields（例如最推荐的 next command）

文本渲染永远从 typed packet 读取，不直接在 handler 里拼散乱字符串。

## Data flow

### `show <surface>`

1. 读取 manifest surface packet
2. enrich adoption/readiness posture
3. 生成 guided packet
4. 文本输出按 section 渲染
5. JSON 输出保留稳定字段，便于后续 dashboard/docs tooling 消费

### `doctor [--surface]`

1. 做现有 truth/path 校验
2. 将 violation 转成 fix-hint
3. 若 pass，则给出 recommended next command

## Error handling

1. **Unknown surface**
   - 继续显式报错并列出允许值
2. **Manifest missing new guidance fields**
   - `show` 不要 silent fallback 到空文案
   - 直接报出 onboarding packet incomplete
3. **Doctor finds missing refs**
   - 除保留 machine-readable violation 外，文本模式增加 fix-hint
4. **Docs/product drift**
   - 如果 guide/landing 没有对齐新的 CLI semantics，测试应直接失败

## Testing strategy

最小测试集建议：

1. `tests/unit/bin/test_ecosystem_cmd.py`
   - `show` 文本输出包含 action-oriented sections
   - `doctor` 在 pass/fail 下都给出 next-step / fix-hint
   - JSON shape 覆盖新增 guidance fields
2. `tests/unit/test_ecosystem_starter_kit_baseline.py`
   - manifest guidance fields 存在且三条 surface 都覆盖
3. `tests/unit/test_public_docs_quality.py`
   - docs 中的 CLI routing 与 `show` / `doctor` 的新语义一致
4. `tests/unit/scripts/test_governance_gate_scripts.py`
   - validator fixtures 扩展到新的 manifest fields，避免 drift

## File-level scope

预期下一轮实现会触碰：

1. `docs/04-releases/_truth/ecosystem-surface-manifest.json`
2. `scripts/governance/validate_ecosystem_truths.py`
3. `bin/bos_cli/ecosystem_cmd.py`
4. 可能新增 `bin/bos_cli/ecosystem_presenter.py`
5. `tests/unit/bin/test_ecosystem_cmd.py`
6. `tests/unit/test_ecosystem_starter_kit_baseline.py`
7. `tests/unit/scripts/test_governance_gate_scripts.py`
8. `tests/unit/test_public_docs_quality.py`
9. 视实现而定：
   - `docs/01-users/03-guides/role-ecosystem-packaging.md`
   - `demos/examples/ecosystem/README.md`

## Validation commands

```bash
python3 -m pytest \
  tests/unit/bin/test_ecosystem_cmd.py \
  tests/unit/test_ecosystem_starter_kit_baseline.py \
  tests/unit/test_public_docs_quality.py \
  tests/unit/scripts/test_governance_gate_scripts.py \
  -q --override-ini="addopts=" --tb=no

python3 scripts/governance/validate_ecosystem_truths.py --truth-dir docs/04-releases/_truth --strict --format text
ruff check bin/bos_cli/ecosystem_cmd.py tests/unit/bin/test_ecosystem_cmd.py
```

## Scope check

这是一个单波次、产品体验导向、但不会重新发散的切片：

- 不新增 runtime 行为
- 不自动执行命令
- 不引入新 UI 形态
- 只把 `show` / `doctor` 打磨成更像产品的 onboarding experience

因此它适合作为 `bos ecosystem` 第一轮落地之后的下一轮迭代。

## ✍️ 操作规范

- 输出文案要把行动顺序放在字段之前。
- 文本 UX 优先，但 JSON shape 必须同步增强。
- 不允许把 ecosystem growth path 描述成 runtime core。

## 🔗 依赖关系

- 依赖于：`ecosystem_cmd.py`、`ecosystem-surface-manifest.json`、`ecosystem-adoption-gate.json`、`ecosystem-operator-readiness.json`
- 被依赖于：下一轮 ecosystem onboarding UX 实现与回归测试

## ✅ 验证与测试

- 设计阶段：review guidance fields 是否足够小、是否会重新制造第二份 truth
- 实现阶段：重点验证 text UX、JSON shape、validator contract 三者一致

## 📚 文档位置

- 当前 CLI surface：`bin/bos_cli/ecosystem_cmd.py`
- narrative guide：`docs/01-users/03-guides/role-ecosystem-packaging.md`
- landing：`demos/examples/ecosystem/README.md`

## 🔄 如何更新本文件

- 如果用户改选 `surface_recommendation` 或 `trust_diagnostics`，不要硬改本 spec，直接新建对应 spec
- 如果继续本方向，优先控制 scope，不要把 wizard、auto-run、dashboard 集成一起塞进第一轮
