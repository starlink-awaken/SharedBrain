---
Type: LeafNavigator
Status: DRAFT
Version: 1.0.0
Owner: '@Copilot'
Created: 2026-05-24
Updated: '2026-05-24'
Layer: L1
Domain: product-strategy
Summary: Design for converging Workspace root narrative with SharedBrain guided operator flow and runtime-home surface.
---

# Workspace Root Sync and Runtime-Home Convergence Design

## 🗺️ 位置与职责

本设计定义下一轮产品化收敛：把 `~/Workspace` 根级叙事与 SharedBrain 内的 guided operator flow / runtime-home surface 收成同一条 family 主路径。它回答的问题是：family 默认入口如何回收到 SharedBrain，以及这个入口如何继续落到可执行的 onboarding/help/result-home surface。

## 📁 路由表

- Workspace root README：`~/Workspace/README.md`
- Workspace product vision：`~/Workspace/PRODUCT_VISION.md`
- Workspace user journey：`~/Workspace/USER_JOURNEY.md`
- SharedBrain root entry：`../../../README.md`
- SharedBrain quick start：`../../../QUICKSTART.md`
- SharedBrain docs hub：`../../../docs/README.md`
- SharedBrain user docs hub：`../../../docs/01-users/README.md`
- flagship journey companion：`../../../docs/20-architecture/52-flagship-research-result-home-journey.md`
- active program：`../../../docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`

## ✍️ 操作规范

- 先收敛 family 默认入口，再扩写 secondary journeys。
- 入口、帮助面、result-home 说明必须共享同一条 host-led product path。
- sibling repos 在本轮仍按 journey backplanes 解释，不大规模重写它们的 help 或入口。
- 优先收敛 docs/help surface，不改底层 runtime semantics。

## 🔗 依赖关系

- 依赖 `52-flagship-research-result-home-journey.md` 提供 default family path truth
- 依赖 `README.md` / `QUICKSTART.md` / `docs/README.md` / `docs/01-users/README.md` 提供 SharedBrain 当前入口面
- 依赖 Workspace 根文档提供 family-level one-way-in narrative
- 被后续 implementation plan、focused doc-contract tests 与 surface convergence 修改使用

## 1. Problem

SharedBrain 仓内已经完成了 product truth ladder：

1. hierarchy truth
2. journey truth
3. operator-home truth
4. flagship family journey truth

但更高层的 family 入口与更低层的 onboarding/help surface 还没有一起收敛。

当前残留缺口有两个：

1. `~/Workspace` 根级叙事仍把 SharedBrain 放在 family story 的偏后位置，并把 first hop 分散到 sibling repos。
2. SharedBrain 虽然已经定义了 research/result-home canonical path，但 onboarding/help/result-home surface 还没有作为一个统一的 host-led guided flow 出现。

结果是：产品 truth 已经存在，但用户看到的 family entry 和实际 operator-facing surface 仍不是同一条路。

## 2. Scope and desired outcome

本轮是一个统一 program，包含两条 implementation lanes：

1. **Workspace root truth sync**
2. **SharedBrain guided surface convergence**

目标不是新增一层 truth，而是把既有 truth productize 成一条真实可读、可继续、可回顾的入口链。

成功状态：

- `~/Workspace` 根文档把 SharedBrain 明确成 family default host
- family 默认 first meaningful task 明确落在 SharedBrain-hosted research/result-home path
- SharedBrain root entry / quickstart / docs hubs 共同复用一条 guided operator flow
- 主要入口都能回答：我现在在哪、下一步做什么、结果回到哪里、完成后如何继续

非目标：

- 不大规模改 sibling repos 的 CLI/help
- 不在本轮实现 dashboard / rich UI
- 不改底层 runtime core 语义或协议

## 3. Approaches considered

### Approach A — SharedBrain-hosted convergence first **(selected)**

先同步 Workspace 根叙事，再把 SharedBrain 入口/help/result-home surface 收到同一条主链里。

**优点**

