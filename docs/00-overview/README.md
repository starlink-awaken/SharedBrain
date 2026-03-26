---
Type: DomainNavigator
Layer: L1
Domain: docs/overview
Status: ACTIVE
Updated: 2026-03-26
Authority: docs/AGENTS.md
Keywords: [overview, introduction, getting-started, roadmap, glossary, faq]
Summary: Overview and introduction navigator for the public documentation surface.
---

# 📘 docs/00-overview/ — Overview & Introduction

## 🗺️ 位置与职责

> `docs/00-overview/` 是 SharedBrain 的面向读者入口，承载产品总览、快速开始、入门、愿景、常见问题与术语。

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

- 首次浏览建议先看 `01-product-overview.md`、`02-quick-start.md`、`05-getting-started.md`
- 需要理解术语时优先打开 `glossary.md`
- 需要回答用户疑问时优先打开 `faq.md`
- `DEPENDENCIES.md` 记录依赖与环境说明，避免与主线架构文档混写

## 🔗 依赖关系

- 上级导航：`docs/README.md`
- 架构入口：`docs/20-architecture/README.md`
- 用户指南：`docs/30-user-guides/README.md`
- 参考资料：`docs/50-reference/README.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/00-overview/README.md
```

## 📚 文档位置

- [01-product-overview.md](01-product-overview.md) — 产品总览
- [02-quick-start.md](02-quick-start.md) — 快速开始
- [05-getting-started.md](05-getting-started.md) — 详细入门
- [06-roadmap.md](06-roadmap.md) — 路线图
- [glossary.md](glossary.md) — 术语表
- [faq.md](faq.md) — 常见问题

## 🔄 如何更新本文件

- 新增面向读者的入门文档时更新路由表
- 依赖、术语或入门流程调整时同步更新链接
- 每次修改后更新 `Updated:` 字段
