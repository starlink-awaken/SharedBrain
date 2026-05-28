---
Type: LeafNavigator
Status: DRAFT
Version: 1.0.0
Owner: '@Copilot'
Created: 2026-05-28
Updated: '2026-05-28'
Layer: L2
Domain: product-strategy
Summary: Design for establishing a unified product architecture and user-journey hub, a runtime-core vs growth-surfaces boundary companion, and targeted top-level narrative truth sync across README, AGENTS, and user-entry docs.
---

# SharedBrain Unified Product Architecture, Runtime Boundary, and Truth Sync Design

## 🗺️ 位置与职责

本设计定义一轮**文档产品化收敛**：把 SharedBrain 当前已经分散存在的产品定位、架构主图、核心用户旅程与 runtime boundary 说明，收束成一套更稳定的官方入口结构。

目标不是重写整套 docs，也不是做开放式 narrative sweep，而是建立一个清晰 truth stack：

1. `README.md` 负责顶层价值主张与仓库入口
2. `docs/00-overview/product-architecture-overview.md` 负责官方统一总览枢纽
3. 新的 runtime boundary companion 负责讲透 runtime core vs growth surfaces
4. `docs/01-users/README.md` 与 `AGENTS.md` 负责把不同读者送到正确权威页

## 📁 路由表

- repo entry narrative：`../../../README.md`
- machine/runtime navigator：`../../../AGENTS.md`
- user docs router：`../../../docs/01-users/README.md`
- current overview hub candidate：`../../../docs/00-overview/product-architecture-overview.md`
- simplified architecture reference：`../../../docs/50-reference/53-architecture-simplified.md`
- first-task journey basis：`../../../docs/01-users/01-getting-started/03-first-task.md`
- CLI guide basis：`../../../docs/01-users/03-guides/cli-guide.md`
- active productization program：`../../../docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`

## ✍️ 操作规范

- 本轮采用用户已选定的方向：**overview_hub + hybrid + targeted_routing_sync**。
- 优先复用现有 `docs/00-overview/product-architecture-overview.md` 作为总览枢纽，不新增第二个同级“产品总览首页”。
- 新增的 boundary companion 必须直接、稳定、少术语化；它解释边界，不抢主入口职责。
- `README.md`、`docs/01-users/README.md`、`AGENTS.md` 只做定向同步与正确分流，不重复长篇架构正文。
- 涉及 MCP / plugin / federation 时，必须明确它们属于 **growth surfaces**，而不是 first-success 默认路径。

## 🔗 依赖关系

- 依赖 `README.md` 已有的 runtime control plane / result-home 主叙事。
- 依赖 `docs/00-overview/product-architecture-overview.md` 已存在的产品全景基础。
- 依赖 `docs/50-reference/53-architecture-simplified.md` 对物理层与语义层的架构解释。
- 依赖 `docs/01-users/01-getting-started/03-first-task.md` 与 `docs/01-users/03-guides/cli-guide.md` 提供 canonical first-success 与 CLI/runtime 事实。
- 依赖 active program 对 unified capability map、operator journey、integration model、architecture vocabulary 收敛方向的定义。

## 1. Problem

当前 SharedBrain 的主叙事已经逐步收敛到 runtime control plane / operator home / result-home loop，但面向不同入口的说明仍然分散：

1. **总览层缺少单一权威枢纽**
   - 有 overview、reference、user journey、README 等多处说明
   - 读者需要自行拼装“项目是什么、默认先理解什么、扩展能力在哪里”
2. **runtime core 与 growth surfaces 容易混读**
   - CLI / daemon / BOS-URI / result-home loop 是核心主路径
   - MCP / plugin / federation 是增长表面
   - 但当前入口文案仍可能把它们放到相近层级
3. **顶层入口叙事仍有轻度漂移**
   - `README.md`、`AGENTS.md`、`docs/01-users/README.md` 的职责基本合理
   - 但它们与总览页之间的关系还不够明确

结果是：新读者不容易在少量跳转内看明白 SharedBrain 的核心运行时主线；协作者也容易把 runtime core 和 ecosystem surfaces 混在一起理解。

## 2. Scope assumption

用户已明确选择：

> **主入口定位：** `overview_hub`

> **边界说明承载方式：** `hybrid`

> **统一范围：** `targeted_routing_sync`

> **设计方向：** `approach_a_hub_plus_boundary_companion`

因此本轮范围固定为：

1. 把现有 `product-architecture-overview.md` 升级为官方统一总览枢纽
2. 新增一页 runtime core vs growth surfaces 的边界 companion
3. 对 `README.md`、`AGENTS.md`、`docs/01-users/README.md` 做定向 narrative + routing sync
4. 只修与以上结构直接相关的少量相邻导语或互链

不纳入本轮的内容：

- 不做 broader top-level reshape
- 不重写 CLI guide、first-task、operations 主体内容
- 不做全仓 docs sweep
- 不把 MCP/plugin/federation 重写成默认主路径

