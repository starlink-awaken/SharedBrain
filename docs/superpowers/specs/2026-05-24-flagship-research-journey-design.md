---
Type: LeafNavigator
Status: DRAFT
Version: 1.0.0
Owner: '@Copilot'
Created: 2026-05-24
Updated: '2026-05-29'
Layer: L1
Domain: product-strategy
Summary: Design for making the SharedBrain-hosted research/result-home chain the first flagship family journey without replacing the runtime-core first-success path.
---

# SharedBrain Flagship Research Journey Design

## 🗺️ 位置与职责

本文件把 SharedBrain 从 operator-home truth 再推进到 flagship-path truth。重点不再只是 “home 是否存在”，而是 **family 的第一条完整高价值场景** 应该如何落到 SharedBrain、如何调用 sibling backplanes，以及如何避免再次和 runtime-core 主链打架。

## 📁 路由表

- 产品入口：`../../../README.md`
- 产品架构：`../../../PRODUCT_ARCHITECTURE.md`
- workspace portfolio strategy：`2026-05-28-workspace-portfolio-control-plane-strategy-design.md`
- operator-home blueprint：`../../../docs/20-architecture/51-operator-home-blueprint.md`
- flagship journey blueprint：`../../../docs/20-architecture/52-flagship-research-result-home-journey.md`
- active program：`../../../docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`

## ✍️ 操作规范

- 只定义第一条 flagship journey，不并行展开 status / orchestration / packaging 等 secondary journeys。
- 必须同时解释清楚 **runtime-core first-success path** 与 **family flagship scenario** 的关系。
- sibling repos 优先按 journey backplanes / engines 解释，而不是 default first-hop tools。
- product completion point 必须落在 SharedBrain 的 result-home continuation，而不是 subsystem output。

## 🔗 依赖关系

- 依赖 `README.md` 与 `PRODUCT_ARCHITECTURE.md` 提供 runtime-core truth
- 依赖 `2026-05-28-workspace-portfolio-control-plane-strategy-design.md` 提供 portfolio composition priority
- 依赖 `51-operator-home-blueprint.md` 提供 home truth
- 被 `52-flagship-research-result-home-journey.md` 与后续 implementation plan 使用

## 1. Problem

SharedBrain 已经有 hierarchy truth、runtime-stage truth 与 operator-home truth，但旗舰场景仍有三处漂移：

1. **runtime-first-success 与 flagship scenario 混在一起**
   - README / PRODUCT_ARCHITECTURE 已经把 `init -> doctor -> daemon start -> task/results/pulse` 收成默认 first-success 主链
   - 但 family 级最强场景仍需要一个更完整的高价值 journey
2. **research backplane 组还没有完全锁定**
   - 旧叙事把 `pallas / minerva / ontoderive / Agora / KOS` 都放进 flagship backplanes
   - 新 portfolio strategy 已经给出更清晰的 Priority A：`minerva + sophia + kronos + SSOT`
3. **result-home completion point 仍然容易被 subsystem 输出抢走**
   - 如果旗舰场景直接落到 sibling repo，就会削弱 SharedBrain 的 operator-home 价值

如果这一层不重新定义，SharedBrain 会继续同时声称 “runtime 主入口” 与 “research 主入口”，但用户无法区分哪条是 activation chain，哪条是 family 的高价值完整场景。

## 2. Approaches considered

### Approach A — direct research-engine host

- 让用户尽快进入 `minerva` 或其他研究引擎
- SharedBrain 只保留薄路由和结果回收

**优点：**

- 对 deep-research 用户最直接
- 看起来离 specialist capability 最近

**缺点：**

- 会重新制造多个 first hop
- SharedBrain 的 operator-home 价值被压扁成返回页
- 不符合当前 runtime-core truth

### Approach B — SharedBrain-hosted flagship chain (**recommended**)

- 先以 runtime-core 主链激活 SharedBrain
- 再由 SharedBrain 发起 **research -> evidence -> result-home -> continue**
- `minerva + sophia + kronos + SSOT` 作为 Primary Priority A journey backplanes

**优点：**

- 同时保住 runtime-core first-success 与 family flagship scenario
- 与 portfolio control-plane strategy 完全对齐
- SharedBrain 能稳定拥有结果回收、治理、证据与继续动作

**缺点：**

- 需要在文案上明确区分 activation chain 与 flagship scenario
- 对 journey orchestration contract 的要求更高

### Approach C — builder / protocol-led flagship

- 以 MCP / plugin / federation / connector 接入作为第一条强场景
- research 作为第二阶段能力

**优点：**

- 对 builder 人群很友好
- 容易把 growth surfaces 讲清楚

**缺点：**

- 不适合作为当前 family 的最强外部价值
- 会把 SharedBrain 的 operator-home 叙事拉回 platform/tooling story

## 3. Design decision

采用 **Approach B — SharedBrain-hosted flagship chain**。

结论是：

- **runtime-core first-success path** 仍然保持为：
  `bin/bos init -> bin/bos doctor -> bin/bos daemon start -> bin/bos task submit -> results -> pulse`
