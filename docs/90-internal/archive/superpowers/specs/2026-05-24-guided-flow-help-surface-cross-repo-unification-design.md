---
Type: LeafNavigator
Status: DRAFT
Version: 1.0.0
Owner: '@Copilot'
Created: 2026-05-24
Updated: '2026-05-24'
Layer: L1
Domain: product-strategy
Summary: Design for productizing SharedBrain's guided operator flow, thin help surface, and cross-repo family handoff into one docs-led experience.
---

# Guided Flow, Help Surface, and Cross-Repo Unification Design

## 🗺️ 位置与职责

本设计定义下一轮产品化收敛：把 SharedBrain 当前已经成立的 runtime-home / result-home truth，进一步压实成一个更真实的 docs-led guided operator flow，并让 `bos help` 与 Workspace family 入口一起对齐到这条主路径。

它回答的问题是：**用户第一次进入 family product path 时，应该先看到什么、如何起步、如何观察执行、结果回到哪里、以及如何继续下一步。**

## 📁 路由表

- Workspace root README：`~/Workspace/README.md`
- Workspace user journey：`~/Workspace/USER_JOURNEY.md`
- SharedBrain quick start：`../../../QUICKSTART.md`
- SharedBrain docs hub：`../../../docs/README.md`
- SharedBrain user docs hub：`../../../docs/01-users/README.md`
- first-task guide：`../../../docs/01-users/01-getting-started/03-first-task.md`
- CLI guide：`../../../docs/01-users/03-guides/cli-guide.md`
- help surface：`../../../bin/bos_cli/help_cmd.py`
- operator journey model：`../../../docs/20-architecture/46-operator-journey-model.md`
- discovery surface model：`../../../docs/20-architecture/48-discovery-surface-model.md`
- flagship journey companion：`../../../docs/20-architecture/52-flagship-research-result-home-journey.md`

## ✍️ 操作规范

- 先把一条默认 family journey 做真实，再扩写 secondary journeys。
- 本轮采用 **docs-led guided flow**，而不是 CLI-led 或 wrapper-led 的大改。
- `bos help` 在本轮充当 discovery/router surface，不承担完整 journey host。
- 跨 repo 统一优先落在入口叙事、路由语义、result-home ownership，而不是每个 repo 各做一套 onboarding。
- 复用现有 operator journey / discovery surface truth，不重新发明新的 control-plane stage model。

## 🔗 依赖关系

- 依赖 `46-operator-journey-model.md` 提供 canonical stage sequence
- 依赖 `48-discovery-surface-model.md` 提供 discovery projection boundary
- 依赖 `52-flagship-research-result-home-journey.md` 提供 default family path truth
- 依赖 `QUICKSTART.md`、`docs/01-users/README.md`、`03-first-task.md` 提供当前 first-success surface
- 被后续 implementation plan、focused tests、Workspace root docs sync 与 help surface 收敛使用

## 1. Problem

当前 Workspace family 与 SharedBrain repo 内部已经具备较清晰的产品真相：

1. SharedBrain 是 family default host
2. SharedBrain 承接 default research/result-home journey
3. sibling repos 更适合作为 specialist backplanes

但用户感知到的真实入口仍不够统一，缺口主要有三类：

1. **guided flow 仍偏文档切片**
   - `QUICKSTART.md`、user docs、first-task guide 各自都有价值，但还没有被定义成一条明确连续的 operator flow
2. **help surface 仍偏命令参考**
   - `bos help` 还没有明确承担“发现 -> 跳转 -> 收口”的产品职责
3. **cross-repo unification 仍停留在叙事层**
   - Workspace 与 SharedBrain 已基本对齐，但 family first hop、backplane roles、result-home ownership 还没有形成更强的统一体验契约

结果是：产品 truth 存在，但用户的 first meaningful path 仍然容易看起来像多个独立 surface，而不是同一条 host-led journey。

## 2. Scope and desired outcome

本轮目标是把默认 family path 收敛成一个 **docs-led guided operator flow**。

成功状态：

