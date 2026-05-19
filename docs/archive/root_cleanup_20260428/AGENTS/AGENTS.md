---
Type: DomainNavigator
Layer: L0
Domain: docs/archive/root_cleanup_20260428/AGENTS
Status: ACTIVE
Updated: 2026-05-14
Authority: docs/archive/root_cleanup_20260428/SOUL.md
Keywords: [agent, archive, onboarding, governance]
Summary: Governance and routing for archived AI-agent context pack.
---

# docs/archive/root_cleanup_20260428/AGENTS/ — Archived Agent Context

## 🗺️ 位置与职责

该目录是历史阶段（root cleanup）保留的 Agent 上下文包，供追溯与兼容使用，不作为当前主线运行时唯一入口。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|---|---|---|
| `README.md` | 归档 Agent 入口 | 需要按旧流程回溯时 |
| `01-core/` | 宪法、架构、硬约束 | 回看历史约束模型 |
| `02-context/` | 当时项目状态快照 | 复盘历史阶段决策 |
| `03-instructions/` | 角色与工具说明 | 对照旧执行规则 |
| `04-memory/` | 历史经验沉淀 | 查找历史模式与教训 |

## ✍️ 操作规范

- 将此目录视作 archive 兼容层；当前新增治理规则优先更新 repo-root `AGENTS.md` 与 `docs/AGENTS.md`。
- 保留历史内容可读性，不删除关键追溯文件。
- 若修复坏链路，优先做最小改动并保持历史语义。

## 🔗 依赖关系

- 上级历史宪法：`../SOUL.md`
- 当前主线机器入口：`../../../../AGENTS.md`
- 当前文档路由：`../../../AGENTS.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/archive/root_cleanup_20260428/AGENTS/AGENTS.md
```

## 📚 文档位置

- 历史包入口：`docs/archive/root_cleanup_20260428/AGENTS/README.md`
- 当前文档入口：`docs/README.md`

## 🔄 如何更新本文件

- 仅在归档结构变化或兼容修复时更新。
- 更新后同步校验目录内 README/子索引链接可达性。
