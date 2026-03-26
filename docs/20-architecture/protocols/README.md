---
Type: DomainNavigator
Layer: L2
Domain: docs/architecture/protocols
Status: ACTIVE
Updated: 2026-03-26
Authority: docs/20-architecture/AGENTS.md
Keywords: [protocols, contracts, architecture, governance]
Summary: Protocol navigator for canonical architecture and interaction contracts.
---

# 📜 docs/20-architecture/protocols/ — Protocol Navigator

## 🗺️ 位置与职责

> `docs/20-architecture/protocols/` 存放当前有效的架构协议与契约文档。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `README.md` | 协议总入口 | 首次进入 protocols 目录 |
| `collective-orchestration-contract.md` | 群体编排契约 | 群体执行 |
| `collective-runtime-contract.md` | 群体运行契约 | 运行时协议 |
| `external-onboarding-contract.md` | 外部接入契约 | 外部 worker 接入 |
| `hive-node-contract.md` | Hive 节点契约 | 节点模型 |
| `lineage-governance-contract.md` | 谱系治理契约 | 节点谱系 |
| `node-assembly-contract.md` | 节点装配契约 | 装配流程 |
| `role-skill-tool-assembly-contract.md` | 角色/技能/工具装配契约 | 角色模板 |

## ✍️ 操作规范

- 协议文档应尽量稳定，避免与实现细节混写
- 新契约先补协议再补实现与测试
- 变更影响多个子系统时应同步上级架构总览

## 🔗 依赖关系

- 上级导航：`docs/20-architecture/README.md`
- 参考资料：`docs/50-reference/README.md`
- 实施入口：`docs/25-implementation/README.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/20-architecture/protocols/README.md
```

## 📚 文档位置

- [collective-runtime-contract.md](collective-runtime-contract.md) — 群体运行契约
- [hive-node-contract.md](hive-node-contract.md) — Hive 节点契约
- [role-skill-tool-assembly-contract.md](role-skill-tool-assembly-contract.md) — 角色/技能/工具装配契约

## 🔄 如何更新本文件

- 新增协议时更新路由表
- 契约名称调整时同步上级 README 与实现测试
- 每次修改后更新 `Updated:` 字段
