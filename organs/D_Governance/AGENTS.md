---
Type: ModuleNavigator
Layer: L3
Domain: organs
Module: D-Governance
Status: ACTIVE
Updated: 2026-04-30
Authority: 5
Keywords: [governance, committee, strategy, thinking-paths, collaboration-protocol, workflow, cycle-runner, meta-orchestration]
---

# 🏛️ D-Governance — 元治理能力域

## ⚡ 快查

| 模块 | 路径 |
|------|------|
| 委员会体系 | `organs/committee.py` |
| 执行策略 | `organs/execution_strategy.py` |
| 思考路径 | `organs/thinking_paths.py` |
| 协作协议 | `organs/collab_protocol.py` |
| 工作流引擎 | `organs/workflow_engine.py` |
| 阶段管理器 | `organs/phase_manager.py` |
| 周期运行器 | `organs/cycle_runner.py` |

## 🗺️ 位置与职责

> `D-Governance` 是 B-OS 的**元治理能力域**（唯一真实来源 SSOT）。
> 定义 B-OS 系统如何组织开发周期、决策机制、执行策略和协作协议。

## 📐 层级位置

```
Z-Core (Authority=1) → Z-Microkernel (Authority=3)
→ D-Governance (Authority=5, 元治理域) ← 当前域
→ D-Execution (执行域) → D-Economy (经济域) → ...
```

## 📁 路由表

| 模块 | 路径 | 职责 |
|------|------|------|
| 委员会体系 | `organs/committee.py` | 决策机构、角色选举 |
| 执行策略 | `organs/execution_strategy.py` | 任务分配、优先级 |
| 思考路径 | `organs/thinking_paths.py` | 推理链、思考模式 |
| 协作协议 | `organs/collab_protocol.py` | 跨域协作、消息格式 |
| 工作流引擎 | `organs/workflow_engine.py` | 流程编排、状态机 |
| 阶段管理器 | `organs/phase_manager.py` | 开发阶段、里程碑 |
| 周期运行器 | `organs/cycle_runner.py` | 循环调度、定时任务 |

## ✍️ 操作规范

- 所有治理逻辑放入 `organs/` 子目录
- 保持域间解耦，不直接导入其他 D-* 域
- 使用 dataclasses 定义数据结构
- 遵循 B-OS 命名规范（snake_case.py）

## 🔗 依赖关系

- **依赖于**: stdlib, dataclasses
- **被依赖于**: bin/bos_cli/, tests/
- **不依赖**: 其他 D-* 域（保持域间解耦）

## ✅ 验证与测试

```bash
# 验证模块导入
python3 -c "from organs.D-Governance.organs.committee import CommitteeFactory; print('OK')"

# 运行治理域测试
python3 -m pytest tests/unit/test_p7_committee.py --override-ini="addopts=" -q
python3 -m pytest tests/unit/organs/D-Governance/ -q --override-ini="addopts=" --timeout=60
```

## 📚 文档位置

- `organs/D_Governance/README.md` — 域说明文档
- `docs/90-internal/governance/` — 治理相关文档
- nucleus/governance/AGENTS.md — 已迁移，原路径废弃
- nucleus/workflow/AGENTS.md — 已迁移，原路径废弃

## 🔄 如何更新本文件

新增治理模块时同步**路由表**；更新 `Updated:` 字段（`YYYY-MM-DD`）。

验证：`python3 organs/D-Logos/organs/context_compiler.py --validate organs/D_Governance/AGENTS.md`
