---
Type: DomainNavigator
Layer: L1
Domain: docs/99-internal/04-archive
Status: ACTIVE
Updated: 2026-05-14
Authority: docs/99-internal/README.md
Keywords: [archive, historical, snapshots, internal]
---

# docs/99-internal/04-archive/ — Internal Archive Navigator

## 🗺️ 位置与职责

该目录保存**过程文档历史快照**，用于追溯，不作为当前执行 SSOT。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|---|---|---|
| `README.md` | 归档入口 | 首次检索归档资料 |
| `00-executive-summary.md` ~ `08-ethical-governance.md` | 历史阶段总结 | 回看阶段性产出 |
| `2026-03-14/` | 归档批次快照 | 需要回溯该批次演进过程 |
| `week1/` | 周期性治理原始产物 | 审计历史证据链 |
| `tech-debt-tracker.md` (archive copy) | 历史债务台账镜像 | 对照当前 SSOT 演进 |

## ✍️ 操作规范

- 归档文档默认只读，不做“当前态”更新。
- 当前有效结论应写入 `90-internal/` 或公开结果目录，不在本目录直接更新。
- 引用本目录内容时应标注“historical context”。

## 🔗 依赖关系

- 过程入口：`../README.md`
- 结果入口：`../../90-internal/README.md`
- 文档总入口：`../../README.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/99-internal/04-archive/AGENTS.md
```

## 📚 文档位置

- 内部过程入口：`docs/99-internal/README.md`
- 归档目录：`docs/99-internal/04-archive/`

## 🔄 如何更新本文件

- 仅在新增归档分区或归档规则变化时更新。
- 修改后验证本文件结构与链接完整性。
