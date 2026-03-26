---
Type: DomainNavigator
Layer: L1
Domain: docs/published
Status: ACTIVE
Updated: 2026-03-26
Authority: docs/AGENTS.md
Keywords: [published, article, external, release]
Summary: Published articles navigator for externally-facing shared materials.
---

# 📰 docs/published/ — Published Articles

## 🗺️ 位置与职责

> `docs/published/` 存放对外发布的文章、宣介材料与公开说明。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `README.md` | 发布层总入口 | 首次进入 published 目录 |
| `sharedbrain-technical-article.md` | 技术文章 | 对外发布文章 |

## ✍️ 操作规范

- 对外文章应保持表述稳定，避免引用未发布的内部实现细节
- 发布前需与 `docs/35-releases/` 的版本信息对齐
- 若内容失效，应通过新文章或修订稿替换

## 🔗 依赖关系

- 上级导航：`docs/README.md`
- 发布入口：`docs/35-releases/README.md`
- 参考资料：`docs/50-reference/README.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/published/README.md
```

## 📚 文档位置

- [sharedbrain-technical-article.md](sharedbrain-technical-article.md) — 技术文章

## 🔄 如何更新本文件

- 新增对外文章时更新路由表
- 发布内容变更时同步版本与引用
- 每次修改后更新 `Updated:` 字段
