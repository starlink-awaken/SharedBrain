---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Implementation Plan: 全功能极客审计与修复 (Geek Audit & Fix)

## Phase 1: 全链路穿透与卡点识别 (P0)
- [x] Task: 模拟完整 Vision 生命周期
    - [x] 修复了 `ExecutionCoordinator` 缺失的 `vision/submit` 路由。
    - [x] 修复了 `URIRouter` 的循环依赖递归问题。
    - [x] 修正了 `D_Gateway` 注册器中过时的 `BOSUri` 导入路径。
- [x] Task: 识别并记录“卡点”与“断点”
    - [x] 发现了 CLI (`bos_cli.py`) 与守护进程 (`bos_daemon.py`) 之间的功能脱节。
    - [x] 发现了 `URIRouter` 路由发现逻辑中的日志可见性不足。
- [x] Task: Conductor - User Manual Verification 'Phase 1: 审计与识别' (158d16152) (Protocol in workflow.md)

## Phase 2: 快速修复与逻辑补完 (P1)
- [x] Task: 修复识别出的轻量级问题
    - [x] 增强了 `bin/bos_cli.py`，支持 `vision` 命令（FIX-01）。
    - [x] 修复了 `ExecutionCoordinator` 中的路由识别逻辑。
- [x] Task: 增强系统透明度
    - [x] 实装了 `tests/integration/test_vision_lifecycle.py` 审计脚本。
- [x] Task: Conductor - User Manual Verification 'Phase 2: 快速迭代' (08935088b) (Protocol in workflow.md)


## Phase 3: 架构核查与负债归档 (P2)
- [x] Task: 严谨性交叉核对
    - [x] 核查了各 Domain 对 `BaseMembrane` 的继承情况。
    - [x] 验证了 Facts Crystallization 路径。
- [x] Task: 更新负债账本
    - [x] 将 CLI 碎片化、冷启动异常和 P2P 拥塞风险录入 `TECHNICAL_DEBT.md`。
- [x] Task: Conductor - User Manual Verification 'Phase 3: 最终结项' (8e28e2414) (Protocol in workflow.md)
\n## Phase: Review Fixes\n- [x] Task: Apply review suggestions (Recursive Query, CLI Shim, Test Suite alignment)
