---
Type: LeafNavigator
Status: CURRENT
Authority: docs/AGENTS.md
Layer: L1
Domain: docs/reports
Updated: 2026-05-17
Summary: SharedBrain 当前功能、场景与整体产品形态的 6 维评分雷达刷新版，纳入 ecosystem onboarding/recommendation 最新进展。
---
# SharedBrain B-OS 场景与功能多维评分雷达评估

> **文档定位**：过程分析稿，用统一评分口径把项目总体、主要场景、主要功能做成可复用的雷达评估。  
> **本次刷新重点**：纳入最近两轮 ecosystem productization、guided onboarding、surface recommendation 与治理真值的收口结果。

## 🗺️ 位置与职责

本文件位于 `docs/reports/`，属于过程分析与汇报材料。  
它的职责是把 SharedBrain 当前的功能族、关键场景和整体产品姿态收束为统一评分模型，并输出可复用的 JSON + SVG 雷达资产。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|---|---|---|
| `2026-05-17-capability-radar-assessment.md` | 评分结论与图表总览 | 需要快速查看雷达结论时 |
| `2026-05-17-capability-radar-assessment.json` | 机读评分数据 | 需要复用数据、重绘图表或对比历史时 |
| `assets/2026-05-17-overall-radar.svg` | 项目总体雷达图 | 汇报总体姿态时 |
| `assets/2026-05-17-scenarios-radar.svg` | 场景雷达图 | 比较场景成熟度时 |
| `assets/2026-05-17-functions-radar.svg` | 功能雷达图 | 比较功能能力面时 |

## 1. 评分模型

### 1.1 评分维度

| 维度 | 含义 |
|---|---|
| 产品价值 | 对业务、用户和平台长期价值的直接贡献 |
| 成熟度 | 当前稳定性、完成度、可复用性 |
| 可用性 | 是否容易理解、进入和上手 |
| 可运维性 | 是否容易观测、诊断与恢复 |
| 治理可控性 | 是否容易审批、审计、放行与追责 |
| 生态扩展性 | 是否容易与插件、MCP、联邦和外部系统衔接 |

### 1.2 分值口径

- `5` = 强 / 成熟 / 明显可交付
- `4` = 较强 / 基本成熟
- `3` = 可用但仍偏窄
- `2` = 方向清晰但仍在产品化
- `1` = 主要实验性或概念性 surface

### 1.3 本次证据来源

- `docs/reports/2026-05-16-capability-radar-assessment.md`
- `docs/01-users/02-core-concepts/product-capability-map.md`
- `docs/01-users/03-guides/comprehensive-user-guide.md`
- `docs/01-users/03-guides/role-ecosystem-packaging.md`
- `docs/04-releases/_truth/ecosystem-surface-manifest.json`
- `docs/04-releases/_truth/ecosystem-starter-kit-baseline.json`
- `docs/04-releases/_truth/ecosystem-decision-rubric.json`
- `docs/04-releases/_truth/ecosystem-adoption-gate.json`
- `docs/04-releases/_truth/ecosystem-operator-readiness.json`
- `docs/03-operations/ecosystem-productization-profile.md`

## 2. 项目总体雷达

![SharedBrain 总体雷达](assets/2026-05-17-overall-radar.svg)

| 维度 | 分数 |
|---|---:|
| 产品价值 | 4.7 |
| 成熟度 | 3.9 |
| 可用性 | 4.0 |
| 可运维性 | 4.1 |
| 治理可控性 | 4.4 |
| 生态扩展性 | 3.9 |

**总体判断**：

1. runtime 主链依旧是最强价值与成熟度来源。
2. 最近两轮 ecosystem 收口显著拉升了 **可用性** 和 **生态扩展性**。
3. 当前短板已不再是“没有生态面”，而是“如何把更多增长面继续做成默认可信、默认好选、默认能复用的产品体验”。

## 3. 场景雷达

![SharedBrain 场景雷达](assets/2026-05-17-scenarios-radar.svg)

| 场景 | 产品价值 | 成熟度 | 可用性 | 可运维性 | 治理可控性 | 生态扩展性 | 平均分 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 首次接入 / First Success | 5.0 | 5.0 | 4.8 | 4.1 | 4.1 | 2.6 | 4.27 |
| AI 任务编排 / Task Orchestration | 5.0 | 5.0 | 4.2 | 4.2 | 4.2 | 3.1 | 4.28 |
| 知识沉淀与复用 / Knowledge Reuse | 5.0 | 4.2 | 3.4 | 3.5 | 4.2 | 3.3 | 3.93 |
| 治理与审批 / Governance Approval | 4.2 | 3.6 | 3.5 | 4.0 | 5.0 | 2.4 | 3.78 |
| 运行监控与恢复 / Runtime Ops | 5.0 | 3.6 | 4.2 | 5.0 | 4.2 | 2.5 | 4.08 |
| 插件接入 / Plugin Onboarding | 4.4 | 3.8 | 4.4 | 3.8 | 4.3 | 4.8 | 4.25 |
| 外部桥接 / MCP Bridge | 4.4 | 3.6 | 4.1 | 3.9 | 4.2 | 4.8 | 4.17 |
| 联邦拓扑扩展 / Federation Rollout | 4.6 | 3.2 | 3.0 | 4.3 | 4.8 | 4.9 | 4.13 |

**场景判断**：

1. **最强场景** 仍然是首次接入和任务编排。
2. **改善最明显的场景** 是 plugin / MCP onboarding：不再只是 narrative docs，而是有 source-map、starter-kit、guided show、doctor、recommend。
3. **仍需重点打磨的场景** 是 federation rollout：价值和治理高，但成熟度与可用性仍低于 runtime 主链。

## 4. 功能雷达