- **flagship research journey** 则是 SharedBrain 在 runtime-home 激活之后承载的第一条 family-complete scenario
- 这条 scenario 的主价值是：把 research work 变成带 evidence、knowledge sink、result-home 和 follow-up loop 的可继续对象

## 4. Journey contract

### 4.1 Activation anchor

用户先通过 SharedBrain 的 runtime-home 主链进入系统，而不是直接被导向某个 sibling repo：

1. `bin/bos init`
2. `bin/bos doctor`
3. `bin/bos daemon start`
4. `bin/bos task submit --intent "<research goal>"`

前 3 步是 activation / readiness；第 4 步才进入旗舰研究场景。

### 4.2 Flagship stages

旗舰场景的 canonical stages 是：

1. **intent framing**
   - SharedBrain 接收研究目标、范围与约束
2. **research composition**
   - SharedBrain 选择要调用的研究 backplanes 与治理要求
3. **evidence-producing execution**
   - research / reasoning / ingestion / truth 写入可检查的 evidence chain
4. **result-home consolidation**
   - 输出必须回收到 SharedBrain result-home object，而不是停在引擎边界
5. **continue / recall / review**
   - 用户从同一个 home 继续提问、复盘、派生任务或提交治理动作

### 4.3 Completion rule

一条旗舰 research journey 只有在 SharedBrain 中形成了 **durable result-home object + next-step loop** 才算完成。单纯生成研究文本、外部链接或 subsystem artifact 不算 completion。

## 5. Backplane composition

### 5.1 Primary flagship backplanes

按最新 portfolio strategy，Primary Priority A chain 为：

- `minerva` — deep research engine
- `sophia` — symbolic reasoning / synthesis backplane
- `kronos` — ingestion and acquisition edge
- `SSOT` — truth sink / evidence-grounded knowledge home

它们共同形成 “研究 -> 推理 -> 摄取 -> 真相沉淀” 的旗舰闭环。

### 5.2 SharedBrain-owned surfaces

以下对象和责任由 SharedBrain 明确拥有：

- runtime-home entry
- task and approval orchestration
- evidence visibility
- result-home object assembly
- continue / recall / review loop
- journey explanation and next-step routing

### 5.3 Supporting but non-primary systems

`Agora`、`gateway`、MCP / plugin / federation 等能力仍然重要，但在这条旗舰 journey 中更适合作为：

- routing / service access surfaces
- growth and ingress planes
- optional connectors rather than the story-defining core chain

`pallas`、`ontoderive`、`eidos` 等更专业能力则保留在 expert-workbench later productization 轨道，不作为当前旗舰 journey 的 primary chain。

## 6. Result-home object contract

每次旗舰 research journey 至少要回收到一个可继续对象，包含：

- intent summary
- research result summary
- evidence / citations / execution lineage
- approval or governance context
- knowledge sink references
- suggested next actions
- recall / review handles

这保证用户不是“读完报告重新开始”，而是“拿着一个有状态对象继续工作”。

## 7. Boundary rules and non-goals

### 7.1 Boundary rules

1. SharedBrain 是 journey host，不是 family umbrella。
2. SharedBrain 是 operator home，不是 `minerva` / `sophia` / `kronos` / `SSOT` 的替代实现。
3. flagship journey 不能推翻 runtime-core first-success path。
4. result-home 必须比 subsystem raw output 更显眼。
5. growth surfaces 仍然是 opt-in extension planes，不是 runtime-core hard dependency。

### 7.2 Non-goals

本轮不做：

- builder-first 或 connector-first 的旗舰重排
- 把所有 expert workbench 纳入默认第一条 journey
- 跨仓大规模代码迁移
- frontend-first 视觉产品定义

## 8. Failure handling

1. **研究 backplane 不可用**
   - SharedBrain 仍然保留任务、错误、证据缺口与 reroute 建议
   - 不允许静默降级成“看起来成功”
2. **治理或审批阻塞**
   - 保持在 SharedBrain 的 task / approval loop 中显式可见
3. **部分结果可用**
   - 允许形成 partial result-home，但必须明确缺口、来源与下一步

## 9. Success criteria

This design is successful when reviewers can answer:

- why runtime-core first-success and flagship research journey are different but compatible
- why SharedBrain hosts the journey instead of deferring first hop to sibling tools
- why `minerva + sophia + kronos + SSOT` are the right primary backplanes now
- what makes the result-home object the actual completion point
- what remains outside the current flagship scope

## ✅ 验证与测试

```bash
python3 organs/D_Logos/organs/context_compiler.py --validate docs/superpowers/specs/2026-05-24-flagship-research-journey-design.md
```

## 📚 文档位置

- 产品入口：`README.md`
- 产品架构：`PRODUCT_ARCHITECTURE.md`
- home truth：`docs/20-architecture/51-operator-home-blueprint.md`
- flagship path truth：`docs/20-architecture/52-flagship-research-result-home-journey.md`
- active program：`docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`

## 🔄 如何更新本文件

- 当 family 默认 flagship path 变化时更新
- 当 runtime-core first-success 与 flagship scenario 的关系变化时同步更新
- 当 backplane role map / result-home object contract 变化时同步更新
- 修改后运行 `python3 organs/D_Logos/organs/context_compiler.py --validate ...`
