---
Type: LeafNavigator
Status: DRAFT
Version: 1.0.0
Owner: '@Copilot'
Created: 2026-05-28
Updated: '2026-05-28'
Layer: L2
Domain: workspace-strategy
Summary: Design for positioning SharedBrain as the Workspace portfolio control plane and operator home, classifying sibling repositories by role, and defining the long-range composition and productization path for the broader DigitalBrainOS family.
---

# Workspace Portfolio Control Plane Strategy Design

## 🗺️ 位置与职责

本设计回答一个更高层的问题：在整个 `Workspace` 项目族里，**SharedBrain 到底是什么、应该拥有什么、应该集成什么、未来三十六个月以上该如何演化**。

本轮不是代码实现设计，而是 **portfolio strategy / control-plane strategy**。目标是把当前分散的 sibling repos 收束成一套更稳定的家族分层、产品边界、组合优先级与长期 operating model。

## 📁 路由表

- family umbrella / project-set control plane：`../../../../DigitalBrainOS/README.md`
- current SharedBrain product thesis：`../../../README.md`
- active ecosystem program：`../../../docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`
- family hierarchy blueprint：`../../../docs/20-architecture/49-workspace-product-line-blueprint.md`
- family-aware runtime console blueprint：`../../../docs/20-architecture/50-family-aware-runtime-console-blueprint.md`
- operator-home blueprint：`../../../docs/20-architecture/51-operator-home-blueprint.md`
- flagship result-home journey blueprint：`../../../docs/20-architecture/52-flagship-research-result-home-journey.md`
- representative orchestration substrate：`../../../../agentmesh/README.md`
- representative protocol hub：`../../../../agora/README.md`
- representative deep research engine：`../../../../minerva/README.md`
- representative knowledge ingestion engine：`../../../../kronos/README.md`
- representative symbolic engine：`../../../../sophia/README.md`
- representative knowledge truth source：`../../../../SSOT/README.md`
- representative builder surface：`../../../../bos-skill-cli/README.md`

## ✍️ 操作规范

- 本设计采用用户已确认方向：`full_workspace_scan` + `balanced` + `36_months_plus`。
- 本设计采用已确认的主框架：**Portfolio control plane**。
- SharedBrain 的长期角色按已确认结论处理：**runtime host / operator home / composition control plane**。
- 本轮只定义角色分层、组合优先级、治理模型与后续 implementation-planning 切片，不直接展开跨仓大规模迁移。

## 1. Problem

当前 `Workspace` 已经形成一个真实的项目族，但仍存在四类结构性问题：

1. **多仓真实存在，但单一权威分层尚未稳定**
   - `DigitalBrainOS` 已经承担 project-set / family control plane 的角色
   - `SharedBrain` 已经承担 runtime control plane / operator home 的角色
   - 但外围 sibling repos 在整体中的归属、深度、优先级仍缺少一套统一说法
2. **大量 sibling capability 很强，但主入口仍容易漂移**
   - `agentmesh` / `MetaOS` / `eCOS` / `task-forge` 提供编排和方法能力
   - `minerva` / `sophia` / `kronos` / `SSOT` / `ontoderive` / `eidos` / `pallas` 提供研究与知识能力
   - `agora` / `gateway` / `iris` / `wps-*` / `bos-skill-cli` 提供协议、连接器和 builder surfaces
   - 但这些能力还没有完全通过一个统一宿主被产品化
3. **“项目集合”还没有完全升级成“可组合 portfolio”**
   - 目前更像一组相邻而强大的系统
   - 还不是一个由统一目录、统一契约、统一 journey surface 连接起来的家族产品
4. **如果不尽快固化边界，后续会继续发生多主入口和多控制面竞争**
   - 这会削弱 SharedBrain 的长期角色
   - 也会让 DigitalBrainOS、SharedBrain、各 sibling repo 的定位继续重叠

## 2. Current portfolio reading

本轮基于对 `Workspace` 下代表性 sibling repos 的定位语句抽样，得到以下判断：

1. `DigitalBrainOS`
   - 更像 **family umbrella / project-set control plane**
   - 负责愿景、蓝图、治理、标准、未来迁移目标
   - 不应承担默认日常执行宿主职责
2. `SharedBrain`
   - 已明确把自己定位为 **trusted runtime control plane / workspace ecosystem control plane / operator home**
   - 最接近未来 family 默认产品壳
3. orchestration substrates
   - `agentmesh`、`MetaOS`、`eCOS`、`task-forge`
   - 更像方法引擎、编排底座、跨进程运行时、共享执行框架
4. research / knowledge engines
   - `minerva`、`sophia`、`kronos`、`SSOT`、`ontoderive`、`eidos`、`pallas`
   - 提供研究、形式化推理、知识摄取、知识真相与专家工作台能力
5. protocol / connector / builder surfaces
   - `agora`、`gateway`、`iris`、`wps-office-mcp`、`bos-skill-cli`
   - 更像协议汇聚层、外部接入层、连接器层、builder growth surfaces