- 用户从 Workspace 或 SharedBrain 任一主入口进入时，都能被导向同一条 first meaningful path
- `QUICKSTART.md`、`docs/01-users/README.md`、`03-first-task.md` 形成清晰分工而不是重复堆叠
- `bos help` 能把用户路由到正确 guided surface，而不是只列命令分组
- sibling repos 在体验上被解释为 capability backplanes，而不是 competing first-hop destinations
- 结果、证据、下一步动作继续回收到 SharedBrain result-home narrative

非目标：

- 不做 rich UI / dashboard / browser-native product surface
- 不新增 Workspace 级全局 CLI wrapper
- 不在本轮重写所有 sibling repos 的 help/onboarding
- 不改底层 daemon / execution / governance 语义

## 3. Approaches considered

### Approach A — Docs-led guided flow **(selected)**

以 `QUICKSTART.md`、user docs hub、first-task guide 为主宿主；`bos help` 做 discovery/router；Workspace root 负责 family handoff。

**优点**

- 与当前已落地的 narrative surface 最连续
- 范围可控，适合先把 first meaningful path 做真实
- 能用较低风险方式让 help surface 与 docs surface 收敛

**缺点**

- CLI 本身仍不是完整体验宿主
- 需要精确处理文档分工，避免重复

### Approach B — Help-led flow

把 `bos help` / `help_cmd.py` 直接升级成主 guided host，文档只做补充。

**优点**

- CLI 入口最强，产品“第一接触面”更集中

**缺点**

- scope 更大，help prose 与命令表述容易一起膨胀
- 文档与 help 的同步成本更高

### Approach C — Hybrid full unification

同时重构 docs flow、help flow、Workspace family entry。

**优点**

- 终局一致性最强

**缺点**

- 首轮范围过宽，容易把 spec 做成 portfolio rewrite，而不是可执行切片

## 4. Chosen design

选择 **Approach A — Docs-led guided flow**。

### 4.1 Primary surface boundary

本轮主入口定义如下：

- **Primary host**：SharedBrain docs-led guided flow
- **Canonical first hop**：`QUICKSTART.md` + `docs/01-users/README.md` + `03-first-task.md`
- **Thin discovery/router**：`bos help` / `cli-guide.md`
- **Family handoff surface**：`~/Workspace` root docs

边界含义：

- 文档面负责承接用户 journey
- help 面负责让用户发现并跳到正确 journey 节点
- Workspace 根面负责把 family first hop 回收到 SharedBrain
- sibling repos 不在本轮承担默认 first hop 角色

### 4.2 Experience contract

这轮把 canonical operator flow 固定成六段：

1. **Discover** — 用户知道 SharedBrain 当前承接哪条默认 path
2. **Start** — 用户从 first-task flow 启动第一个有意义任务
3. **Observe** — 用户看到 daemon / pulse / status 等运行时反馈
4. **Govern** — 如需审批，则在同一条 journey 内出现，而不是跳出流程
5. **Inspect** — 用户能理解 evidence、result、history 在哪里
6. **Continue** — journey 结束时必须出现清晰 next step，不允许 dead end

这条 contract 要在 docs、help、Workspace handoff 三个 surface 上表现一致。

### 4.3 Surface roles

#### `QUICKSTART.md`

- 负责最快速的 first-success entry
- 用最短路径告诉用户如何从“刚进入仓库”到“发起第一条任务”
- 不承担完整 reference 职责

#### `docs/01-users/README.md`

- 负责用户级路由
- 解释不同用户当前该走哪条 path
- 作为 `QUICKSTART` 与 deeper guides 的枢纽

#### `03-first-task.md`

- 负责完整 guided operator flow
- 明确 discover/start/observe/govern/inspect/continue 的实际动作序列
- 成为当前默认 journey 的最强宿主

#### `docs/01-users/03-guides/cli-guide.md`

- 负责解释命令面与 guided flow 的关系
- 作为 `bos help` 的文档锚点
- 保持 reference 特征，但需要更清楚地服务 canonical path

#### `bin/bos_cli/help_cmd.py`

