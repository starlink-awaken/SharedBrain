---
Type: LeafNavigator
Status: CURRENT
Authority: docs/AGENTS.md
Layer: L1
Domain: docs/reports
Updated: 2026-05-16
Summary: SharedBrain 场景、功能与项目总体的 6 维评分雷达评估，包含 JSON 数据与 SVG 图表资产。
---
# SharedBrain B-OS 场景与功能多维评分雷达评估

> **文档定位**：过程分析稿，用统一评分口径把项目总体、主要场景、主要功能做成可复用的雷达评估。  
> **使用边界**：本页是分析与汇报辅助材料，不替代白皮书、能力地图和架构文档等 canonical source。

## 🗺️ 位置与职责

本文件位于 `docs/reports/`，属于过程分析与汇报材料。  
它的职责是把 SharedBrain 当前的场景、功能和整体产品形态收束为统一评分口径，并输出可复用的 JSON + SVG 雷达资产。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|---|---|---|
| `2026-05-16-capability-radar-assessment.md` | 评分结论与图表总览 | 需要快速查看雷达图与结论时 |
| `2026-05-16-capability-radar-assessment.json` | 机读评分数据 | 需要复用数据、重绘图表或导出时 |
| `assets/2026-05-16-overall-radar.svg` | 项目总体雷达图 | 汇报总体姿态时 |
| `assets/2026-05-16-scenarios-radar.svg` | 场景雷达图 | 比较场景成熟度时 |
| `assets/2026-05-16-functions-radar.svg` | 功能雷达图 | 比较功能能力面时 |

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

### 1.3 证据来源

- `docs/50-reference/whitepapers/30-sharedbrain-bos-comprehensive-whitepaper.md`
- `docs/01-users/02-core-concepts/product-capability-map.md`
- `docs/01-users/03-tutorials/user-journeys-and-stories.md`
- `PRODUCT_ARCHITECTURE.md`
- `FEATURES_OVERVIEW.md`

## 2. 项目总体雷达

![SharedBrain 总体雷达](assets/2026-05-16-overall-radar.svg)

| 维度 | 分数 |
|---|---:|
| 产品价值 | 4.6 |
| 成熟度 | 3.7 |
| 可用性 | 3.4 |
| 可运维性 | 3.8 |
| 治理可控性 | 4.2 |
| 生态扩展性 | 3.0 |

**总体判断**：

1. 强项是 runtime 主链价值、治理可控性和主链成熟度。
2. 中位能力是可运维性，CLI-first 运维面已经成形。
3. 短板主要在生态扩展产品化深度和跨 surface 的上手一致性。

## 3. 场景雷达

![SharedBrain 场景雷达](assets/2026-05-16-scenarios-radar.svg)

| 场景 | 产品价值 | 成熟度 | 可用性 | 可运维性 | 治理可控性 | 生态扩展性 | 平均分 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 首次接入 / First Success | 5.0 | 5.0 | 5.0 | 4.0 | 4.0 | 2.0 | 4.2 |
| AI 任务编排 | 5.0 | 5.0 | 4.0 | 4.0 | 4.0 | 3.0 | 4.2 |
| 知识沉淀与复用 | 5.0 | 4.0 | 3.0 | 3.0 | 4.0 | 3.0 | 3.7 |
| 治理与审批 | 4.0 | 3.0 | 3.0 | 4.0 | 5.0 | 2.0 | 3.5 |
| 运行监控与恢复 | 5.0 | 3.0 | 4.0 | 5.0 | 4.0 | 2.0 | 3.8 |
| 平台扩展与联邦 | 4.0 | 2.0 | 2.0 | 3.0 | 4.0 | 5.0 | 3.3 |

**场景判断**：

- 最强场景：首次接入、AI 任务编排
- 最稳闭环：知识沉淀与治理结合
- 重点建设带：平台扩展与联邦的上手性、默认路径清晰度、产品包装