- 保留 SharedBrain 作为产品主语
- 范围可控，能在一轮内完成 root truth 与 surface convergence
- 能把 sibling repos 稳定保留在 backplane 位置，避免 scope 爆炸

**缺点**

- 跨 repo surface 的统一还不是终态
- sibling repo 的 help 仍会保留旧习惯，需要后续 waves 再收

### Approach B — Workspace wrapper-first convergence

先把 `~/Workspace` 做成更强的一层 wrapper，再由它回指 SharedBrain。

**优点**

- family one-way-in 叙事更直接

**缺点**

- 容易削弱 SharedBrain 作为 host 的产品主语
- 容易把实现中心拉回 workspace shell

### Approach C — Cross-repo hard convergence

Workspace root、SharedBrain、多个 sibling repos 同时一起改。

**优点**

- 叙事一致性最强

**缺点**

- 首轮范围过大，验证与回归成本明显升高

## 4. Chosen design

选择 **Approach A — SharedBrain-hosted convergence first**。

### 4.1 Program thesis

Workspace family 的默认入口、默认 first meaningful task、默认 result-home continuation 都要回收到 SharedBrain。

换句话说：

- family entry 不再先让用户挑 repo
- SharedBrain 成为 family host
- sibling repos 作为 research/result-home journey 的 execution / knowledge / routing backplanes 继续存在

### 4.2 Lane A — Workspace root truth sync

目标文件：

- `~/Workspace/README.md`
- `~/Workspace/PRODUCT_VISION.md`
- `~/Workspace/USER_JOURNEY.md`

目标：

- 把 SharedBrain 从“生态工具”提升为 family default host
- 把 family first hop 改成 host-led journey，而不是 repo-led menu
- 把 first meaningful task 明确成 SharedBrain-hosted research/result-home path
- 把 sibling repos 重述为 backplanes / specialist systems

### 4.3 Lane B — SharedBrain guided surface convergence

目标文件：

- `README.md`
- `QUICKSTART.md`
- `docs/README.md`
- `docs/01-users/README.md`

候选扩展：

- `docs/01-users/03-guides/cli-guide.md`
- `bin/bos_cli/help_cmd.py`

目标：

- 把 SharedBrain 主叙事、first-success path、docs hub、user docs hub 串成同一条 guided operator flow
- 把 runtime-home / result-home / continue loop 从 architecture truth 变成 onboarding/help surface 的显式 contract
- 在需要时让 CLI help prose 与上述主链对齐

### 4.4 Runtime-home surface contract

每个主入口都必须回答四个问题：

1. 我现在在哪一段 journey？
2. 下一步最该做什么？
3. 结果会回到哪里？
4. 完成后怎么继续？

这意味着本轮的 productization 不只是“路径介绍”，而是把入口、帮助面、result-home continuation 接成一条连续 surface。

## 5. Deliverables

最小交付物：

1. 新设计 spec（本文件）
2. Workspace 根级 narrative sync
3. SharedBrain root/onboarding/docs-hub convergence
4. focused doc-contract tests
5. active program / architecture companion 的必要同步

## 6. Validation strategy

必须包含：

- focused pytest，锁定 Workspace root docs 和 SharedBrain surface 不回退
- `context_compiler --validate` 校验新 spec 与改动文档
- repo 标准 gates：`ruff`、`metadata_audit --strict`、repo unit tests

如果纳入 `bin/bos_cli/help_cmd.py`，还要补对应 focused tests，确保 help prose 与 canonical path 一致。

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/superpowers/specs/2026-05-24-workspace-root-sync-runtime-home-convergence-design.md
```

## 📚 文档位置

- family truth ladder：`docs/20-architecture/49-workspace-product-line-blueprint.md` → `50-family-aware-runtime-console-blueprint.md` → `51-operator-home-blueprint.md` → `52-flagship-research-result-home-journey.md`
- active program：`docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`
- repo entry：`README.md`
- first-success path：`QUICKSTART.md`

## 🔄 如何更新本文件

- 当 family default host 或 first meaningful task 变化时更新
- 当 runtime-home surface contract 变化时同步更新
- 修改后运行 `context_compiler --validate`
