---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Implementation Plan: B-OS CLI Consolidation & Homeostasis (TRK-018-EVO)

## Phase 1: 统一 CLI 交互层 (Consolidated Interaction) [checkpoint: 436c99f]
### 任务 1.1: 统一命令入口集成
- [x] Task: 整合 bin/bos_cli.py 与 bin/bos_cli/main.py 至 bin/bos。 (3c6931c)
- [ ] Sub-task: 建立统一的 Command Dispatcher，适配 task, swarm, memory, monitor 子命令。
- [ ] Sub-task: 移除 bin/ 下的遗留脚本 symlink，引导至 bin/bos。

### 任务 1.2: Pulse TUI 基础开发
- [x] Task: 使用 Rich 或 Textual 库实现 bos monitor 仪表盘。 (918dbb9)
- [ ] Sub-task: 开发实时 Trace 追踪面板 (BOS-URI Flow)。
- [ ] Sub-task: 集成 D_Economy 余额与 Nectar 实时看板。

### 任务 1.3: 架构验证
- [x] Task: Conductor - User Manual Verification 'Phase 1: CLI Consolidation' (Protocol in workflow.md) (436c99f)

## Phase 2: 内稳态动机模型 (Homeostasis Motivation) [checkpoint: 6f946fb]
### 任务 2.1: EgoEngine 经济感知实装
- [x] Task: 完善 EgoEngine 对 D_Economy 余额的感知接口。 (22ea881)
- [ ] Sub-task: 实现“饥饿模型”：EU < 10% 时，自动触发 MetabolicLock 挂起后台同步，并优先提交收益型任务。
- [ ] Sub-task: 实现“盈余模型”：EU > 80% 时，自动触发 Genesis 知识图谱压缩与垃圾回收。

### 任务 2.2: 失败反馈与自修复逻辑
- [x] Task: 建立 D_Logos 故障率监控闭环。 (22ea881)
- [ ] Sub-task: 连续 3 次相同 Trace 失败时，触发 D_Genesis 生成 RefactoringProposal。
- [ ] Sub-task: 实现三档自主权模式切换接口 (bos config set autonomy.mode).

### 任务 2.3: 逻辑闭环验证
- [x] Task: Conductor - User Manual Verification 'Phase 2: Homeostasis Motivation' (Protocol in workflow.md) (6f946fb)

## Phase 3: 全量集成与稳定性加固 (Full Integration)
### 任务 3.1: 联邦路由与通信对齐
- [x] Task: 强制所有 CLI 命令通过 BOS-URI 路由层转发。 (47ed881)
- [ ] Sub-task: 清理 CLI 中直接操作数据库/文件系统的非标准路径。

### 任务 3.2: 整体回归与文档更新
- [x] Task: 运行 8600+ 测试全量回归，确保无性能衰退。 (47ed881)
- [x] Sub-task: 更新 AGENTS.md (L0) 与相关用户指南。 (47ed881)

### 任务 3.3: 交付验证
- [ ] Task: Conductor - User Manual Verification 'Phase 3: Full Integration' (Protocol in workflow.md)
