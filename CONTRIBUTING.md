---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: CONTRIBUTING.md/INDEX.md
Updated: '2026-02-15'
Created: 2026-02-15
Layer: L4
Constraint: REQUIRED
Type: Knowledge
---
## 0. 形式化摘要 ≝

```
Contributing ≝ { ... }
```



# 🤝 贡献指南 (CONTRIBUTING)


---

> ⚠️ **本文件已迁移**。SharedBrain 的协作规范现由以下文件统一治理：

| 你需要... | 参考文件 |
| :--- | :--- |
| **了解系统本质与行为准则** | [`SOUL.md`](./SOUL.md) |
| **通信协议与 RFC 流程** | [`04-governance/03-protocols/hive-protocol.md`](./04-governance/03-protocols/hive-protocol.md) |
| **文档命名与元数据规范** | [`04-governance/02-standards/document-standard.md`](./04-governance/02-standards/document-standard.md) |
| **角色接口标准** | [`04-governance/02-standards/soul-interface.md`](./04-governance/02-standards/soul-interface.md) |
| **任务执行与交付** | [`02-heaven/05-fabrication/task-model.md`](./02-heaven/05-fabrication/task-model.md) |
| **治理运营保障** | [`04-governance/02-standards/governance-ops.md`](./04-governance/02-standards/governance-ops.md) |

### 🛠️ 技术规范 (Technical Standards)

1. **命名**: 目录与文件统一使用 `kebab-case`。
2. **SSOT**: 衍生索引 (`INDEX.md`, `AGENTS.md`) 严禁手动修改，由 `.layermap.yaml` 驱动。
3. **文档**: 遵循 [RFC-20260217-006](./06-context/01-rfc/active/rfc--open-source-documentation-system--20260217.md) 的开源化要求。

### 提交规范 (Git Commit Convention)

```
<类型>(<范围>): <描述>
```

| 类型 | 描述 |
| :--- | :--- |
| `feat` | 新功能 |
| `fix` | Bug 修复 |
| `docs` | 文档更新 |
| `refactor` | 重构 |
| `chore` | 构建/工具 |

---

*本文件保留为 GitHub 标准入口点。详细规范请直接参阅上述文件。*