- 从“命令分组展示器”收敛成“discovery/router surface”
- 重点回答：
  1. 你现在在哪
  2. 常见第一步是什么
  3. 想继续深入时该去哪个 guide / command
- 不在本轮承担完整 tutorial 职责

### 4.4 Cross-repo unification strategy

跨 repo 统一体验在本轮通过三层 contract 完成：

1. **入口统一**
   - Workspace 根文档把 SharedBrain 表述成 family default host
2. **角色统一**
   - SharedBrain 明确 sibling repos 是 specialist backplanes
3. **归宿统一**
   - 结果、证据、回顾与下一步都回收到 SharedBrain result-home 叙事

这意味着本轮不追求“每个 repo 看起来一模一样”，而追求“family path 看起来是同一个产品在带路”。

## 5. Implementation lanes

### Lane A — Guided docs convergence

目标文件：

- `QUICKSTART.md`
- `docs/01-users/README.md`
- `docs/01-users/01-getting-started/03-first-task.md`
- `docs/01-users/03-guides/cli-guide.md`（如需要）

目标：

- 明确各 surface 的分工
- 把 canonical flow 写成连续 operator journey
- 明确 next-step / result-home / continue contract

### Lane B — Help surface convergence

目标文件：

- `bin/bos_cli/help_cmd.py`
- 相关 focused tests

目标：

- 让 help 成为 docs-led journey 的 discovery/router 层
- 统一 help prose 与 canonical path 术语
- 避免把 help 面扩张成完整教程

### Lane C — Workspace family handoff sync

目标文件：

- `~/Workspace/README.md`
- `~/Workspace/USER_JOURNEY.md`
- 必要时补充 `PRODUCT_VISION.md`

目标：

- 保持 family first hop 与 SharedBrain-hosted journey 一致
- 避免 sibling repos 重新变回并列 first-hop menu

## 6. Error handling and boundary rules

- 如果某个 surface 无法完整承载 journey，就必须显式把用户路由到下一个 surface，而不是停在模糊描述上
- 如果 help 无法解释完整流程，应链接到 guided docs，而不是继续堆命令清单
- 如果 Workspace 根面提到 sibling systems，必须说明它们是 capability backplanes，而不是默认入口
- 不为“完整统一感”而引入新的 product shell 或 wrapper；本轮遵守最小可执行收敛

## 7. Validation strategy

必须覆盖：

- focused regression，锁定 guided flow / help surface / Workspace handoff 的 contract
- `context_compiler --validate` 校验 spec 与相关文档
- repo 标准 gates：`ruff`、`metadata_audit --strict`、focused/unit tests

建议验证点：

1. SharedBrain docs surfaces 对 canonical path 的描述不冲突
2. `bos help` 能把用户导向正确 first-hop surfaces
3. Workspace 根文档不会再把 sibling repos 写成 competing first hop

## 8. Deliverables

1. 新设计 spec（本文件）
2. SharedBrain guided docs convergence
3. `bos help` discovery/router convergence
4. Workspace family handoff sync
5. focused tests and truth guards

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/90-internal/archive/superpowers/specs/2026-05-24-guided-flow-help-surface-cross-repo-unification-design.md
```

## 📚 文档位置

- operator journey：`docs/20-architecture/46-operator-journey-model.md`
- discovery surface：`docs/20-architecture/48-discovery-surface-model.md`
- flagship journey：`docs/20-architecture/52-flagship-research-result-home-journey.md`
- repo quick start：`QUICKSTART.md`
- user docs hub：`docs/01-users/README.md`
- first-task guide：`docs/01-users/01-getting-started/03-first-task.md`

## 🔄 如何更新本文件

- 当 guided flow 的 canonical first hop 改变时，先更新 `4.1 Primary surface boundary`
- 当 operator stages 改变时，先对齐 `46-operator-journey-model.md`，再回写 `4.2 Experience contract`
- 当 help surface 角色变化时，更新 `4.3 Surface roles` 与 `Lane B`
- 当 cross-repo strategy 扩张到更深的 family integration 时，优先新增后续 wave spec，而不是把本文件改成多轮混合计划
