---
Type: LeafNavigator
Status: CURRENT
Owner: '@Prime'
Updated: '2026-05-16'
Layer: L1
Domain: docs/plans
Authority: docs/25-implementation/milestones/tech-debt-tracker.md
Summary: 下一阶段增长治理路线图，聚焦 observability、continuity、ecosystem productization、docs convergence 与 scenario proof。
Tags:
  - roadmap
  - productization
  - observability
  - continuity
  - ecosystem
  - governance
---

# SharedBrain B-OS 下一阶段增长治理路线图

> **当前性说明**：这是一份当前有效的阶段性路线图，承接最新产品/架构审计、技术债 SSOT 与综合白皮书结论。  
> **文档定位**：用于指导下阶段问题收敛顺序、owner map 冻结、增长带产品化和角色场景验证，不替代实现级 truth。

## 🗺️ 位置与职责

本文件位于 `docs/99-internal/02-plans/`，是 SharedBrain 当前下一阶段增长治理路线图。  
它的职责是把“增长带产品化、信息收敛、角色场景证据化”收束为一条可执行主线，供后续波次规划与实施对齐使用。

## 📁 路由表

| 关注点 | 位置 | 说明 |
|---|---|---|
| 技术债 SSOT | `docs/25-implementation/milestones/tech-debt-tracker.md` | 本路线图的上游事实源 |
| 模块成熟度路线图 | `docs/99-internal/02-plans/2026-04-27-module-maturity-uplift-plan.md` | 本路线图的成熟度背景 |
| 综合白皮书 | `docs/50-reference/whitepapers/30-sharedbrain-bos-comprehensive-whitepaper.md` | 本路线图的产品/架构结论来源 |
| 运行时主链 | `bin/bos`、`nucleus/Z-Microkernel/infrastructure/bos_daemon/`、`organs/D_Execution/` | 本路线图必须优先保护的核心链路 |
| 用户与运维入口 | `docs/01-users/`、`docs/03-operations/` | 本路线图要收敛的角色入口面 |

## 1. 问题定义

SharedBrain 已完成“运行阻断债务清零”和“主链说明收敛”两项基础工作。下一阶段的重点，不再是清 failed/error，而是把增长带从“能力存在”推进为“产品可进入、运维可判断、治理可放行”的稳定切片。

当前最重要的四个问题是：

1. **可观测性 / 连续性仍偏窄**：已有能力，但 operator-ready 产品封装不足。
2. **插件 / MCP / 联邦仍偏技术面**：技术能力存在，但最小支持旅程与 operator/governance 语义不足。
3. **文档与历史面仍偏大**：truth / history / process 边界仍有误读成本。
4. **角色端到端证据仍不够强**：新用户、开发者、运维、治理负责人缺少统一的场景证明包。

## 2. 核心原则

### 2.1 不变中心

所有下一阶段演进都必须保护当前运行时主链：

```text
CLI -> daemon / control plane -> BOS-URI routing -> execution / swarm / workers
```

### 2.2 分层约束

继续遵守：

```text
organs/D-* -> nucleus/Z-Microkernel -> nucleus/Z-Core -> nucleus/Z-Spore
```

### 2.3 推进原则

1. **主链不动**：任何增长带工作都不能稀释 runtime core。
2. **场景先行**：按角色旅程推进，而非按零散模块 patch 推进。
3. **证据闭环**：每条主线都必须有 owner、truth、validation、docs、exit criteria。
4. **产品化优先**：先解决“能不能理解/进入/判断/恢复”，再堆叠 richer surface。

## 3. 双层规划

### 3.1 30 天执行波次

#### Track A｜Baseline + KPI Freeze

目标：先冻结 owner map、truth object、KPI 和退出条件，防止增长带继续碎片化。

输出：

