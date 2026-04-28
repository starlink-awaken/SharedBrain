---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Specification: CLI 终端工具功能完备性扩充与修复 (BOS CLI Enhancement)

## 1. 概述 (Overview)
随着 SharedBrain B-OS 的内核、领域器官（特别是 P2P 联邦和存储抽象层）的快速演进，原有的命令行客户端 `bos_cli` 已经逐渐落后于内核的实际能力。本 Track 旨在全面扩充并修复 `bos_cli` 的功能完备性，使其能够完美接驳 B-OS Daemon，提供全域系统监控、任务编排、图谱查询以及分布式蜂群管理能力，同时大幅升级终端 UX（采用 Rich/Textual）。

## 2. 核心功能需求 (Functional Requirements)

### 2.1 全域系统状态与资源监控 (System Status & Metrics)
- **指令**: `bos status` / `bos monitor`
- **能力**: 实时获取并美化展示 Z-Microkernel 心跳、D_Economy 能量池 (EU/Nectar)、各 Worker 节点的资源占用与存活状态。

### 2.2 意图投递与任务编排管理 (Task & Intent Management)
- **指令**: `bos task submit`, `bos task list`, `bos task status <id>`
- **能力**: 
  - 支持从命令行或 JSON/YAML 文件注入 `IntentParticle`。
  - 通过丰富的进度条/Spinner追踪 Symphony Protocol (Anchoring -> Scaffolding -> ...) 的多智能体流转进度。

### 2.3 事实图谱与记忆检索 (Memory & Graph Query)
- **指令**: `bos memory query <entity>`, `bos memory artifacts`
- **能力**: 能够通过网关调用 `D_Memory`，在终端渲染关系图谱的边节点列表或直接检索物理产物路径。

### 2.4 P2P 蜂群与节点管理 (Swarm & P2P Management)
- **指令**: `bos swarm nodes`, `bos swarm ping <node_id>`
- **能力**: 读取 `NodeRegistry`，以表格形式展示当前活跃的分布式 P2P 节点，并查看它们的能力清单(Capabilities)与心跳延迟。

### 2.5 终端体验升维 (UX / UI Enhancements)
- **视觉框架**: 全面集成 `rich` 库（终端表格、语法高亮、状态指示器）。
- **交互大屏**: 通过 `textual` 构建可选的 TUI Dashboards（例如 `bos dashboard` 一键进入全屏监控态）。
- **容错与诊断**: 友好的异常处理。当 `bos_daemon` 未启动时，提供清晰的修复建议（而不是生硬的 Connection Refused）；支持 `--debug` 标志打印深层堆栈。

## 3. 非功能需求 (Non-Functional Requirements)
- **无状态性**: `bos_cli` 自身必须保持轻量、无状态，所有状态均来自于通过 RPC 向 `bos_daemon` 请求的数据。
- **协议兼容**: 需完全利用已有的 `bos://` 路由协议和 `api_gateway` 作为通信媒介。

## 4. 验收标准 (Acceptance Criteria)
1. **可用性**: 提供统一、带层级帮助信息的 CLI 入口（例如基于 `click` 或 `argparse` 的友好帮助菜单）。
2. **场景覆盖**: 执行测试脚本，模拟向单机及双机集群执行状态查询、节点罗列、图谱查询，输出结果必须不发生栈崩溃且排版规整。
3. **Dashboards 测试**: `bos dashboard` 可以正常拉起并在终端内自适应渲染 TUI 布局。

## 5. 范围外 (Out of Scope)
- 更改 Daemon 端现有的业务逻辑；本 Track 专注于 CLI 端的拼装与展示。
