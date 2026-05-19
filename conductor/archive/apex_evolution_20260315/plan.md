---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Implementation Plan: 极致演化 (Apex Evolution)

## Phase 1: 全域白盒审计与性能建模 (P0) [checkpoint: audit-base]
- [x] Task: 建立核心指令延迟基准 (Latency Baseline)
    - 使用 `time` 记录 `bos status`, `bos vision` 等指令的端到端耗时。
- [x] Task: 深度逻辑扫描与 Mock 识别
    - 遍历 `organs/` 下的所有 L3 模块，提取包含 TODO、FIXME 或暂时模拟的逻辑。
- [x] Task: Conductor - User Manual Verification 'Phase 1: 全域审计' (Protocol in workflow.md)

## Phase 2: 极客级交互重塑 (P1) [checkpoint: geek-ux-prime]
- [x] Task: 实现 CLI 亚秒级响应 (REQ-G1)
    - 优化 `bos_cli` 启动时的 import 链，使用延迟加载。
- [x] Task: 开发全息 TUI 实时拓扑视图 (REQ-G2)
    - 在 `bos dashboard` 中引入 `Graph` 渲染，展示 P2P 节点间的实时心跳。
- [x] Task: 实装统一语义错误提示 (REQ-G3)
    - 定义 `BOS_ERROR_SCHEMA`，替代原始的 Traceback 报错。
- [x] Task: Conductor - User Manual Verification 'Phase 2: 极客优化' (Protocol in workflow.md)

## Phase 3: 数字生命基座加固 (P1) [checkpoint: lifeform-hardened]
- [x] Task: NKS 事实因果链检索 (REQ-L1)
    - 在 `FactGraph` 中实装基于谓词权重的路径搜索算法。
- [x] Task: 实现 Agent 执行的断点自愈 (REQ-L2)
    - 联动 `D_Immunity` 自动重试被阻断的良性任务。
- [x] Task: 微欧 (micro-EU) 计量实装 (REQ-L3)
    - 精细化 `BaseMembrane` 的能量税逻辑，支持小数点后 6 位的动态计算。
- [x] Task: Conductor - User Manual Verification 'Phase 3: 生命加固' (Protocol in workflow.md)

## Phase 4: 全场景穿透与演化总结 (P2)
- [x] Task: 执行全场景 Vision-to-Action 压力测试
- [x] Task: 生成《SharedBrain B-OS 演化审计报告》
- [x] Task: Conductor - User Manual Verification 'Phase 4: 最终结项' (Protocol in workflow.md)
