---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# 实施计划 (Implementation Plan): CLI 终端工具功能完备性扩充与修复

## Phase 1: 基础框架与 UX 升级准备 (Base Framework & UX)
- [~] Task: 梳理和重构 `bin/bos_cli/main.py` 的基础命令路由结构（采用标准解析库如 `argparse` 或引入 `click`/`typer`，根据现有代码基调决定）。
- [x] Task: 引入全局的 `rich` Console 单例，建立统一的日志、警告、错误和表格打印函数。
- [x] Task: 增强全局 HTTP/RPC 请求的异常捕获机制，处理连接失败、超时等情况并提供友好的终端建议。
- [x] Task: Conductor - User Manual Verification 'Phase 1: 基础框架与 UX 升级准备' (Protocol in workflow.md)

## Phase 2: 系统监控与蜂群管理指令 (Metrics & Swarm)
- [x] Task: 实现 `bos status` / `bos info`：向网关查询内核、经济、资源池数据，并用 `rich.table` 渲染。
- [x] Task: 实现 `bos swarm list`：通过 `node_registry` 查询当前网络中的活跃节点，以美化表格展示 IP、端口和 Capabilities。
- [x] Task: Conductor - User Manual Verification 'Phase 2: 系统监控与蜂群管理指令' (Protocol in workflow.md)

## Phase 3: 任务意图与记忆检索指令 (Tasks & Memory)
- [~] Task: 实现 `bos task submit <file|intent>`：接驳任务网关，支持从本地文件读取意图，包含交互式的确认和 Spinner。
- [x] Task: 实现 `bos task ls` 与 `bos task status <id>`：格式化输出当前活动任务及其处于 Symphony Protocol 的哪个阶段。
- [x] Task: 实现 `bos memory query <entity>`：向事实图谱发送查询，将图谱三元组解析并格式化为易读的层级文本。
- [x] Task: Conductor - User Manual Verification 'Phase 3: 任务意图与记忆检索指令' (Protocol in workflow.md)

## Phase 4: 全屏监控大屏与健壮性验收 (TUI Dashboard & Testing)
- [~] Task: （可选/进阶）利用 `textual` 编写 `bos dashboard` 子命令，提供实时刷新的综合全息大屏。
- [~] Task: 编写 CLI 的自动化测试外壳脚本（利用 `pexpect` 或 `subprocess` 抓取输出格式），确保各命令在正常与无 Daemon 状态下返回合适的退出码。
- [x] Task: Conductor - User Manual Verification 'Phase 4: 全屏监控大屏与健壮性验收' (Protocol in workflow.md)

