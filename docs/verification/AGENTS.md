---
Type: DomainNavigator
Layer: L1
Domain: docs/verification
Status: ACTIVE
Updated: 2026-03-26
Authority: docs/AGENTS.md
Keywords: [verification, validation, report, quality]
Summary: Verification and validation navigator for system reports and quality evidence.
---

# ✅ docs/verification/ — Verification & Validation

## 🗺️ 位置与职责

> `docs/verification/` 存放系统验证、校验、质量证明与发布门禁报告。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `README.md` | 验证层总入口 | 首次进入 verification 目录 |
| `system-report.md` | 系统验证报告 | 验证结果 |

## ✍️ 操作规范

- 验证报告必须区分事实、结论和遗留风险
- 发布决策引用此目录时应优先引用摘要或门禁结论
- 新增验证材料时同步更新主导航

## 🔗 依赖关系

- 上级导航：`docs/README.md`
- 发布入口：`docs/35-releases/README.md`
- 内部治理：`docs/90-internal/README.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/verification/AGENTS.md
```

## 📚 文档位置

- [system-report.md](system-report.md) — 系统验证报告

## 🔄 如何更新本文件

- 新增验证报告时更新路由表
- 门禁状态变化时同步相关发布文档
- 每次修改后更新 `Updated:` 字段
