---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Track: Leviathan Dashboard Evolution (TRK-034-DASHBOARD)

## Overview
本专项旨在将 SharedBrain B-OS 的观测能力与极客审美推向极致。我们将跳出纯终端文本的限制，引入 Prometheus 暴露层以支持 Grafana 外置大屏，实现“仿生分形”级的数据可视化。同时，CLI 将融入 ASCII 艺术、器官热力图与公理滚动，彻底拉满“数字生命”的仪式感。

## Functional Requirements
### 1. 外置大屏支持 (Prometheus & Grafana)
- **Metrics Exporter**: 编写 `D_Monitoring/grafana_exporter.py`，暴露 Prometheus 兼容的 `/metrics` 接口。
- **Economic Pulse**: 实时暴露 `AMMPool` 资金池水位、`EnergyLedger` EU 流动速率及各节点声誉值。
- **Execution Matrix**: 实时暴露 `TaskStore` 的队列深度（Pending/Running/Completed）与 Worker 忙碌状态。
- **Synapse Activity**: 实时暴露 `AssociationEngine` 的缓存命中率、重排耗时及突触联想次数。

### 2. 终端仿生美学 (Biological CLI Aesthetics)
- **Anatomical Art**: 在 `bos status` 顶部注入随机的仿生 ASCII 艺术（如分形大脑、细胞分裂）。
- **Domain Heatmap**: 将原有的文字列表升级为带颜色的 `[器官热力图]`，通过颜色渐变（绿-黄-红）直观反映各 Domain 的健康度与负载。
- **Axiom Scroller**: 在面板底部动态摘取并展示 `docs/archive/root_cleanup_20260428/SOUL.md` 中的架构公理。

## Non-Functional Requirements
- **Performance**: Metrics 收集必须是异步且非阻塞的，收集过程对系统核心吞吐的影响应小于 5%。
- **Decoupling**: Grafana 仅作为观测者（Observer），不干预系统内部逻辑（Read-Only）。

## Acceptance Criteria
- [ ] 能在浏览器中访问 `/metrics` 并看到格式标准的 Prometheus 监控数据。
- [ ] `bos status` 的输出具备高度的视觉冲击力（包含 ASCII 艺术和热力图）。
- [ ] 提供一份 `grafana_dashboard.json` 模板文件，支持一键导入 Grafana 展现“利维坦全景”。

## Out of Scope
- 不涉及从头编写一个前端 React/Vue 界面，依赖标准 Grafana 生态。
- 不修改原有的日志收集（File logs）逻辑。
