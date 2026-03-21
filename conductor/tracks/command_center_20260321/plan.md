# Implementation Plan: Leviathan Command Center (TRK-035-COMMAND-CENTER)

## Phase 1: 交互式 TUI 骨架 (Omni-TUI Framework)
### 任务 1.1: 引入 Textual 并构建 App 基础
- [~] Task: 更新 `requirements.txt` 添加 `textual`。
- [ ] Sub-task: 创建 `bin/bos_cli/tui/app.py`，实现多窗格布局（Header, Footer, TaskList, EconomyControl）。

### 任务 1.2: 实装控制接口
- [ ] Task: 开发 `bin/bos_cli/tui/controllers.py`，对接 `bos://execution/task/kill` 和 `bos://economy/ledger/config`。

### 任务 1.3: 验证
- [ ] Task: Conductor - User Manual Verification 'Phase 1: TUI Foundation' (Protocol in workflow.md)

## Phase 2: 原生监控与指标补完 (Observability Hardening)
### 任务 2.1: 增强型 GrafanaExporter
- [ ] Task: 补全 `organs/D-Monitoring/organs/grafana_exporter.py` 中的 Domain 心跳检测指标。
- [ ] Sub-task: 实装 `bin/setup-monitoring` 原生部署脚本。

### 任务 2.2: 交互式控制滑块联动
- [ ] Task: 在 TUI 中实现“代谢税”滑块，通过 RPC 同步给后端 `EnergyLedger`。

### 任务 2.3: 验证
- [ ] Task: Conductor - User Manual Verification 'Phase 2: Observability' (Protocol in workflow.md)

## Phase 3: 全功能集成与奇点 TUI 发布 (The Command Center)
### 任务 3.1: 知识图谱实时浏览器
- [ ] Task: 在 TUI 中增加 `KnowledgeBrowser` 组件，支持实时检索事实。

### 任务 3.2: 整体结项与版本发布
- [ ] Task: 发布 `v9.2.0-COMMAND-CENTER`。

### 任务 3.3: 验证
- [ ] Task: Conductor - User Manual Verification 'Phase 3: Final Integration' (Protocol in workflow.md)
