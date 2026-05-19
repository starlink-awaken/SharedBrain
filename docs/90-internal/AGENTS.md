---
Domain: docs/90-internal
Type: DomainNavigator
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-05-14'
Authority: docs/AGENTS.md
Layer: L3
Summary: Internal result-doc routing for docs/90-internal with compatibility guidance.
Tags:
- compatibility
- redirect
- internal
---

# docs/90-internal — Internal Result Docs

## 🗺️ 位置与职责

本文件是 `docs/90-internal/` 的机器侧导航器，负责路由到**已接受的内部结果文档**。

## 📁 路由表

| Path | Purpose |
|---|---|
| `README.md` | Human-facing entry for internal result docs |
| `reports/` | Finalized internal reports |
| `root-memory/` | Historical session exports and memory snapshots |
| `architecture-debt-ledger*.md` | Accepted architecture/debt governance records |

## ✍️ 操作规范

- `90-internal/`: accepted result documents
- `99-internal/`: process and in-flight documents
- 不要将 WIP / 草稿内容写入本目录。
- 升格文档时保留来源追踪，但避免双 SSOT。

## 🔗 依赖关系

- Docs router: [../AGENTS.md](../AGENTS.md)
- Repo constraints: [../../AGENTS.md](../../AGENTS.md)
- Human entry: [README.md](README.md)

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/90-internal/AGENTS.md
```

## 📚 文档位置

- 人类入口：`docs/90-internal/README.md`
- 过程文档对应入口：`docs/99-internal/README.md`

## 🔄 如何更新本文件

- 新增结果文档分区时更新路由表。
- 过程/结果边界变化时同步更新“操作规范”与“依赖关系”。