结论不是“把这些仓全部并到 SharedBrain 里”，而是：**SharedBrain 必须成为这些系统的默认宿主、组合层和产品化控制面**。

## 3. Approaches considered

### Approach A — SharedBrain centralized platform

- SharedBrain 逐步吸收大多数 sibling repo 的能力与入口
- 长期形成单一大平台

**优点：**

- 品牌和入口最统一
- 看起来最像“一个系统”

**缺点：**

- 迁移和治理成本极高
- 容易把实验仓、方法仓、专家能力仓过早吞并
- 很容易把 SharedBrain 重新做成庞杂母体

### Approach B — Portfolio control plane (**recommended**)

- SharedBrain 作为默认 runtime host / operator home / composition control plane
- sibling repos 保持独立演化，但通过统一 registry、journeys、contracts 被 SharedBrain 组合与治理

**优点：**

- 最符合当前仓库生态真实状态
- 既保留创新速度，也能逐步形成单一产品壳
- 更适合三十六个月以上的长期演化

**缺点：**

- 对边界治理要求更高
- 短期内需要接受“统一产品壳 + 多个独立引擎”的双层现实

### Approach C — Federated venture studio

- 把 `Workspace` 看成项目孵化器
- SharedBrain 只是其中一个旗舰产品，而不是唯一默认宿主

**优点：**

- 最灵活
- 最适合实验性探索

**缺点：**

- SharedBrain 长期主线会变弱
- 很难形成稳定的 family runtime thesis

## 4. Design decision

采用 **Approach B — Portfolio control plane**。

这意味着：

1. `DigitalBrainOS` 负责 **family blueprint / governance / program control**
2. `SharedBrain` 负责 **default runtime host / operator home / composition control plane**
3. sibling repos 主要作为 **engines / connectors / builder surfaces / expert workbenches** 被 SharedBrain 编排和产品化

SharedBrain 的价值不在于替代所有 sibling repo，而在于：

- 提供唯一默认主入口
- 承载统一会话、任务、治理、证据和结果闭环
- 把离散能力组织成连续用户旅程
- 让整个 family 从“仓库集合”升级成“可组合 portfolio”

## 5. Portfolio layer model

建议把整个 `Workspace` 长期固定成以下五层。

### 5.1 Family / program layer

代表：`DigitalBrainOS`

职责：

- 愿景、蓝图、治理、路线、规则
- family hierarchy 和未来迁移原则
- program-level standards

不承担：

- 默认 operator workflow
- 日常 runtime host

### 5.2 Control plane / operator-home layer

代表：`SharedBrain`

职责：

- 默认产品入口
- runtime stage
- session / task / approval / result-home / memory / evidence
- cross-project directory and integration contracts
- family-facing operator experience

### 5.3 Substrate / engine layer

代表：`agentmesh`、`MetaOS`、`eCOS`、`task-forge`

职责：

- 编排、调度、执行方法、系统级 runtime、agent cooperation

使用原则：

- 强后台、弱前台
- 作为 SharedBrain 背后的 engine layer
- 不再长期维持与 SharedBrain 平行竞争的主入口叙事

### 5.4 Knowledge / reasoning layer

代表：`minerva`、`sophia`、`kronos`、`SSOT`、`ontoderive`、`eidos`、`pallas`

职责：

- 研究、推理、摄取、知识沉淀、知识治理、专家工作流

使用原则：

- 先保留专业能力边界
- 再由 SharedBrain 选择性产品化为正式 journeys

### 5.5 Tooling / protocol / edge layer

代表：`agora`、`gateway`、`iris`、`wps-office-mcp`、`bos-skill-cli`

职责：

- MCP / A2A / CLI / connector / packaging / external app integration

使用原则：

- 对 SharedBrain 来说，这一层是增长表面与接入层
- 它们应服务于 SharedBrain 的 capability registry 和 builder ecosystem

## 6. What SharedBrain should own

SharedBrain 长期应该**拥有**：

1. default runtime host
2. operator home
3. family-facing journey surface
4. unified task / result / evidence loop
5. approvals, governance, and policy enforcement
6. capability registry / project cards / integration contracts
7. cross-system observability and state explanation

SharedBrain 应该**集成**：

1. orchestration engines
2. research engines
3. knowledge engines
4. connector hubs
5. builder packaging surfaces

SharedBrain **不应该重造**：

1. 每个 sibling repo 已经形成的专用推理内核
2. 每个专家工作台的全部原生工作流
3. 每个底层 runtime 的独立实现细节

## 7. Composition priority

建议的组合优先级如下。

### Priority A — flagship journey chain

`minerva` + `sophia` + `kronos` + `SSOT`

目标：

- 形成 SharedBrain 默认旗舰主链
- 把“研究 -> 证据 -> 知识沉淀 -> 后续动作”做成 family 最强体验

