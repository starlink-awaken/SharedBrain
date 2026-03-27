---
Type: DomainNavigator
Layer: L1
Domain: docs/releases
Status: ACTIVE
Updated: 2026-03-27
Authority: docs/AGENTS.md
Keywords: [release, changelog, version, announcement]
Summary: Releases navigator for changelog and version announcement documents.
---

# 🚀 docs/35-releases/ — Releases & Changelog

## 🗺️ 位置与职责

> `docs/35-releases/` 记录正式发布公告、版本日志和对外版本说明。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `README.md` | 发布层总入口 | 首次进入 releases 目录 |
| `changelog.md` | 变更日志 | 查看版本变更 |
| `CHANGELOG.md` | [P5-P8 完整变更日志](../../CHANGELOG.md) | 查看 P5–P8 Digital Twin Evolution |
| `RELEASE-v8.0.0-OMEGA.md` | v8.0.0 发布说明 | 查看当前正式发布 |

## ✍️ 操作规范

- 发布说明以事实为准，不混入未验证的未来计划
- changelog 记录版本演变，release note 记录该版本正式结论
- 对外发布材料保持与 `docs/README.md` 的版本信息一致

## 🔗 依赖关系

- 上级导航：`docs/README.md`
- 策略入口：`docs/10-strategy/README.md`
- 参考资料：`docs/50-reference/README.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/35-releases/README.md
```

## 📚 文档位置

- [changelog.md](changelog.md) — 变更日志
- [CHANGELOG.md](../CHANGELOG.md) — P5-P8 完整变更日志
- [RELEASE-v8.0.0-OMEGA.md](RELEASE-v8.0.0-OMEGA.md) — 正式发布说明

## 🔄 如何更新本文件

- 新版本发布时更新路由表和文档位置
- changelog 与 release note 保持一致
- 每次修改后更新 `Updated:` 字段
