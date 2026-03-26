---
Type: DomainNavigator
Layer: L1
Domain: docs/architecture-decisions
Status: ACTIVE
Updated: 2026-03-26
Authority: docs/40-architecture/AGENTS.md
Keywords: [architecture, decision, adr, design, digital-twin]
Summary: Architecture decision directory index for supplemental architecture material.
---

# 🏛️ docs/40-architecture/ — Architecture Decisions

## 🗺️ 位置与职责

> `docs/40-architecture/` 收纳架构决策、补充架构设计和与主架构视图并行存在的专项材料。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `README.md` | 架构决策目录入口 | 需要总览本目录时 |
| `decisions/` | 架构决策记录 | 查看 ADR 或决策说明 |
| `digital-twin-pipeline.md` | 数字孪生管道 | 数字孪生设计 |
| `nucleus-architecture.md` | Nucleus 架构 | 核心架构设计 |

## ✍️ 操作规范

- 架构决策材料集中放在本目录
- 不把当前 active architecture state 混进这里
- 与主架构总览对应时，优先链接 `docs/20-architecture/README.md`

## 🔗 依赖关系

- 上级导航：`docs/README.md`
- 主架构视图：`docs/20-architecture/`
- 内部治理：`docs/90-internal/`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/40-architecture/README.md
```

## 📚 文档位置

- [decisions/](decisions/) — 架构决策记录
- [digital-twin-pipeline.md](digital-twin-pipeline.md) — 数字孪生管道
- [nucleus-architecture.md](nucleus-architecture.md) — Nucleus 架构

## 🔄 如何更新本文件

- 新增架构决策或补充设计时更新路由表
- 与主架构总览的边界发生变化时同步 `docs/20-architecture/`
- 每次修改后更新 `Updated:` 字段