![SharedBrain 功能雷达](assets/2026-05-17-functions-radar.svg)

| 功能 | 产品价值 | 成熟度 | 可用性 | 可运维性 | 治理可控性 | 生态扩展性 | 平均分 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 任务与编排 | 5.0 | 5.0 | 4.3 | 4.2 | 4.2 | 3.1 | 4.30 |
| 路由与控制面 | 5.0 | 5.0 | 3.7 | 4.2 | 4.4 | 4.1 | 4.40 |
| 记忆与知识 | 5.0 | 4.2 | 3.4 | 3.5 | 4.2 | 3.3 | 3.93 |
| 观测与运维 | 4.4 | 3.7 | 4.2 | 5.0 | 4.2 | 2.5 | 4.00 |
| 治理与审批 | 4.2 | 3.6 | 3.5 | 4.0 | 5.0 | 2.4 | 3.78 |
| CLI 与上手体验 | 4.7 | 4.0 | 4.6 | 3.8 | 4.3 | 3.9 | 4.22 |
| 生态包装与扩展 | 4.5 | 3.8 | 4.2 | 3.8 | 4.3 | 4.9 | 4.25 |
| 联邦与网关 | 4.6 | 3.5 | 3.4 | 4.3 | 4.7 | 4.9 | 4.23 |

**功能判断**：

1. **主链最强项**：任务与编排、路由与控制面。
2. **最近提升最快的能力族**：CLI 与上手体验、生态包装与扩展。
3. **仍需继续体系化产品化的能力族**：治理用户体验、联邦默认上手性、知识能力的第一跳 discoverability。

## 5. 关键结论

### 5.1 当前强项轴

- runtime 主链价值高
- 路由与控制面成熟
- 治理可控性强
- CLI-first 上手面开始形成连续产品面

### 5.2 当前中位轴

- 记忆与知识已经是实质能力，但用户默认发现路径还不够强
- 观测与运维证据链强，但 richer product surface 仍可继续拉升

### 5.3 当前短板轴

- federation 的默认可用性和成熟度仍落后于其治理价值
- 治理体验对 expert 有利，对普通用户仍偏专业化
- 生态面虽然已显著改善，但还没有完全达到“默认放心进入”的顶级产品感

### 5.4 一句话判断

**SharedBrain 当前已经从“主链强、增长面偏文档化”进入到“主链强、增长面开始产品化成形”的阶段；下一步重点不再是证明生态能做，而是把更多路径做成默认可选、默认可信、默认顺手。**

## 6. 相比 2026-05-16 基线的变化

| 维度 | 2026-05-16 | 2026-05-17 | 变化 |
|---|---:|---:|---:|
| 产品价值 | 4.6 | 4.7 | +0.1 |
| 成熟度 | 3.7 | 3.9 | +0.2 |
| 可用性 | 3.4 | 4.0 | +0.6 |
| 可运维性 | 3.8 | 4.1 | +0.3 |
| 治理可控性 | 4.2 | 4.4 | +0.2 |
| 生态扩展性 | 3.0 | 3.9 | +0.9 |

**变化解释**：

1. `bos ecosystem list/show/doctor/recommend` 把 ecosystem 从“资料集合”推进到“可选择、可诊断、可进入”的 CLI product surface。
2. `ecosystem-surface-manifest / starter-kit-baseline / operator-readiness / decision-rubric` 形成了更完整的 truth stack，因此可用性、治理可控性和生态扩展性同时提升。
3. 提升最大的不是 runtime 主链，而是 **生态增长带的产品化深度**。

## 7. 评分数据引用

- [评分 JSON 数据](2026-05-17-capability-radar-assessment.json)
- [总体雷达 SVG](assets/2026-05-17-overall-radar.svg)
- [场景雷达 SVG](assets/2026-05-17-scenarios-radar.svg)
- [功能雷达 SVG](assets/2026-05-17-functions-radar.svg)

## ✍️ 使用说明

- 用于白皮书、汇报、评审时，优先引用图表和评分表，不把本页当作 canonical 产品事实源。
- 若底层产品成熟度判断变化，应同步更新 JSON 数据与 3 张 SVG。

## ✍️ 操作规范

- 本页只承载评分模型、结论和图表路由，不替代白皮书、能力地图和产品架构文档。
- 更新分数时先改 JSON，再重绘 SVG，最后同步文字判断。
- 过程评估结论可以被引用，但不能覆盖结果文档目录中的 canonical truth。

## 🔗 依赖关系

- 上游证据：`docs/reports/2026-05-16-capability-radar-assessment.md`
- 上游证据：`docs/01-users/02-core-concepts/product-capability-map.md`
- 上游证据：`docs/01-users/03-guides/comprehensive-user-guide.md`
- 上游证据：`docs/04-releases/_truth/ecosystem-surface-manifest.json`
- 上游证据：`docs/04-releases/_truth/ecosystem-decision-rubric.json`
- 输出资产：本目录下的 JSON 与 3 张 SVG

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/reports/2026-05-17-capability-radar-assessment.md
python3 -m pytest tests/unit/test_capability_radar_assessment_docs.py -q --tb=no
```

## 📚 文档位置

- 报告正文：`docs/reports/2026-05-17-capability-radar-assessment.md`
- 数据文件：`docs/reports/2026-05-17-capability-radar-assessment.json`
- 图表资产：`docs/reports/assets/2026-05-17-*.svg`

## 🔄 如何更新本文件

- 当 capability map、用户路径、ecosystem truth stack 或产品架构判断变化时，重新评估 6 维分数。
- 若新增场景或功能族，先在 JSON 中补对象，再重绘 SVG 和更新表格。
- 修改后运行本页中的结构校验与聚焦测试。