- observability / continuity / ecosystem / docs convergence 四条主线的 owner map
- 每条主线的 canonical docs、truth objects、DoD、success KPI
- machine-readable baseline：`docs/04-releases/_truth/growth-consistency-baseline.json`
- 与 `tech-debt-tracker`、module maturity plan 的对齐结论

#### Track B｜Observability + Continuity Productization

目标：把 health / status / pulse / runbook / continuity 从窄能力升级成 operator-ready slice。

输出：

- 统一入口与角色视图
- continuity 最小 truth object、失败模式、恢复路径
- operator-focused validation bundle

#### Track C｜Plugin / MCP / Federation Productization

目标：把生态扩展面从“可用”推进到“可接入、可理解、可评估风险”。

输出：

- minimum supported journeys
- fail-close contract、错误分类、operator 判断依据
- core path 与 growth path 的边界表达

**Track C 交付产物（已完成）：**

| 产物 | 路径 |
|---|---|
| 生态产品化边界文档 | `docs/03-operations/ecosystem-productization-profile.md` |
| Operator 回滚手册 | `docs/03-operations/ecosystem-rollback-runbook.md` |
| 治理就绪检查表 | `docs/03-operations/ecosystem-governance-readiness.md` |
| 最小支持旅程 JSON | `docs/04-releases/_truth/ecosystem-supported-journeys.json` |
| 失败关闭合约 JSON | `docs/04-releases/_truth/ecosystem-fail-close-contract.json` |
| Operator 就绪 JSON | `docs/04-releases/_truth/ecosystem-operator-readiness.json` |

**Track C 证明产物：**

- `analysis/wave5_evidence/S11_federation_multinode.log`
- `analysis/wave5_evidence/S14_mcp_synapse_hello.log`
- `analysis/wave5_evidence/S14_synapse_http.log`
- `docs/04-releases/_truth/plugin-lifecycle-productization.json`

#### Track D｜Docs Convergence + Scenario Proof

目标：压缩信息散度，并把四类角色的端到端证据包建立起来。

输出：

- product / architecture / operations / FAQ / whitepaper 的 source map 更新
- truth / history / process 的进一步边界说明
- 新用户 / 开发者 / 运维 / 治理负责人四条场景证明包

### 3.1A 冻结矩阵（baseline / KPI / DoD）

