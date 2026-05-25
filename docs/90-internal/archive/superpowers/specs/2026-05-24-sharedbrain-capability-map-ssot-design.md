---
Type: LeafNavigator
Status: DRAFT
Version: 1.0.0
Owner: '@Copilot'
Created: 2026-05-24
Updated: '2026-05-24'
Layer: L1
Domain: product-strategy
Summary: Draft design for the first Runtime Console Productization sub-project: a SharedBrain capability map SSOT for ecosystem classification, integration shape, and operator visibility.
---

# SharedBrain Capability Map SSOT Design

## 🗺️ 位置与职责

本文件定义 `Runtime Console Productization for Ecosystem Control Plane` 的第一个子项目：先把 SharedBrain 与 sibling projects 的能力地图做成统一真相源。它回答的是“SharedBrain 如何解释整个生态的能力版图”，而不是直接实现 Runtime Console UI。

## 📁 路由表

- 当前 active program：`docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`
- 产品层 companion：`docs/20-architecture/43-ecosystem-control-plane-model.md`
- 上一轮总设计：`docs/superpowers/specs/2026-05-24-sharedbrain-ecosystem-control-plane-design.md`
- 后续实现计划：待本 spec review 后生成

## ✍️ 操作规范

- 先冻结 capability classification，再扩 control-plane verbs 与 operator journey。
- 先做 SSOT，再做 UI / CLI / MCP surface。
- 生态映射默认采用 integration-first，不把 sibling projects 直接当作 SharedBrain 内部模块。
- 任何 capability entry 都必须能说清楚 ownership、integration shape、operator visibility 和 governance implication。

## 🔗 依赖关系

- 依赖 `docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`
- 依赖 `docs/20-architecture/43-ecosystem-control-plane-model.md`
- 被后续 verbs taxonomy、operator journey、runtime console productization 实施计划消费

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/90-internal/archive/superpowers/specs/2026-05-24-sharedbrain-capability-map-ssot-design.md
```

## 📚 文档位置

- active program：`docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`
- ecosystem control plane model：`docs/20-architecture/43-ecosystem-control-plane-model.md`

## 🔄 如何更新本文件

- 当 capability classes、sibling-project role map、或 SSOT shape 变化时更新
- 当后续决定把 verbs taxonomy 与 capability map 合并时更新 scope
- 修改后运行 `context_compiler --validate`

## 1. Problem statement

SharedBrain 已经完成产品定位和 active program 收敛，但“生态控制面”还缺一个可以被后续所有 surface 复用的能力真相源。当前文档里有 role map、有 active goals，也有一些架构 companion 描述，但还没有一份明确回答以下问题的 SSOT：

1. 哪些能力属于 SharedBrain runtime kernel 自身？
2. 哪些能力来自外部 sibling projects？
3. 每个外部项目在 SharedBrain 视角下是 substrate、service、registry、operator tool，还是 method engine？
4. 哪些能力当前是已接入、计划接入、概念保留？
5. 操作员应当从哪个 control-plane verb 和哪个 surface 观察或调用它？

如果不先冻结这层 capability map，后续 verbs taxonomy、operator journey、Runtime Console 信息架构会再次漂移成“每份文档都知道一点，但没有单一真相”。

## 2. Scope check

这一子项目只做 **capability map SSOT**，不同时做完整 verbs taxonomy、journey flow、或 runtime console UI。这样可以保持范围收敛：

- **In scope**
  - sibling projects 的 capability classification
  - integration shape 分类
  - operator-visible status / maturity / owner / surface metadata
  - machine-readable + human-readable 的双重 SSOT 设计
- **Out of scope**
  - 完整的 control-plane verbs semantics
  - runtime console 交互设计
  - daemon / CLI / MCP 实际 capability discovery runtime

## 3. Approaches considered

### Approach A — Docs-only matrix

只写一篇 Markdown 表格，把生态项目和能力分类列出来。

**优点**
- 成本最低
- 最快可读

**缺点**
- 后续很难被 CLI / tests / docs guard 复用
- 容易再次退化为“文档文本，没有结构化真相”

### Approach B — Machine-readable registry + human companion **(recommended)**

新增一份结构化 capability registry 作为 SSOT，再配一份面向阅读者的 companion doc 解释分类与边界。

**优点**
- 兼顾可读性与可复用性
- 后续可以自然接到 tests、docs guards、CLI / runtime console discovery surface
- 最适合作为 verbs taxonomy 和 operator journey 的上游输入

**缺点**
- 比 docs-only 多一个结构化资产
- 需要定义清晰 schema

### Approach C — Runtime endpoint first

先做一个 daemon / CLI capability discovery 接口，再让文档反向解释它。

**优点**
- 更接近最终产品体验

**缺点**
- 还没有统一 vocabulary 就进入 runtime，会把未冻结的模型直接写死到实现里
- 风险最高，不适合作为第一子项目

## 4. Design decision

选择 **Approach B**：先做 **machine-readable registry + human companion**。

原因：

1. 它能把“产品定位”进一步落到可执行 truth object。
2. 它给 verbs taxonomy 和 operator journey 提供稳定输入，而不是让后两者各自重新定义能力边界。
3. 它不要求立刻进入 runtime implementation，因此能在保持架构稳态的前提下推进产品化。

## 5. Proposed artifacts

### 5.1 Machine-readable SSOT

新增一份结构化 registry，建议路径：

`docs/99-internal/05-wip/active/20260524-ecosystem-capability-map.yaml`

每个 capability entry 至少包含：

- `capability_id`
- `display_name`
- `project`
- `classification` (`runtime_kernel | substrate | service | registry | operator_tool | method_engine`)
- `owner_view`
- `integration_shape` (`native | bos_uri | mcp | cli | service_adapter | planned`)
- `operator_visibility` (`hidden | inspectable | actionable`)
- `status` (`active | partial | planned | historical`)
- `primary_surface`
- `governance_notes`

### 5.2 Human companion doc

新增一份 companion 文档，建议路径：

`docs/20-architecture/44-ecosystem-capability-map.md`

职责：

- 解释 capability classes 的定义
- 解释 SharedBrain 如何看待 sibling projects
- 给出高层分组视图与 operator-facing interpretation
- 链接 machine-readable registry，但不代替它

### 5.3 Focused test/doc guard

新增 focused regression tests，建议覆盖：

- registry schema completeness
- required capability entries for `KOS / Agora / gateway / agentmesh / MetaOS / eCOS / Forge / bos-skill-cli`
- companion doc 与 active program / architecture companion 的词汇一致性

## 6. Data model

### 6.1 Registry unit

最小单位不是“project”，而是 **capability entry**。因为一个 sibling project 可能同时暴露多个不同形态的 capability。

示意结构：

```yaml
- capability_id: kos.semantic_retrieval
  display_name: KOS Semantic Retrieval
  project: KOS
  classification: substrate
  owner_view: external knowledge substrate
  integration_shape: service_adapter
  operator_visibility: inspectable
  status: planned
  primary_surface: runtime_console
  governance_notes: sharedbrain treats KOS as an external knowledge substrate, not a native runtime module
