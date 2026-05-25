---
Type: LeafNavigator
Status: DRAFT
Version: 1.0.0
Owner: '@Copilot'
Created: 2026-05-25
Updated: '2026-05-25'
Layer: L2
Domain: product-strategy
Summary: Design for reducing overlap across SharedBrain architecture packet docs 50/51/52/54 while preserving the runtime-home to result-home mainline.
---

# SharedBrain Architecture Packet Reduction Design

## 🗺️ 位置与职责

本设计定义下一轮文档减法收敛：先压缩 `docs/20-architecture/50/51/52/54` 之间的 narrative overlap，让四张文档各自承担清晰职责，再为后续 architecture / operations / user guide 的跨层减法创造稳定边界。

它服务于“让架构包更像 packet，而不是四篇重复讲同一件事的 companion”，而不是重新定义 SharedBrain 主线定位。

## 📁 路由表

- family runtime blueprint：`../../../docs/20-architecture/50-family-aware-runtime-console-blueprint.md`
- operator-home blueprint：`../../../docs/20-architecture/51-operator-home-blueprint.md`
- flagship journey blueprint：`../../../docs/20-architecture/52-flagship-research-result-home-journey.md`
- mixed analysis companion：`../../../docs/20-architecture/54-sharedbrain-architecture-journey-scenario-analysis.md`
- architecture router：`../../../docs/20-architecture/README.md`
- active program：`../../../docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`

## ✍️ 操作规范

- 不改变 `runtime-home -> result-home -> continue loop` 主线，只减少重复表达。
- 优先做 **packet 内部职责切分**，不在本轮把 operations / user guide 一起大改。
- 每张文档必须能回答一个主问题；如果一个段落同时回答两张文档的问题，优先保留在上游 truth 文档。
- `54` 保持 mixed-audience synthesis，不回退成第四张 blueprint。

## 🔗 依赖关系

- 依赖 `50/51/52/54` 当前已存在的职责定义与测试守卫。
- 依赖 `docs/20-architecture/README.md` 提供 packet 路由。
- 依赖 active program 里已有的 runtime-home / result-home convergence 主线。

## 1. Problem

当前架构包已经把 SharedBrain 主线讲出来了，但 `50/51/52/54` 之间仍有明显重叠：

1. `50`、`51`、`52` 都在重复解释 result-home 与 continuation，只是角度略有不同。
2. `54` 既做 mixed analysis，又在重复部分 blueprint narrative，边界偏松。
3. 读者能看懂每一篇，但较难快速判断：
   - 哪篇是 **runtime-stage truth**
   - 哪篇是 **home/object truth**
   - 哪篇是 **flagship path truth**
   - 哪篇只是 **analysis / synthesis companion**

结果是 packet 虽然完整，但信息密度分散，后续再做跨层减法时容易把重复从 architecture 包扩散到 operations 和 user guide。

## 2. Approaches considered

### Approach A — Keep all four docs, clarify boundaries aggressively (**recommended**)

- `50` 只讲 family handoff 与 runtime-stage truth
- `51` 只讲 operator-home object 与 continue/recall/review loop
- `52` 只讲 flagship research/result-home path 与 backplanes
- `54` 只讲 current-state / target-state / scenario synthesis

**优点：**
- 最小破坏；不改变现有 packet 路由
- 可复用现有 tests，只需补边界守卫
- 最适合作为后续跨层减法的稳定基础

**缺点：**
- 仍然保留四份文档，需要更严格的段落迁移

### Approach B — Fold `54` into `50/51/52`,保留三张 packet

- 取消 mixed analysis 单页
- 把分析段落拆回 blueprint/journey pages

**优点：**
- 文档数更少

**缺点：**
- 会失去 mixed-audience synthesis surface
- `54` 当前已经有专门 routing 和测试，回收成本高

### Approach C — Collapse `50/51/52` into one “mainline journey” doc

- 用一张大文档同时承载 runtime-stage、operator-home、flagship journey
- `54` 作为分析 companion

**优点：**
- 对外表面更简单

**缺点：**
- 会把不同 truth layer 又揉回一起
- 违背当前 packet 已建立的分层方向

## 3. Design decision

采用 **Approach A**。