| Track | Owner scope | Truth object / canonical docs | Success KPI(s) | Exit criteria / DoD | Key evidence commands / proof artifacts |
|---|---|---|---|---|---|
| Track A｜Baseline + KPI Freeze | `docs/99-internal/02-plans/` 规划 owner，联动 debt governance 与 D-Logos 文档验证 gate；`@Prime` 负责最终放行 | `docs/04-releases/_truth/growth-consistency-baseline.json`；本路线图；`docs/25-implementation/milestones/tech-debt-tracker.md`；`docs/99-internal/02-plans/2026-04-27-module-maturity-uplift-plan.md` | 四条增长主线均冻结 owner / truth / KPI / DoD / evidence；与 tech-debt tracker、module maturity plan 无冲突 | 本文件与 `docs/04-releases/_truth/growth-consistency-baseline.json` 同步冻结矩阵并通过文档校验；后续 Track B/C/D 不再接受 `TBD owner` / `TBD KPI` / 未注明 truth 的实施项 | `python3 scripts/governance/validate_growth_consistency_baseline.py --baseline docs/04-releases/_truth/growth-consistency-baseline.json --strict --format text`；`python3 organs/D-Logos/organs/context_compiler.py --validate docs/99-internal/02-plans/2026-05-16-next-phase-growth-governance-roadmap.md`；proof artifact：`docs/04-releases/_truth/growth-consistency-baseline.json` |
| Track B｜Observability + Continuity Productization | D-Monitoring + continuity contract owner + ops/runbook 维护者；owner scope 只覆盖 operator-ready growth slice，不改 runtime core ownership | `docs/03-operations/monitoring.md`；`docs/03-operations/runbook.md`；`docs/04-releases/_truth/continuity-observability-contract.json` | operator 能按 `store -> sync -> restore -> recover` 闭环留存 CLI-first acceptance；`pulse` 作为默认 live observability 入口，`monitor` 仅兼容别名 | 统一 operator 入口、continuity failure mode、恢复路径、acceptance 字段（step/status/proof/timestamp）均已落到 canonical docs；不再把 continuity / observability 说明分散在临时文档 | `bos pulse --follow`；`bos daemon status`；`kubectl rollout status deploy/sharedbrain-bos -n sharedbrain`；proof artifact：runbook 中 continuity acceptance 记录 |
| Track C｜Plugin / MCP / Federation Productization | D-Gateway / ecosystem packaging / release governance；owner scope 负责扩展面 default path、readiness、rollback、fail-close 边界 | `docs/01-users/03-guides/role-ecosystem-packaging.md`；`docs/03-operations/federation-productization-profile.md`；`docs/04-releases/_truth/ecosystem-readiness-policy.json`；`docs/04-releases/_truth/federation-productization-profile.json` | extension / MCP / federation 各至少有 1 条 minimum supported journey；默认层级、readiness level、rollback / fail-close 约束可直接引用 | role package、federation tier、ecosystem readiness 已能回答“默认走哪条路、何时 fail-close、失败后回退到哪条 core path”；不把 ecosystem surface 描述成 baseline runtime core | proof artifacts：`analysis/wave5_evidence/S11_federation_multinode.log`、`analysis/wave5_evidence/S14_mcp_synapse_hello.log`、`analysis/wave5_evidence/S14_synapse_http.log`、对应 `_truth/*.json` |
| Track D｜Docs Convergence + Scenario Proof | D-Logos / docs hub maintainer / role-entry maintainer；owner scope 负责 source map、entry routing、scenario evidence pack 收敛 | `docs/01-users/README.md`；`docs/03-operations/README.md`；`docs/50-reference/whitepapers/30-sharedbrain-bos-comprehensive-whitepaper.md`；本路线图 | 4 类角色（新用户 / 开发者 / 运维 / 治理负责人）均有从入口文档到证据包的明确路径；docs 明确区分 truth / history / process 与 core / growth / experimental | users / operations / whitepaper / roadmap 的 source map 可互相对齐；四类角色证明包被命名且可追溯；后续文档收敛只增量更新 source map，不做无界重写 | proof artifacts：`analysis/wave5_evidence/S01_cli_init.log`、`analysis/wave5_evidence/S03_bos_uri_cross_domain.log`、`analysis/wave5_evidence/S04_governance_flow.log`、`analysis/wave5_evidence/S16_governance_observability_bridge.log`、`analysis/wave5_evidence/S18_e2e_fullchain.log` |

### 3.2 90 天路线图

#### Phase 1｜增长带形成最小产品切片

成功标志：

- observability、continuity、plugin/MCP/federation 均具备入口、owner、truth、focused validation。

#### Phase 2｜角色旅程闭环

成功标志：

- 四类角色均能从入口文档走到运行证据与恢复路径。

#### Phase 3｜成熟度上台阶

成功标志：

- 增长带不再以临时 patch 接入，而是按照统一模板推进：
  - owner
  - truth
  - contract
  - docs
  - validation
  - rollout evidence

## 4. 优先级排序

| 优先级 | 问题 | 为什么先做 |
|---|---|---|
| P0 | Baseline/KPI/owner 冻结 | 不先冻基线，后续工作会再次碎片化 |
| P0 | Observability + Continuity 产品化 | 直接影响 operator 体验与系统可信度 |
| P0 | Ecosystem 产品化 | 直接影响插件/MCP/联邦从“能力”到“产品”的跃迁 |
| P1 | Docs convergence | 直接影响认知成本与产品表达稳定性 |
| P1 | Scenario proof | 决定是否真的“可交付”，而不只是“可运行” |

## 5. 结构化执行项

