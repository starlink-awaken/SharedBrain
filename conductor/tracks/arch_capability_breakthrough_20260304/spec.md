# 规格说明 (Specification): 架构能力突破 - 视界、智能、物理与代谢的全面外化

## 1. 概述 (Overview)
本 Track 标志着 SharedBrain B-OS 从“内部基座稳固”向“外部能力突破”的跨越。我们将实装四大核心演进：直观的 TUI 全息面板、接入 LLM 的真实自主演化闭环、基于 HTTP 的多节点互联，以及数字遗忘（垃圾回收）引擎。

## 2. 核心功能需求 (Functional Requirements)

### 2.1 视界突破：全息生命体征面板 (Holographic TUI Dashboard)
- **技术栈**: Python `Textual` 框架。
- **功能特性**:
  - **EU 动态仪表盘**: 实时显示当前能量余额、消耗速率 (EU/s) 和历史趋势图。
  - **神经网络拓扑**: 可视化展示最近的 `bos://` 追踪链路 (Trace Waterfall)。
  - **免疫防御日志**: 实时滚动显示 `ImmunityGuard` 的拦截、警告和冻结事件。

### 2.2 智能突破：真实大模型自主演化 (True Genesis Loop)
- **大模型接入**: `D-Genesis` 深度集成 `SynapseHub` (如连接 deepseek 或 openai)。
- **补丁生成与合并**: 在触发自愈时，提取报错 Trace 上下文，由 LLM 生成 AST 修复补丁。
- **动态闭环策略**: 
  - **低风险 (TL < 4)**: LLM 生成后由 `StructuralMerger` 全自动无监督合并。
  - **高风险 (TL >= 4 或核心系统级)**: LLM 生成后放入 Staging，TUI 面板弹出提示，等待 `@Prime` 授权。

### 2.3 物理突破：多脑互联协议 (Distributed HTTP Nodes)
- **跨节点 `bos://` 路由**: 将 `DistributedDiscovery` 升级，支持将本地未注册的 `bos://` URI 转发至远端节点。
- **通讯层**: 使用 `FastAPI` (或轻量级 `requests/httpx`) 实现节点间的点对点 (P2P) RPC 调用。

### 2.4 代谢突破：数字遗忘与排泄 (D-Excretion Activation)
- **数据老化策略**: 实现 `ExcretionEngine`。
- **执行逻辑**:
  - 自动清理 >30 天的普通 `neural_traces` 记录。
  - 将 `.trash/legacy_laws/` 中已长期归档且不再被引用的废弃文件彻底物理删除（或压缩冷备）。

## 3. 验收标准 (Acceptance Criteria)
- **TUI 验收**: 运行 `bin/bos dashboard` 能够启动一个无报错的终端界面，且数据随系统运行实时刷新。
- **演化验收**: 能够通过注入一个简单的 Bug，观察系统调用 LLM 自动生成补丁，并根据风险等级完成自动或手动合并。
- **互联验收**: 启动两个独立的进程模拟两个节点，A 节点成功通过 `bos://B-node/resource/action` 调用 B 节点的方法。
- **遗忘验收**: 执行 `bos://excretion/run` 能够成功压缩/清理过期的测试产生的 Trace 数据库条目。

## 4. 范围外 (Out of Scope)
- 跨物理机器的复杂防火墙穿透或服务注册中心（本期仅支持直接 IP/Port 发现与调用）。
- TUI 界面上的复杂鼠标拖拽交互（保持以键盘导航为主的极客风格）。