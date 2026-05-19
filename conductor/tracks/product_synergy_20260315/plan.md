---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Implementation Plan: SharedBrain B-OS 产品化与全链路体系化 (Productization & Swarm Synergy)

## Phase 1: 统一指挥部与标准化路径 (Unified Entrypoint & Paths)
- [x] Task: 整合高级命令行工具 `bos`
    - [x] 验证了 `bin/bos` 已链接至 `bin.bos_cli.main`。
    - [x] 废弃了 `bin/bos_cli.py` 并将其重定向至高级 CLI 模块。
- [x] Task: 标准化持久化路径 (Persistence Normalization)
    - [x] 在 `nucleus/Z-Core/L0-Genome` 中实现了核心 `PathResolver`。
    - [x] 将 `nucleus/Z-Microkernel/organs/paths.py` 重构为兼容性垫片。
- [x] Task: Conductor - User Manual Verification 'Phase 1: 统一入口' (Protocol in workflow.md)

## Phase 2: 鲁棒性生命周期与引导 (Resilient Lifecycle & Onboarding)
- [x] Task: 实现 `bos init` 交互式引导
    - [x] 增强了 `bin/bos_cli/init_cmd.py`，支持 Node ID 和 LLM 交互式配置并持久化。
- [x] Task: 实装“故障弱化”启动机制
    - [x] 重构了 `bos_daemon` API，将单例初始化改为延迟获取 (Lazy Getter) 并增加了异常捕获。
    - [x] 确保了即使核心组件缺失，守护进程也能正常响应健康检查请求。
- [x] Task: Conductor - User Manual Verification 'Phase 2: 鲁棒引导' (Protocol in workflow.md)

## Phase 3: 全链路可视化闭环 (Visual Synergy & Monitoring)
- [x] Task: 升级 TUI Dashboard 链路视图
    - [x] 创建了 `bin/bos_cli/dashboard.py`，实现了模块化 TUI。
    - [x] 增加了 `VISION PIPELINE` 面板，支持任务链动态展示。
- [x] Task: 动态指标可视化
    - [x] 在 TUI 中增加了代谢经济面板，展示 EU 余额与 Nectar 价格趋势。
- [x] Task: Conductor - User Manual Verification 'Phase 3: 视觉闭环' (Protocol in workflow.md)

## Phase 4: 体系化文档与结项 (Documentation & Closing)
- [x] Task: 实装上下文敏感帮助 system
    - [x] 在 `bin/bos_cli/main.py` 中增加了 `help` 子命令。
- [x] Task: 编写《SharedBrain B-OS 用户指南》
    - [x] 更新了 `docs/30-user-guides/33-cli-guide.md`，加入了新命令说明。
- [x] Task: Conductor - User Manual Verification 'Phase 4: 最终交付' (Protocol in workflow.md)
