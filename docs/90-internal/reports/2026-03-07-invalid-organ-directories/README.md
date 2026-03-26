---
Type: DomainNavigator
Layer: L3
Domain: docs/internal/reports/2026-03-07-invalid-organ-directories
Status: ACTIVE
Updated: 2026-03-26
Authority: docs/90-internal/reports/README.md
Keywords: [reports, invalid-organ-directories, cleanup]
Summary: Invalid organ directories report navigator for 2026-03-07.
---

# 🚫 docs/90-internal/reports/2026-03-07-invalid-organ-directories/ — Invalid Organ Directories

## 🗺️ 位置与职责

> 该目录存放无效 organ 目录修复与根因分析报告。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `README.md` | 任务总入口 | 首次进入该报告目录 |
| `01-root-cause-analysis.md` | 根因分析 | 查看问题成因 |
| `02-fix-summary-zh.md` | 修复总结 | 查看修复结论 |

## ✍️ 操作规范

- 报告记录修复过程，不作为当前规范
- 历史问题与修复方案保持配对

## 🔗 依赖关系

- 上级导航：`docs/90-internal/reports/README.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/90-internal/reports/2026-03-07-invalid-organ-directories/README.md
```

## 📚 文档位置

- [01-root-cause-analysis.md](01-root-cause-analysis.md)
- [02-fix-summary-zh.md](02-fix-summary-zh.md)

## 🔄 如何更新本文件

- 新增报告时更新路由表
- 修复结论变化时同步编号
- 每次修改后更新 `Updated:` 字段
