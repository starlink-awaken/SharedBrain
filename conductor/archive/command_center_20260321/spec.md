---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Track: Leviathan Command Center (TRK-035-COMMAND_CENTER)

## Overview
本专项旨在将 SharedBrain B-OS 的观测能力转化为“干预能力”。通过实装基于 Textual 的全交互式指挥中心（Omni-TUI），用户可以实时操控系统的执行与经济。同时，专项将通过原生 Prometheus 脚本补全 Grafana 指标链路，达成 100% 的观测闭环。

## Functional Requirements
### 1. 全交互指挥中心 (Omni-TUI Center)
- **Interactive Process Control**: 在 TUI 中列出活跃的 `IntentParticle`，支持选中并发送 KILL 信号。
- **Economic Lever**: 提供控制滑块，支持手动调整 `AMMPool` 的手续费率或 `EnergyLedger` 的代谢税系数。
- **Knowledge Editor**: 支持在 TUI 中实时查看并物理删除 `FactGraph` 中的指定事实。
- **Framework Upgrade**: 引入 `Textual` 取代单纯的 `Rich.Live` 以支持鼠标交互和多窗口视图。

### 2. 原生监控硬化 (Observability Hardening)
- **Full Metrics Mapping**: 补全 `GrafanaExporter`，确保所有 Domain 的健康度（Heartbeat）、延迟（Latency）均可被采集。
- **Native Setup Script**: 提供 `bin/setup-monitoring`，自动化下载、配置并启动本地 Prometheus 二进制文件。

## Non-Functional Requirements
- **Responsiveness**: TUI 交互响应延迟必须低于 50ms。
- **Security**: 所有 TUI 操作必须通过 `membrane_audit_hook` 的权限校验。

## Acceptance Criteria
- [ ] 能够通过 TUI 鼠标点击“Kill”一个正在运行的后台模拟任务。
- [ ] TUI 能够实时滑动调整系统的 EU 税率并立即生效。
- [ ] Prometheus 能够采集到系统所有 13 个 Domain 的实时活跃指标。

## Out of Scope
- 本专项不涉及远程 Web 登录（仅限本地或 SSH 终端交互）。
- 本专项不涉及对底层 SQLite 并发驱动的修改。
