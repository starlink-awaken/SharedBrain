---
Type: DomainNavigator
Layer: L2
Domain: docs/internal/reports
Status: ACTIVE
Updated: 2026-03-26
Authority: docs/90-internal/AGENTS.md
Keywords: [reports, internal, completion, summary, audit]
Summary: Internal reports navigator for completion reports, audits, and implementation summaries.
---

# 📑 docs/90-internal/reports/ — Internal Reports

## 🗺️ 位置与职责

> `docs/90-internal/reports/` 存放内部完成报告、实施总结与审计报告。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `README.md` | 报告总入口 | 首次进入 reports 目录 |
| `2026-03-07-file-management/` | 文件管理架构实施报告 | 查阅文件管理历史 |
| `2026-03-07-cleanup/` | 代码清理报告 | 查阅清理历史 |
| `2026-03-07-invalid-organ-directories/` | 无效目录修复报告 | 查阅目录修复历史 |
| `2026-03-root-audits/` | 根审计报告 | 查阅根目录审计历史 |

## ✍️ 操作规范

- 报告记录事实、结论和遗留问题，不写成新的活跃计划
- 每个任务目录保留 README 作为索引
- 若报告内容演变为长期规范，应迁移到 governance 或 active docs

## 🔗 依赖关系

- 上级导航：`docs/90-internal/README.md`
- 相关归档：`docs/90-internal/archive/README.md`
- 相关治理：`docs/90-internal/governance/README.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/90-internal/reports/README.md
```

## 📚 文档位置

- [2026-03-07-file-management/README.md](2026-03-07-file-management/README.md)
- [2026-03-07-cleanup/README.md](2026-03-07-cleanup/README.md)
- [2026-03-07-invalid-organ-directories/README.md](2026-03-07-invalid-organ-directories/README.md)
- [2026-03-root-audits/README.md](2026-03-root-audits/README.md)

## 🔄 如何更新本文件

- 新增报告目录时更新路由表
- 报告状态变化时同步目录 README
- 每次修改后更新 `Updated:` 字段
