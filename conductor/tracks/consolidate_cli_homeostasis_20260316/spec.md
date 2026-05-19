---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Track: B-OS CLI Consolidation & Homeostasis (TRK-018-EVO)

## Overview
本 Track 旨在统一 SharedBrain B-OS 的用户交互体验 (CLI)，并增强系统的内稳态 (Homeostasis)，使数字生命能根据实时经济状态 (EU/Nectar) 和任务反馈 (Success/Fail) 动态调整自身行为。

## Functional Requirements
### 1. CLI 收口 (Unified Interface)
- **统一入口**: 将分散的 `bin/` 脚本合并为功能完备的单体 `bos` 命令。
- **Pulse TUI**: 引入基于 `Textual` 或 `Rich` 的 TUI 看板，支持 `bos monitor` 实时查看全域 Trace、EU 消耗与节点健康。
- **通信对齐**: 强制 CLI 调用路径与 `BOS-URI` 路由层逻辑完全一致。

### 2. 增强内稳态 (Homeostasis Enhancement)
- **动机模型**: `EgoEngine` 对接 `D_Economy` 余额，实现“饥饿驱动” (穷则开启 Swarm 任务，富则开启 Genesis 重构)。
- **自修复循环**: 连续任务失败自动触发 `D_Genesis` 认知审计，重塑失败规则。
- **模式切换**: 支持 `Configurable Autonomy` (自治、监护、建议三档)。

## Non-Functional Requirements
- **低开销监控**: Pulse TUI 刷新不应显著干扰执行域性能。
- **安全性**: 所有 EgoEngine 自主演化改动必须经过 `BaseMembrane` 拦截与 `D_Logos` 存证。

## Acceptance Criteria
- [ ] `bin/bos` 可执行所有核心任务管理。
- [ ] `bos monitor` 能实时展示跨节点 Trace 数据流。
- [ ] 系统能在模拟“低 EU”场景下自发挂起后台同步任务。
- [ ] 系统能在模拟“高失败率”场景下自动生成 RFC 修正提案。

## Out of Scope
- 本 Track 不涉及跨链分布式资产交易。
- 本 Track 不涉及更换核心 LLM Adapter 底层架构。
