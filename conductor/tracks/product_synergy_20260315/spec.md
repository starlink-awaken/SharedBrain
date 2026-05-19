---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Specification: SharedBrain B-OS 产品化与全链路体系化 (Productization & Swarm Synergy)

## 1. Overview
本音轨旨在将 SharedBrain 从“技术原型”升级为“体系化产品”。我们将统一用户入口、标准化数据持久化路径、增强系统启动的鲁棒性，并提供完整的用户引导与可视化闭环，确保系统在生产环境下真实、可用、好用。

## 2. Functional Requirements
### 2.1 统一指挥部 (Unified Entrypoint)
- **PROD_01**: 废弃碎片化的脚本，将 `bin/bos_cli/main.py` 逻辑整合为唯一的 `bos` 命令行工具。
- **PROD_02**: 实现全功能的子命令体系（`bos init`, `bos daemon`, `bos task`, `bos vision`, `bos dashboard`）。
- **PROD_03**: 实现上下文敏感的帮助系统（`bos help <topic>`）。

### 2.2 标准化持久化 (Standardized Persistence)
- **PROD_04**: 规范化所有 `.db` 和 `.yaml` 路径，默认存放在项目根目录的 `data/` 和 `config/` 下。
- **PROD_05**: 支持通过 `BOS_DATA_DIR` 和 `BOS_CONFIG_DIR` 环境变量进行全局路径重定向。

### 2.3 鲁棒性启动与初始化 (Resilient Lifecycle)
- **PROD_06**: 实现 `bos init` 交互式引导，帮助用户快速配置节点身份、LLM 接入和 P2P 网络。
- **PROD_07**: 实现“故障弱化 (Fail-soft)”启动机制：即使 Registry 或 P2P 网络暂时离线，本地核心引擎也必须能成功加载。

### 2.4 全链路可视化闭环 (Visual Synergy)
- **PROD_08**: 升级 TUI Dashboard，实时展示从 Vision 到 Task 分解、再到物理执行的动态链条。
- **PROD_09**: 增加 EU 消耗、Nectar 价格和系统健康分的实时动态曲线。

## 3. Acceptance Criteria
- [ ] 用户仅通过 `bos` 命令即可完成从初始化到执行任务的所有操作。
- [ ] 系统启动不再因单一网络注册表不可用而导致崩溃崩溃。
- [ ] 提供了覆盖“安装-配置-运行-调试”的全程用户指南文档。
- [ ] 成功在 TUI 中直观观测到一个 Vision 的全生命周期流动。

## 4. Out of Scope
- 本阶段不涉及底层 CRDT 或 Kademlia 核心协议的性能深度优化。
- 不涉及 Web 端管理界面的开发。
