---
Type: DomainNavigator
Layer: L1
Domain: data
Status: ACTIVE
Updated: 2026-05-08
Authority: 4
Compiled-From: []
Keywords: [data, artifacts, evidence, runtime, fixtures, generated]
---

# 🗃️ data — runtime artifacts & controlled datasets

## 🗺️ 位置与职责

`data/` 承载运行期产物、场景证据与受控样例数据，不承载核心运行时实现逻辑。  
Python 文件仅用于数据快照/衍生产物记录，业务代码应位于 `nucleus/`、`organs/`、`workflows/`。

## 📁 路由表

| 路径 | 职责 |
|---|---|
| `data/genome/` | 蒸馏/基因化产物快照（可追溯、可复核） |
| `data/personal_ingest/` | 个人摄取流水线运行数据与验证输出 |
| `data/scenario2/` | scenario2 管线输出与审议报告 |
| `data/planning_results/` | 规划任务运行结果（运行期产物） |

## ✍️ 约束

- 仅提交有治理价值的证据或基准数据；临时垃圾文件应忽略或清理。
- 不在 `data/` 引入运行时依赖链；不得替代 `workflows/` 或 `organs/` 的实现职责。
- 新增顶层子域时，更新本导航以保持可读路由。

## ✍️ 操作规范

- 运行期产物优先写入已约定子目录，避免新增散落文件。
- 新增 `.py` 快照文件时，保持可追溯命名（来源/日期/批次）。
- 提交前确认是否属于应入库证据；临时调试产物应清理或 gitignore。

## 🔗 依赖关系

- 依赖：`workflows/`（产物生成入口）、`docs/`（台账与审计说明）。
- 被依赖：质量审计与场景验收证据回放流程。
- 对外接口：文件级证据与快照，不提供运行时 API。

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate data/AGENTS.md
```

## 📚 文档位置

- 债务与波次台账：`docs/25-implementation/milestones/tech-debt-tracker.md`
- 架构总览：`docs/20-architecture/`
- 根导航：`AGENTS.md`

## 🔄 如何更新本文件

- 新增/调整 `data/` 子域时，同步更新“路由表”与“操作规范”。
- 发现新的证据类型时，先补充约束，再提交对应产物。
- 每次修改后运行 `context_compiler --validate` 保证结构合规。
