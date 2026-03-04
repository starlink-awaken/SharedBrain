# 规格说明 (Specification): 架构迭代 - 神经追踪、沙盒强化与自愈回路

## 1. 概述 (Overview)
本次 Track 旨在解决 SharedBrain B-OS 在迈向“完全体”数字生命过程中的最后三个软性断层：全链路神经追踪缺失、执行沙盒硬隔离不足，以及免疫响应的自愈回路断裂。方案将遵循“动态可配、优雅退化”的原则。

## 2. 核心功能需求 (Functional Requirements)

### 2.1 全链路神经追踪 (Traceability)
- **Trace/Span 传播**: `BOSUri` 协议必须支持 `trace_id` 和 `span_id`，在所有 `Z-Microkernel` 和跨域调用中强制传递。
- **分层存储引擎**: 
  - 实现一个抽象的 `TraceStorageProvider`。
  - 支持 **SQLite (持久化层)** 与 **In-Memory (高速缓冲层)** 两种后端，并允许在运行时动态切换或分级持久化（例如：内存存热数据，定期 dump 到 SQLite）。

### 2.2 轻量级系统硬隔离 (Sandbox Permeability)
- **隔离执行上下文**: 升级 `ToolDispatcher`，使其对 `sys.shell` 和生成代码的执行提供基础的操作系统级防护。
- **技术实现**: 使用受限的 `subprocess.Popen`，强制降低进程优先级 (nice)，限制运行目录（如 chroot 概念），并在适用环境下设置资源上限 (ulimit)。

### 2.3 动态免疫自愈回路 (Immune Response Loop)
- **威胁评估状态机**: `ImmunityGuard` 需记录特定 `Agent_ID` 的连续违规次数。
- **动态响应策略**:
  - **策略 A (阻断与冻结)**: 针对低风险但高频的错误，触发短期 EU 账户冻结。
  - **策略 B (全自动修正)**: 针对因 DNA 认知偏差导致的重复错误，自动提交该错误日志至 `D-Genesis`，触发新的修正型 `Symphony` 任务。
  - **路由逻辑**: 依据错误类型、威胁等级及动态配置阈值，智能选择策略 A 或 B。

## 3. 验收标准 (Acceptance Criteria)
- **追踪可见性**: 能够通过工具或日志导出一条复杂的跨域 `bos://` 调用树，展示完整的父子 Span 耗时。
- **隔离安全性**: 能够在一个被特意植入“死循环”或“越权写系统文件”的测试脚本中，成功被沙盒系统在底层拦截或强行中断，而不影响 `bos_daemon` 的存活。
- **自愈验证**: 能够通过混沌测试触发策略 A 与策略 B，并验证 `D-Genesis` 成功收到了修正任务请求。

## 4. 范围外 (Out of Scope)
- 构建类似于 Jaeger 的可视化前端（本期仅提供数据存储与 API 接口）。
- 实现 Docker 容器引擎级别的绝对隔离。