```

### 6.2 Classification semantics

- `runtime_kernel` — SharedBrain 自身持有的 canonical runtime capability
- `substrate` — 提供基础能力底座，但不是 SharedBrain 自身 truth owner
- `service` — 以服务形式接入
- `registry` — 主要承担目录/索引/注册角色
- `operator_tool` — 主要服务于操作员工作流
- `method_engine` — 提供认知/执行方法论或外部执行语义

### 6.3 Status semantics

- `active` — 已是当前 SharedBrain control plane 的明确组成
- `partial` — 有接入或映射，但不完整
- `planned` — 目标明确，尚未形成稳定接入
- `historical` — 历史上下文存在，但不是当前主线

## 7. Component boundaries

### Capability registry

唯一职责：保存结构化 capability truth。

### Capability map companion doc

唯一职责：解释 registry，帮助 reviewer / operator / planner 理解边界和分类。

### Test/doc guard

唯一职责：防止 capability map 漂移、漏项或词汇分叉。

后续如果要做 Runtime Console capability discovery，应该消费 registry，而不是重新定义第二份模型。

## 8. Error handling and drift rules

1. **No implicit classification** — 新增 sibling capability 时必须显式声明 classification。
2. **No prose-only additions** — 不能只在 companion doc 加一行说明，却不更新 registry。
3. **No surface-first ownership drift** — capability 不能因为某个 CLI/MCP surface 出现就被误判为 SharedBrain native。
4. **No hidden maturity claims** — `planned` 不能写成用户可立即操作的能力。

## 9. Testing strategy

### 9.1 Red-green guard strategy

第一批测试应先锁住：

1. 核心 sibling projects 全部必须出现在 registry 中
2. classification 只能取允许值
3. companion doc 必须引用 registry，并且使用统一 vocabulary

### 9.2 Verification slice

该子项目完成时，至少应验证：

```bash
python3 -m pytest tests/unit/test_ecosystem_capability_map.py -q --override-ini="addopts="
python3 organs/D-Logos/organs/context_compiler.py --validate docs/20-architecture/44-ecosystem-capability-map.md
python3 organs/D-Logos/organs/context_compiler.py --validate docs/99-internal/05-wip/active/20260524-ecosystem-capability-map.yaml
```

如果 `context_compiler` 不适用于 YAML，则改为专门的 schema-validation test，但目标不变：必须有自动化 guard。

## 10. Success criteria

这个子项目成功的标志是：

1. SharedBrain 对 ecosystem capability 的分类不再散落在多篇 prose 文档里
2. newcomer 可以从一份 capability map 看懂 sibling projects 的角色边界
3. 后续 verbs taxonomy 可以直接基于 capability entries 设计，而无需重新发明分类
4. Runtime Console 后续 capability discovery / inspect surface 有明确上游 SSOT

## 11. Risks and guardrails

### Risk: 把 project role map 和 capability entry 混为一谈

**Guardrail:** 保持 project role map 在产品/架构 companion，保持 capability map 以 capability entry 为最小单位。

### Risk: SSOT 做成纯内部资料，无法对外解释

**Guardrail:** machine-readable registry 和 human companion 必须同时存在。

### Risk: 过早把 verbs / journey 一起塞进来

**Guardrail:** 本子项目只给 verbs taxonomy 提供输入，不负责完整 verbs 设计。

## 12. Recommended next step

如果这个方向成立，下一步不是直接写代码，而是：

1. 用户 review 本 spec
2. 写 implementation plan
3. 用 TDD 落 capability registry、companion doc 和 focused tests
