---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Codex'
Layer: L4
Authority: docs/AGENTS.md
---

# 稳定性与可用性治理专项

## 项目概述

**项目 ID**: 20260311-stability-governance-program  
**状态**: ACTIVE  
**目标**: 以治理专项方式持续修复影响 SharedBrain 使用、稳定性、架构一致性与产品易用性的关键问题。

## 核心原则

- 稳定优先，高风险模块冻结新功能扩张
- 用户可见契约优先于内部“看起来很强”
- 测试与状态指标必须真实，不允许估算型成功口径
- 多流并行，但必须边界清晰、验证独立

## 并行工作流

| Stream | 目标 | 首批范围 |
|--------|------|---------|
| A | 产品可用性与 CLI 契约 | `status`、`health`、`task list`、`task status`、`memory query`、`swarm radar` |
| B | 测试隔离与运行态污染治理 | `BOS_ROOT`、SQLite、队列、后台线程、全局单例 |
| C | 导入拓扑与静态分析收敛 | `sys.path` 注入、包入口、mypy/ruff 首层阻断 |
| D | 质量现代化与治理制度化 | 债务矩阵、gate review、指标基线、持续 burn-down |

## 第一阶段里程碑

### M1 止血

- `bos status` 不再展示假 `passing` 指标
- `TraceProvider` 不再在导入阶段初始化真实 SQLite
- `tests/unit/test_m10b_status_cli.py` 恢复稳定通过
- CLI 指南与真实命令契约同步

### M2 契约收敛

- 离线命令 / daemon 命令矩阵固化
- 核心命令全部具备契约测试
- daemon 断连错误结构与 CLI 表层显示一致

### M3 架构收敛

- `sys.path.insert` 存量开始持续下降
- whole-repo mypy 不再被非法包名首层阻断
- collect-only 不再触发后台线程和数据库副作用

## 基线命令

```bash
python3 -m pytest tests/unit/test_m10b_status_truthfulness.py -q --override-ini="addopts="
python3 -m pytest tests/unit/test_m10_trace_provider_import_safety.py -q --override-ini="addopts="
python3 -m pytest tests/unit/test_m10b_status_cli.py -q --override-ini="addopts="
python3 -m mypy organs nucleus bin --follow-imports=silent
ruff check .
```

## 退出标准

- 用户首条成功路径可在文档命令下真实复现
- 核心 CLI 契约不再依赖文档猜测
- 测试环境与仓库本地脏状态隔离
- 债务登记册与活跃计划保持同步