## 4. 功能雷达

![SharedBrain 功能雷达](assets/2026-05-16-functions-radar.svg)

| 功能 | 产品价值 | 成熟度 | 可用性 | 可运维性 | 治理可控性 | 生态扩展性 | 平均分 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 任务与编排 | 5.0 | 5.0 | 4.0 | 4.0 | 4.0 | 3.0 | 4.2 |
| 路由与控制面 | 5.0 | 5.0 | 3.0 | 4.0 | 4.0 | 4.0 | 4.2 |
| 记忆与知识 | 5.0 | 4.0 | 3.0 | 3.0 | 4.0 | 3.0 | 3.7 |
| 观测与运维 | 4.0 | 3.0 | 4.0 | 5.0 | 4.0 | 2.0 | 3.7 |
| 治理与审批 | 4.0 | 3.0 | 3.0 | 4.0 | 5.0 | 2.0 | 3.5 |
| 生态与扩展 | 4.0 | 2.0 | 2.0 | 3.0 | 4.0 | 5.0 | 3.3 |

**功能判断**：

- 核心强项：任务与编排、路由与控制面
- 稳定支撑：记忆与知识、观测与运维
- 增长带：生态与扩展、治理体验的用户侧表达

## 5. 关键结论

### 5.1 强项轴

- 产品价值高
- 治理可控性高
- runtime 主链成熟度高

### 5.2 中位轴

- 可运维性已经可用，但 richer observability 仍需继续产品化

### 5.3 短板轴

- 可用性在跨场景和跨功能之间还不完全一致
- 生态扩展性方向明确，但默认上手深度和产品包装仍偏弱

### 5.4 一句话判断

**SharedBrain 当前是一个“主链强、治理强、知识强，但增长面产品化与上手体验还没完全拉齐”的 AI Operating System。**

## 6. 评分数据引用

- [评分 JSON 数据](2026-05-16-capability-radar-assessment.json)
- [总体雷达 SVG](assets/2026-05-16-overall-radar.svg)
- [场景雷达 SVG](assets/2026-05-16-scenarios-radar.svg)
- [功能雷达 SVG](assets/2026-05-16-functions-radar.svg)

## ✍️ 使用说明

- 用于白皮书、汇报、评审时，优先引用图表和评分表，不把本页当作 canonical 产品事实源。
- 若底层产品成熟度判断变化，应同步更新 JSON 数据与 3 张 SVG。

## ✍️ 操作规范

- 本页只承载评分模型、结论和图表路由，不替代白皮书、能力地图和产品架构文档。
- 更新分数时先改 JSON，再重绘 SVG，最后同步文字判断。
- 过程评估结论可以被引用，但不能覆盖结果文档目录中的 canonical truth。

## 🔗 依赖关系

- 上游证据：`docs/50-reference/whitepapers/30-sharedbrain-bos-comprehensive-whitepaper.md`
- 上游证据：`docs/01-users/02-core-concepts/product-capability-map.md`
- 上游证据：`docs/01-users/03-tutorials/user-journeys-and-stories.md`
- 上游证据：`PRODUCT_ARCHITECTURE.md`
- 输出资产：本目录下的 JSON 与 3 张 SVG

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/reports/2026-05-16-capability-radar-assessment.md
.venv/bin/python -m pytest tests/unit/test_capability_radar_assessment_docs.py -q --tb=no
```

## 📚 文档位置

- 报告正文：`docs/reports/2026-05-16-capability-radar-assessment.md`
- 数据文件：`docs/reports/2026-05-16-capability-radar-assessment.json`
- 图表资产：`docs/reports/assets/2026-05-16-*.svg`

## 🔄 如何更新本文件

- 当白皮书、能力地图或产品架构判断变化时，重新评估 6 维分数。
- 若新增场景或功能族，先在 JSON 中补对象，再重绘 SVG 和更新表格。
- 修改后运行本页中的结构校验与聚焦测试。
