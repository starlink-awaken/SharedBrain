---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Implementation Plan: Leviathan Dashboard Evolution (TRK-034-DASHBOARD)

## Phase 1: Prometheus 监控暴露层 (Metrics Exporter)
### 任务 1.1: 引入 Prometheus Client
- [x] Task: 更新 `requirements.txt`，添加 `prometheus_client` 依赖。
- [x] Sub-task: 创建 `organs/D_Monitoring/organs/grafana_exporter.py`，启动独立指标收集线程/协程。

### 任务 1.2: 打通三大动脉数据
- [x] Task: 采集 `AMMPool` (经济脉搏) 数据并注册指标。
- [x] Sub-task: 采集 `TaskStore` (执行矩阵) 队列数据。
- [x] Sub-task: 采集 `AssociationEngine` (突触活跃度) 缓存命中率。

### 任务 1.3: 验证
- [x] Task: Conductor - User Manual Verification 'Phase 1: Metrics Exporter' (Protocol in workflow.md)

## Phase 2: CLI 极客美学重塑 (Biological Aesthetics)
### 任务 2.1: 注入 ASCII 艺术与公理
- [x] Task: 修改 `bin/bos_cli/status.py`，设计并注入 3 种以上的仿生 ASCII 头图。
- [x] Sub-task: 实现读取 `docs/archive/root_cleanup_20260428/SOUL.md` 进行每日公理展示逻辑。

### 任务 2.2: 器官热力图 (Domain Heatmap)
- [x] Task: 将 `status.py` 中的 Maturity 进度条升级为带 Rich 渐变色彩的 `[Heatmap]` 矩阵。

### 任务 2.3: 验证
- [x] Task: Conductor - User Manual Verification 'Phase 2: CLI Aesthetics' (Protocol in workflow.md)

## Phase 3: Grafana 大屏资产配置 (Grafana Provisioning)
### 任务 3.1: 编写 JSON 模板
- [x] Task: 编写并导出包含“经济、执行、神经”三大板块的 `docs/monitoring/grafana_dashboard.json`。
- [x] Sub-task: 更新 `docs/operations/README.md`，提供 Prometheus + Grafana 一键 Docker-compose 启动指引。

### 任务 3.2: 结项与发布
- [x] Task: 发布 `v9.1.0-LEVIATHAN-UI`。

### 任务 3.3: 验证
- [x] Task: Conductor - User Manual Verification 'Phase 3: Grafana Dashboard' (Protocol in workflow.md)