## 3. Approaches considered

### Approach A — overview hub + boundary companion + targeted sync (**recommended**)

- 复用 `product-architecture-overview.md` 成为官方总览枢纽
- 新增独立 boundary companion 讲透 runtime core vs growth surfaces
- `README.md` / `AGENTS.md` / `docs/01-users/README.md` 只做分流与定位同步

**优点：**

- 与用户选定方向完全一致
- 能形成清晰 truth stack，而不是再造入口竞争
- 总览可读性与边界解释深度兼得

**缺点：**

- 需要同时维护两个 overview-adjacent 页面

### Approach B — README centered

- 把主要产品叙事压回 `README.md`
- overview 页只做补充说明

**优点：**

- 顶层入口最集中
- 变更面看起来较小

**缺点：**

- `README.md` 容易重新膨胀成大而全文档
- runtime boundary 容易再次被埋在入口叙事里

### Approach C — user-router centered

- 以 `docs/01-users/README.md` 作为主叙事枢纽
- overview 页更像产品介绍页

**优点：**

- 更贴近任务导向入口

**缺点：**

- 容易过度偏向“用户手册”视角
- 对内/对外统一 narrative 会更弱

## 4. Design decision

采用 **Approach A**。

本轮的关键不是新增更多“解释 SharedBrain 的页面”，而是建立稳定层次：

- `README.md` 说清“这是什么，先去哪”
- unified overview hub 说清“整体怎么理解”
- boundary companion 说清“核心与扩展如何分界”
- user / agent routers 说清“你接下来该走哪条路”

这样既能保持顶层入口简洁，也能让 runtime core vs growth surfaces 的边界有可引用、可维护的权威落点。

## 5. Deliverables

本轮交付固定为两页核心结果 + 三类定向同步。

### 5.1 Unified overview hub

目标文件：

- `docs/00-overview/product-architecture-overview.md`

承担职责：

1. SharedBrain 产品定位与适用场景
2. 正式统一产品架构图
3. 核心用户旅程总图
4. runtime core vs growth surfaces 摘要
5. 下一步去哪里

### 5.2 Runtime boundary companion

建议目标文件：

- `docs/00-overview/runtime-core-vs-growth-surfaces.md`

承担职责：

1. 定义 runtime core 的组成与默认理解范围
2. 定义 growth surfaces 的组成与进入条件
3. 解释 CLI / daemon / BOS-URI / result-home loop 与 MCP / plugin / federation 的关系
4. 澄清常见误解与边界判定

### 5.3 Targeted truth sync surfaces

固定触点：

- `README.md`
- `AGENTS.md`
- `docs/01-users/README.md`

可包含的直接相邻触点：

- unified overview hub 自身导语/互链
- 必要时的单个 overview-adjacent 入口页

## 6. Unified overview hub design

统一总览枢纽页应采用以下顺序。

### 6.1 What SharedBrain is

用一段高度收敛的定位回答：

- SharedBrain 是什么
- 它在 family / ecosystem 中处于什么角色
- 为什么默认主路径是 runtime-home / result-home loop，而不是生态扩展面

### 6.2 Scenario framing

用简洁矩阵说明至少三类主场景：

1. first-success / newcomer
2. operator / on-call
3. builder / integrator

目标是让读者快速知道自己属于哪条主旅程。

### 6.3 Unified product architecture diagram

必须提供一张正式架构图，表达至少三层：

1. **runtime core**
   - CLI
   - daemon
   - BOS-URI routing
   - task / result / observe loop
2. **governance and observability seams**
   - approvals
   - monitoring
   - policy / evidence / control-plane seams
3. **growth surfaces**
   - MCP
   - plugins
   - federation
   - external integration surfaces

这张图的目标不是讲所有实现细节，而是建立读者对“什么是核心、什么是扩展”的正确心智模型。

### 6.4 Core user journeys

必须提供一张总旅程图，至少覆盖：

1. first-success
2. operator / observe / approve
3. builder / integration

每条旅程要标出：

- 从哪个入口进入
- 经过哪些关键 surface
- 结果回到哪里
- 应继续看哪类文档

### 6.5 Runtime boundary summary

在 overview hub 中只放一个**可快速扫描的摘要表**：

- runtime core：默认必懂
- growth surfaces：按需进入
- 读者问题：应跳到哪个权威页

正文细节不在此处展开，统一链接到 boundary companion。

### 6.6 Where to go next

最后一节负责把读者导向：

- getting started / first task
- operations
- CLI guide
- runtime boundary companion
- ecosystem / MCP / plugin / federation 相关页

## 7. Runtime boundary companion design

该页采用解释型结构，不重复总览页的完整产品故事。

### 7.1 Boundary statement

先明确一句话原则：

> 默认 first-success、operator-home、result-home 所必需理解的部分，属于 runtime core；只有在扩展外部工具、生态能力、跨系统协同能力时才进入 growth surfaces。