理由：

- 这条链天然最接近 SharedBrain 已有的 result-home / operator-home 定位
- 也最容易形成清晰的外部价值主张

### Priority B — protocol and connector ingress

`agora` + `gateway` + `iris` + `wps-office-mcp`

目标：

- 让外部应用、服务、连接器、MCP/A2A surfaces 统一纳入 SharedBrain 接入层

理由：

- 没有稳定 ingress，portfolio 很难真正成为统一 control plane

### Priority C — orchestration engines behind the host

`agentmesh` + `MetaOS` + `task-forge` + `eCOS`

目标：

- 统一为 SharedBrain 背后的 engine layer
- 对用户隐藏大部分复杂性

理由：

- 编排底座必须强，但不该继续直接竞争产品壳

### Priority D — builder growth surface

`bos-skill-cli` 及相关 skills / packaging surfaces

目标：

- 形成清晰 builder 黄金路径
- 让扩展 SharedBrain 成为第二增长飞轮

### Priority E — expert workbench later productization

`ontoderive` + `eidos` + `pallas` 等更专业的知识工程工具

目标：

- 暂时保持专家入口
- 等前四级稳定后，再纳入正式 product journeys

## 8. Long-range evolution path

建议按四个阶段演化，而不是按仓库逐个处理。

### Stage 1 — Host convergence

目标：

- 把 SharedBrain 做成真正稳定的 family runtime host
- 固化入口、任务、审批、结果、记忆、证据闭环

产出标志：

- 用户默认不必离开 SharedBrain 才能完成旗舰任务
- sibling capabilities 能以稳定 contract 接入 SharedBrain

### Stage 2 — Portfolio composition

目标：

- 把 sibling repos 从“很多独立项目”变成“一个可组合 portfolio”
- 建立 registry、cards、contract、state explanation

产出标志：

- SharedBrain 能解释每个 capability 是什么、归属何层、如何使用

### Stage 3 — Journey productization

目标：

- 按少数高价值 journeys 收束 family 能力
- 让 repo 结构退到后台，journey 成为前台产品

建议优先旅程：

1. research / evidence
2. operator / governance
3. builder / extension
4. connector / integration

### Stage 4 — Federated family OS

目标：

- 支持多 workspace、多角色、多组织、多策略域
- 让 family 从个人/实验级生态，演化成可复制的 portfolio operating system

## 9. Operating model

要让这条路线长期成立，必须同时建立以下 operating model。

### 9.1 One host rule

对默认用户来说，`SharedBrain` 是唯一默认主入口。  
其他 repo 可以作为专业入口存在，但不再争夺 family default runtime identity。

### 9.2 Capability maturity ladder

每个 sibling capability 按统一梯度晋升：

1. experiment
2. integrated capability
3. managed journey component
4. first-class SharedBrain surface

这样可以持续回答：

- 是否纳入 SharedBrain
- 纳入多深
- 是否仍保留独立入口

### 9.3 Family registry and project cards

每个项目应有统一 project card，至少说明：

- 角色层级
- 能力类别
- 接入协议
- 依赖关系
- 当前成熟度
- 是否已经被 SharedBrain 产品化

### 9.4 Journey-first product management

后续 roadmap 应优先按 journey 规划，而不是按 repo 规划。  
repo 是供给层，journey 才是产品层。

### 9.5 Drift prevention

未来最需要持续治理的是：

- 多主入口
- 多控制面
- 同类能力重复建设
- protocol surface 漂移
- 强能力没有统一产品壳

## 10. Anti-goals

本设计明确避免以下方向：

1. 不把 SharedBrain 做成一个吸收全部 sibling repo 的超大单体
2. 不把每个强引擎都包装成独立 family 主入口
3. 不在没有 capability registry 的情况下直接做 portfolio 统一 UI
4. 不在 operator home 尚未稳定前，过早做大规模多租户/组织化复杂度

## 11. Recommended next planning slice

这份 strategy spec 之后，最值得进入 implementation planning 的不是“再分析更多仓库”，而是从下面三条里选一个做第一波：

1. **Portfolio registry slice**
   - 在 SharedBrain 中定义 project cards / capability cards / maturity ladder / routing registry
   - 先把 family 分层固化成系统对象
2. **Flagship research journey slice**
   - 把 `minerva + sophia + kronos + SSOT` 收束成 SharedBrain 的正式旗舰旅程
   - 让 SharedBrain 的长期价值主张落到最强主链
3. **Protocol ingress slice**
   - 把 `agora + gateway + iris + wps-*` 统一纳入 SharedBrain 的接入面
   - 解决外部 capability 如何被看见、注册、调用、治理

推荐顺序：

1. `portfolio_registry`
2. `flagship_research_journey`
3. `protocol_ingress`

因为没有 registry，就没有稳定 portfolio；没有旗舰旅程，SharedBrain 就缺少最强主价值；没有 protocol ingress，组合层就难以扩展。