| TODO | 说明 | 依赖 |
|---|---|---|
| `nextphase-baseline-kpi-freeze` | 冻结 owner map、truth、KPI、DoD | 无 |
| `nextphase-observability-continuity` | 做 operator-ready 产品切片 | baseline |
| `nextphase-ecosystem-productization` | 做 plugin/MCP/federation 最小支持旅程 | baseline |
| `nextphase-doc-convergence` | 做 source map、truth/history/process 收敛 | baseline |
| `nextphase-scenario-proof` | 做四类角色端到端证明包 | 依赖前三项 |

## 6. 关键文件面

- `docs/25-implementation/milestones/tech-debt-tracker.md`
- `docs/99-internal/02-plans/2026-04-27-module-maturity-uplift-plan.md`
- `docs/20-architecture/`
- `docs/01-users/`
- `docs/03-operations/`
- `docs/50-reference/whitepapers/30-sharedbrain-bos-comprehensive-whitepaper.md`

## 7. 退出标准

- 每条增长带主线均有明确 owner / truth / KPI；
- 至少 4 条角色旅程具备端到端证据包；
- 文档入口能清楚区分 core / growth / experimental；
- observability、continuity、plugin/MCP/federation 形成可解释、可进入、可运维的产品切片；
- 不破坏现有主链与架构依赖箭头。

## 8. 风险与防偏策略

| 风险 | 防偏策略 |
|---|---|
| 增长带产品化误伤主链 | 以 runtime mainline 为硬约束，任何工作不得改变主链 ownership |
| 信息收敛演变为全量重写 | 只做 source-map / router / boundary 收敛，不做无界重写 |
| 生态能力继续停留在“技术存在” | 强制 minimum supported journey + fail-close contract + operator 语义 |
| 无 owner 导致推进碎片化 | 所有主线先做 baseline freeze，再做能力切片 |

## 9. 推荐执行顺序

1. 冻结 baseline / KPI / owner map
2. 并行推进 observability-continuity、ecosystem productization、docs convergence
3. 收口到 scenario proof
4. 以角色旅程成功率而非组件存在率作为下阶段完成标准

## ✍️ 操作规范

- 本文件用于“下一阶段”路线图，不直接记录实现级 truth。
- 若某项进入正式实施，应同步迁移到 `docs/25-implementation/` 或形成对应执行计划。
- 若后续事实与本路线图冲突，以 `tech-debt-tracker.md`、实际代码和验证输出为准。
- 不把 plugin / MCP / federation / continuity 的增长带成熟度写成与 runtime core 同级。

## 🔗 依赖关系

- 上游：`docs/25-implementation/milestones/tech-debt-tracker.md`
- 上游：`docs/99-internal/02-plans/2026-04-27-module-maturity-uplift-plan.md`
- 上游：`docs/50-reference/whitepapers/30-sharedbrain-bos-comprehensive-whitepaper.md`
- 下游：后续 next-phase 执行 plans、scenario proof 文档、growth-lane rollout 记录

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/99-internal/02-plans/2026-05-16-next-phase-growth-governance-roadmap.md
```

## 📚 文档位置

- 当前路线图：本文件
- 技术债 SSOT：`docs/25-implementation/milestones/tech-debt-tracker.md`
- 模块成熟度路线图：`docs/99-internal/02-plans/2026-04-27-module-maturity-uplift-plan.md`
- 综合白皮书：`docs/50-reference/whitepapers/30-sharedbrain-bos-comprehensive-whitepaper.md`

## 🔄 如何更新本文件

- 每轮 next-phase 规划调整后，先核对 tech-debt tracker 与白皮书结论，再更新本文件。
- 若 30 天执行波次转入实施，新增对应计划文件并更新 `docs/99-internal/02-plans/AGENTS.md` / `README.md`。
- 若本路线图完成并只保留为记录，应迁移到 `docs/90-internal/` 或归档目录。