### 7.2 Runtime core definition

明确包含：

- CLI as primary operator/user touchpoint
- daemon as runtime orchestrator
- BOS-URI as invocation/routing seam
- task submit / monitor / inspect / result-home continuation loop

### 7.3 Growth surfaces definition

明确包含：

- MCP as external tool and protocol bridge
- plugins as extensibility surface
- federation as cross-system / multi-node / ecosystem expansion surface

### 7.4 Relationship model

用图或表解释：

- growth surfaces 依附于 runtime core，而不是替代它
- CLI/daemon 可以调用或管理增长表面
- 但新读者与默认主旅程不需要先掌握这些扩展面

### 7.5 Common misreads

至少纠正以下误解：

1. “有 MCP server，所以 MCP 是默认主入口”
2. “plugin/federation 是 runtime core 的必备理解内容”
3. “architecture overview 与 integration overview 是同一职责”

## 8. Truth sync design

### 8.1 `README.md`

应收紧为：

- 顶层价值主张
- first-success / runtime-home 入口
- 指向 unified overview hub 的总览入口

不应膨胀为：

- 全量架构百科
- 详细 boundary 说明页

### 8.2 `AGENTS.md`

应同步：

- root navigation 中对 overview / user / operations / compatibility / growth surfaces 的路由层级
- machine-facing 语气下对 runtime core vs growth surfaces 的清晰区分

不应继续出现：

- 将兼容层、核心层、增长层并列混写为单一“都一样重要的入口”

### 8.3 `docs/01-users/README.md`

应同步：

- 它是任务型用户路线分发入口
- unified overview hub 是“先整体看懂”的权威页
- 两者互补，不互相取代

### 8.4 Adjacent sync limit

若实现过程中发现更远处文档也存在漂移，本轮只允许处理：

- 会直接误导当前主入口读者的导语
- 与新 truth stack 直接冲突的单跳互链

若需要多页级 sweep，应拆成新 spec。

## 9. Narrative and maintenance rules

为避免再次漂移，本轮应固化以下规则：

1. **单一职责**
   - `README.md`：仓库入口
   - overview hub：统一理解
   - boundary companion：边界解释
   - user router：做事入口
   - `AGENTS.md`：协作/机器导航
2. **少名词膨胀**
   - 复用现有术语
   - 不新增不必要的抽象层名
3. **growth surfaces 明示**
   - 任一入口一旦提到 MCP / plugin / federation，都必须说明其为按需进入的扩展面
4. **两跳可理解**
   - 新读者从 `README.md` 出发，最多两跳要能明白项目定位、默认主旅程和扩展入口分界

## 10. Non-goals

- 不改 runtime code 或协议实现
- 不重写 `docs/01-users/01-getting-started/03-first-task.md`、`docs/01-users/03-guides/cli-guide.md`、`docs/03-operations/*` 主体内容
- 不做跨整个 `docs/` 的 narrative rewrite
- 不把 MCP / plugin / federation 提升为默认 first-success 教学主轴
- 不新增多个平行“总览首页”

## 11. Success criteria

本轮完成后应满足：

1. `product-architecture-overview.md` 成为更明确的官方统一总览枢纽
2. 存在一页可直接引用的 runtime core vs growth surfaces 边界说明
3. `README.md`、`AGENTS.md`、`docs/01-users/README.md` 与上述两页之间形成稳定 truth stack
4. 新读者能在两跳内看懂：
   - SharedBrain 是什么
   - 默认先走哪条旅程
   - 何时再进入 MCP / plugin / federation
5. 协作者不会再从顶层入口把 runtime core 与 growth surfaces 混为一谈

## 12. Validation

实施完成后应验证：

1. 各入口之间不存在互相冲突的定位表述
2. 无死链或互链错位
3. overview hub 与 boundary companion 没有职责重叠到互相替代
4. `README.md`、`AGENTS.md`、`docs/01-users/README.md` 的角色仍清晰可辨

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/superpowers/specs/2026-05-28-unified-product-architecture-runtime-boundary-truth-sync-design.md
.venv/bin/python -m pytest tests/unit/test_overview_docs_quality.py tests/unit/test_product_architecture_docs_quality.py tests/unit/test_product_docs_navigation.py tests/unit/test_docs_role_entry_routing.py tests/unit/test_docs_truth_boundaries.py tests/unit/test_public_docs_quality.py -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no
```

## 📚 文档位置

- spec：本文件
- future overview hub surface：`docs/00-overview/product-architecture-overview.md`
- future boundary companion：`docs/00-overview/runtime-core-vs-growth-surfaces.md`

## 🔄 如何更新本文件

- 当 unified overview hub 的职责变化时更新第 6 节。
- 当 runtime core / growth surfaces 边界定义变化时更新第 7 节。
- 若 truth sync 范围扩大为多入口重构，停止扩写本文件，改开新 spec。
- 修改后重新执行 `context_compiler --validate`。
