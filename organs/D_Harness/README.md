---
Type: Organ Documentation
Status: Active
Version: 1.0.0
Owner: @Prime
Layer: D-Harness
Constraint: Must never execute untrusted agent code outside sandbox
Summary: '测试治具域 - 提供 LLM Agent 的统一测试、验证与 Arena 模式执行基础设施'
Tags:
- harness
- testing
- validation
- arena
Authority: organs/D-Harness/AGENTS.md
---

# D-Harness - 测试治具域

**版本**: 1.0.0
**状态**: Active
**作者**: @Copilot
**日期**: 2026-04-20

---

## 概述

D-Harness 提供面向 LLM Agent 的统一测试与验证基础设施。核心能力包括工具调度验证、输出重塑、模型校验、快照管理、供应链完整性检查和指标采集。

Arena 模式允许在受控沙箱中运行 Agent 测试，确保不可信代码不会逃逸执行边界。验证管线支持结晶化引擎（Crystallization Engine）对 Agent 输出进行结构化提纯，同时 Snapshot Manager 提供测试结果的快照与回放能力。

## 核心组件

| 组件 | 路径 | 说明 |
|------|------|------|
| ArenaHarness | `organs/arena/arena_harness.py` | Arena 模式测试治具入口 |
| HarnessController | `organs/core/harness_controller.py` | 测试治具生命周期控制器 |
| HarnessConfig | `organs/core/harness_config.py` | 治具运行时配置 |
| HarnessMetrics | `organs/core/harness_metrics.py` | 测试指标采集与上报 |
| HarnessLogger | `organs/core/harness_logger.py` | 结构化测试日志 |
| ModelValidator | `organs/validation/model_validator.py` | 模型输出校验器 |
| OutputReshaper | `organs/validation/output_reshaper.py` | Agent 输出重塑管线 |
| CrystallizationEngine | `organs/validation/crystallization_engine.py` | 输出结构化提纯引擎 |
| SnapshotManager | `organs/snapshot/snapshot_manager.py` | 测试快照管理与回放 |

## BOS-URI 接口

```
bos://harness/arena/run          # 启动 Arena 模式测试
bos://harness/arena/status       # 查询 Arena 执行状态
bos://harness/validation/check   # 执行模型输出校验
bos://harness/snapshot/save      # 保存测试快照
bos://harness/snapshot/restore   # 恢复测试快照
bos://harness/metrics/collect    # 采集测试指标
```

## 架构约束

- 所有 Agent 测试代码必须在沙箱内执行，禁止逃逸
- Arena 模式默认隔离网络与文件系统访问
- 输出重塑管线不得修改原始 Agent 响应语义
- 快照仅保存可序列化状态，不含运行时句柄
- 指标上报走 `bos://monitoring/metrics/push` 统一通道

## 依赖关系

- **被依赖**: `D-Execution`（Agent 编排依赖测试验证）、`D-Governance`（治理审批依赖校验结果）
- **依赖于**: `Z-Microkernel`（BOS-URI 路由）、`D-Monitoring`（指标上报）
