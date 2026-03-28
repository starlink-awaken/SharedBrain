---
Type: DomainNavigator
Layer: L1
Domain: docs/user-guides
Status: ACTIVE
Updated: 2026-03-26
Authority: docs/AGENTS.md
Keywords: [user-guide, manual, tutorial, cli, extension]
Summary: User guides navigator for operational manuals, CLI usage, and extension guidance.
---

# 👤 docs/30-user-guides/ — User Guides

## 🗺️ 位置与职责

> `docs/30-user-guides/` 存放面向使用者的操作手册、CLI 指南和扩展开发说明。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `README.md` | 用户指南总入口 | 首次进入 user-guides 目录 |
| `31-holo-swarm-manual.md` | Holo Swarm 手册 | 使用蜂群编排 |
| `32-operator-manual.md` | 运维手册 | 系统运维 |
| `33-cli-guide.md` | CLI 指南 | 命令行使用 |
| `34-meta-swarm-guide.md` | Meta Swarm 指南 | 外部代理编排 |
| `35-extension-development.md` | 扩展开发 | 插件扩展开发 |
| `35-glossary.md` | 用户术语表 | 理解术语 |
| `36-governance-cockpit-demo.md` | Governance Cockpit Demo | 生成示例 bundle |
| `37-governance-cockpit-demo-showcase.html` | Demo 样板页 | 快速查看效果 |
| `extension-framework-guide.md` | 扩展框架指南 | 框架使用 |
| `quick-start.md` | 快速开始 | 简化版入门 |

## ✍️ 操作规范

- 用户指南以操作步骤为主，不混写架构推导
- CLI、运维、扩展三类内容分开维护
- 新增工具入口时先补本页再更新父级导航

## 🔗 依赖关系

- 上级导航：`docs/README.md`
- 运维入口：`docs/40-operations/README.md`
- API 参考：`docs/60-api/README.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/30-user-guides/README.md
```

## 📚 文档位置

- [31-holo-swarm-manual.md](31-holo-swarm-manual.md)
- [32-operator-manual.md](32-operator-manual.md)
- [33-cli-guide.md](33-cli-guide.md)
- [36-governance-cockpit-demo.md](36-governance-cockpit-demo.md) — Governance Cockpit 正式入口
- [37-governance-cockpit-demo-showcase.html](37-governance-cockpit-demo-showcase.html) — 静态样板页

> 运行示例：`python demos/tools/run_all_demos.py --only governance-cockpit`

## 🔄 如何更新本文件

- 新增用户指南时更新路由表
- 工具链变化时同步相关文档
- 每次修改后更新 `Updated:` 字段
