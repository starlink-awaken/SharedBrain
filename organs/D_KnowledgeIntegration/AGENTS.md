---
Type: ModuleNavigator
Layer: L2
Domain: organs
Module: D-KnowledgeIntegration
Status: ACTIVE
Updated: 2026-04-30
Authority: 3
Compiled-From: []
Keywords: [knowledge, integration, freshness, context, query, pattern]
---

# D_KnowledgeIntegration — Knowledge Integration & Context Engine

## ⚡ 快查

- 知识查询 → `services/knowledge_query_service.py`
- 时效性管理 → `services/freshness/freshness_manager.py`
- 上下文注入 → `D-Execution/organs/engine/context_injector.py`
- 模式提取 → `services/pattern/pattern_extractor.py`
- 行为优化 → `services/optimize/behavior_optimizer.py`
- 详细架构 → `docs/ARCHITECTURE.md`

## 🗺️ 位置与职责

> `organs/D_KnowledgeIntegration/` 将 D-Harvest 收割的外部知识集成到 SharedBrain 系统。核心职责：知识查询、时效性管理、上下文注入、模式提取和行为优化。通过 FactGraph 与 D-Memory 深度集成。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `core/` | 核心数据模型和接口 | 需要扩展知识模型 |
| `services/` | 知识查询、时效性管理、上下文注入 | 实现集成逻辑 |
| `api/` | RESTful API 端点 | 外部调用入口 |
| `tests/` | 测试套件 | 运行测试 |
| `docs/` | 详细文档（ARCHITECTURE.md, API.md） | 查阅架构详情 |
| `migrations/` | 数据库迁移 | 更新数据模型 |

## 🔗 依赖关系

- 内部: `D-Harvest`, `D-Memory` (FactGraph), `D-Execution` (ContextInjector), `D-Genesis` (EvolutionLoop)
- 外部: `pytest`, `httpx`

## ✅ 验证与测试

```bash
pytest organs/D_KnowledgeIntegration/tests/ -v
```

## 📚 文档位置

- `docs/ARCHITECTURE.md` — 完整架构设计
- `docs/API.md` — API 端点文档
- `README.md` — 快速开始

## ✍️ 操作规范

- 修改前先读本目录 `AGENTS.md` 与父级 `organs/AGENTS.md`
- 新 `.py` 文件必须带 YAML frontmatter
- 跨域能力优先走 `bos://`，禁止反向 import
- 改动最小化，禁止删除架构 symlink

## 🔄 如何更新本文件

新增服务或变更依赖时更新本文件路由表和依赖关系。
