---
Type: DomainNavigator
Layer: L1
Domain: docs/50-reference
Status: ACTIVE
Updated: 2026-05-14
Authority: docs/AGENTS.md
Summary: Reference documentation navigator for stable cheat sheets, standards, and technical notes.
Tags:
- reference
- standards
- compatibility
---

# docs/50-reference/ — Reference Navigator

## 🗺️ 位置与职责

`docs/50-reference/` 放置稳定的参考资料（标准、速查、实践指南），用于减少过程文档依赖。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|---|---|---|
| `50-api-reference.md` | API 参考汇总 | 快速查 API 面 |
| `51-developer-guide.md` | 开发参考 | 统一开发基线 |
| `52-devtools-catalog.md` | 工具目录 | 查询工具职责 |
| `53-architecture-simplified.md` | 架构简化视图 | 快速建立架构心智 |
| `migration-guide.md` | 迁移指南 | 版本/结构迁移时 |
| `performance-guide.md` | 性能指南 | 性能诊断与优化时 |
| `security-best-practices.md` | 安全实践 | 安全基线检查时 |

## ✍️ 操作规范

- 仅保留相对稳定、可复用的参考知识。
- 过程性讨论与草稿应放入 `99-internal/`。
- 若参考文档来源于过程稿，需在内容中完成去时序化与去任务化整理。

## 🔗 依赖关系

- Docs 路由：`../AGENTS.md`
- 开发者入口：`../02-developers/README.md`
- 架构入口：`../20-architecture/README.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/50-reference/AGENTS.md
.venv/bin/python -m pytest tests/unit/test_public_docs_quality.py -q
```

## 📚 文档位置

- 文档中心：`docs/README.md`
- 参考目录：`docs/50-reference/`

## 🔄 如何更新本文件

- 新增参考文档时更新路由表。
- 引用迁移时同步修复相对链接并重新验证。
