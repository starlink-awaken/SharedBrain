---
Type: DomainNavigator
Layer: L1
Domain: docs/overview
Status: ACTIVE
Updated: 2026-03-26
Authority: docs/AGENTS.md
Keywords: [overview, introduction, getting-started, roadmap, glossary, faq]
Summary: Navigator for the overview and introduction section of the documentation.
---

# 📚 docs/00-overview/ — Overview & Introduction

## 🗺️ 位置与职责

> `docs/00-overview/` 是面向读者的总入口，承载产品总览、快速开始、入门、愿景、术语与常见问题。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `README.md` | 总入口导航 | 首次进入 docs/00-overview/ |
| `01-product-overview.md` | 产品总览 | 了解 SharedBrain 是什么 |
| `02-quick-start.md` | 快速开始指南 | 首次使用，5分钟上手 |
| `03-contributing.md` | 贡献指南 | 如何参与项目 |
| `04-code-of-conduct.md` | 行为准则 | 社区规范 |
| `05-getting-started.md` | 详细入门 | 系统了解项目 |
| `06-roadmap.md` | 路线图 | 了解发展方向 |
| `07-product-vision.md` | 产品愿景 | 长期目标 |
| `user-manual.md` | 用户手册 | 详细使用说明 |
| `glossary.md` | 术语表 | 理解专业术语 |
| `faq.md` | 常见问题 | 快速解答疑问 |
| `DEPENDENCIES.md` | 依赖说明 | 了解项目依赖 |
| `prd-20260317.md` | 产品需求文档 | 详细需求规格 |
| `feature-maturity.md` | 功能成熟度 | 了解当前成熟度 |

## ✍️ 操作规范

- 面向新读者的内容优先放在本目录
- 介绍、愿景与入门文档应保持一致的术语和主线叙述
- `DEPENDENCIES.md` 只放依赖说明，不混入架构文档
- 新增读者入口时先更新本页，再更新 `docs/README.md`

## 🔗 依赖关系

- 上级导航：`docs/README.md`
- 架构入口：`docs/20-architecture/README.md`
- 用户指南：`docs/30-user-guides/README.md`
- 参考资料：`docs/50-reference/README.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/00-overview/AGENTS.md
```

## 📚 文档位置

- [README.md](README.md) — 总入口导航
- [01-product-overview.md](01-product-overview.md) — 产品总览
- [02-quick-start.md](02-quick-start.md) — 快速开始
- [05-getting-started.md](05-getting-started.md) — 详细入门
- [06-roadmap.md](06-roadmap.md) — 路线图
- [glossary.md](glossary.md) — 术语表
- [faq.md](faq.md) — 常见问题

## 🔄 如何更新本文件

- 新增/移动入门或总览文档时同步更新路由表
- 目录边界变化时同步 `docs/README.md`
- 每次修改后更新 `Updated:` 字段