下一轮减法把重点放在 **职责切分** 而不是 **文件数量减少**。先让 packet 内每张文档只回答一个主问题，再决定后续是否需要跨层折叠。

## 4. Target responsibility model

### 4.1 `50-family-aware-runtime-console-blueprint.md`

主问题：

> SharedBrain 如何作为 family-aware runtime stage 承接 family entry，并完成 one-way-in handoff？

保留内容：

- family umbrella -> SharedBrain handoff
- runtime-stage first hop
- one-way-in handoff
- SharedBrain 作为 runtime console 的 boundary rules

应弱化/移出：

- operator-home object 细节
- flagship journey backplane 清单
- scenario matrix

### 4.2 `51-operator-home-blueprint.md`

主问题：

> work 完成后，用户回到哪里继续、回顾、解释和复用结果？

保留内容：

- operator-home definition
- result-home object truth
- continue / recall / review loop
- completion point 语义

应弱化/移出：

- one-way-in handoff 重复解释
- sibling backplanes 清单
- scenario enumeration

### 4.3 `52-flagship-research-result-home-journey.md`

主问题：

> 第一条 default family product path 是什么，SharedBrain 和 sibling backplanes 在其中怎么分工？

保留内容：

- first meaningful task
- journey host
- journey backplanes
- continuation loop in the context of flagship journey

应弱化/移出：

- operator-home object model 细节
- family umbrella/runtime-stage 通用定义
- mixed-audience architecture analysis

### 4.4 `54-sharedbrain-architecture-journey-scenario-analysis.md`

主问题：

> 从 current-state / target-state / journey / scenario 四个维度，如何综合解释当前收敛状态？

保留内容：

- current-state architecture analysis
- target-state convergence analysis
- user journey synthesis
- scenario map
- convergence recommendations

应弱化/移出：

- 把 `50/51/52` 已定下的 truth 再完整讲一遍
- 以 blueprint 口吻重述 runtime-stage / operator-home / flagship path

## 5. Editing strategy

本轮不追求“重写”，只做三类动作：

1. **删重复段落**
   - 同一句话在相邻两页都出现时，只保留在职责更上游的一页。
2. **换成指向句**
   - 下游页只保留一到两句桥接，再显式回指上游页。
3. **补守卫测试**
   - 为四张文档增加“主问题/禁区”级别的 focused assertions，防止后续又漂回重复。

## 6. Non-goals

- 不修改 root/docs hub 主线 wording
- 不在本轮重写 operations / user guide
- 不新增新的 architecture companion 页
- 不回退已通过验证的 runtime-home / result-home 主线

## 7. Success criteria

本轮完成后，读者应能快速回答：

1. 为什么 `50` 是 runtime-stage truth，而不是 operator-home truth
2. 为什么 `51` 是 result-home / home-object truth，而不是 journey host truth
3. 为什么 `52` 是 flagship path truth，而不是 general runtime narrative
4. 为什么 `54` 是 synthesis companion，而不是第四张 blueprint

同时，四张文档之间应满足：

- 可以互相引用，但不再大段重复
- packet router 仍然稳定
- focused tests 能抓住职责漂移

## 8. Validation

应增加或更新的验证方向：

- `test_family_aware_runtime_console_blueprint.py`
- `test_operator_home_blueprint.py`
- `test_flagship_research_journey_blueprint.py`
- `test_sharedbrain_architecture_journey_analysis_doc.py`

验证目标不是字面完全一致，而是：

- 每页保住自己的主问题
- 每页不再承载明显属于别页的重段落

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/superpowers/specs/2026-05-25-architecture-packet-reduction-design.md
```

## 📚 文档位置

- spec：本文件
- target packet：`docs/20-architecture/50-family-aware-runtime-console-blueprint.md`
- target packet：`docs/20-architecture/51-operator-home-blueprint.md`
- target packet：`docs/20-architecture/52-flagship-research-result-home-journey.md`
- target packet：`docs/20-architecture/54-sharedbrain-architecture-journey-scenario-analysis.md`

## 🔄 如何更新本文件

- 当 packet 内目标职责再次变化时更新
- 如果决定从 packet 内减法升级到跨层减法，先更新 approaches 和 scope
- 修改后重新执行 `context_compiler --validate`
