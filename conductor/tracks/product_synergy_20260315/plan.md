# Implementation Plan: SharedBrain B-OS 产品化与全链路体系化 (Productization & Swarm Synergy)

## Phase 1: 统一指挥部与标准化路径 (Unified Entrypoint & Paths)
- [ ] Task: 整合高级命令行工具 `bos`
    - [ ] 将 `bin/bos_cli/main.py` 逻辑提取为核心子命令处理器。
    - [ ] 实现统一的入口脚本 `bin/bos` (兼容 Python 运行环境)。
- [ ] Task: 标准化持久化路径 (Persistence Normalization)
    - [ ] 在 `nucleus/Z-Core` 中定义 `PathResolver` 模块，统一解析 `data/` 和 `config/` 路径。
    - [ ] 批量重构所有 Domain 模块，使其通过 `PathResolver` 获取 DB 路径。
- [ ] Task: Conductor - User Manual Verification 'Phase 1: 统一入口' (Protocol in workflow.md)

## Phase 2: 鲁棒性生命周期与引导 (Resilient Lifecycle & Onboarding)
- [ ] Task: 实现 `bos init` 交互式引导
    - [ ] 编写交互式 CLI，配置节点身份、LLM API Key 及 P2P 引导节点。
- [ ] Task: 实装“故障弱化”启动机制
    - [ ] 重构 `bos_daemon` 启动流程，将 Registry 连接改为异步/可重试模式。
    - [ ] 确保在无网络环境下，本地 `FactGraph` 和 `ExecutionCoordinator` 仍能工作。
- [ ] Task: Conductor - User Manual Verification 'Phase 2: 鲁棒引导' (Protocol in workflow.md)

## Phase 3: 全链路可视化闭环 (Visual Synergy & Monitoring)
- [ ] Task: 升级 TUI Dashboard 链路视图
    - [ ] 在 TUI 中实装 `Vision-to-Task` 动态关系图展示。
    - [ ] 集成代谢审计日志的实时流滚动展示。
- [ ] Task: 动态指标可视化
    - [ ] 使用 `Plotext` 在 TUI 中绘制 EU 消耗和 Nectar 价格的实时走势图。
- [ ] Task: Conductor - User Manual Verification 'Phase 3: 视觉闭环' (Protocol in workflow.md)

## Phase 4: 体系化文档与结项 (Documentation & Closing)
- [ ] Task: 实装上下文敏感帮助系统
    - [ ] 实现 `bos help <command>` 的详细文档自动生成。
- [ ] Task: 编写《SharedBrain B-OS 用户指南》
    - [ ] 撰写从安装到全链路调试的完整 Markdown 文档。
- [ ] Task: Conductor - User Manual Verification 'Phase 4: 最终交付' (Protocol in workflow.md)
