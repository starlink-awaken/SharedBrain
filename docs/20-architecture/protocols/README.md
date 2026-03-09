---
Type: Index
Status: ACTIVE
Layer: L2
Authority: docs/AGENTS.md
Summary: B-OS 交互与通信协议规范索引
---

# 📜 B-OS 协议规范 (Protocols)

## 0. 形式化摘要 ≝

```logic
Protocol_Registry :
    Define(Scope) : {Agent_Interaction, Gate_Review, Retrospectives}
    Axiom(Standardization) : ∀ interaction ∈ System: follows(interaction, defined_protocol)
```

## 📂 协议目录

| 协议名称 | 描述 | 文档 |
|---------|------|------|
| **Gate Review Protocol** | 定义 Milestone 完成后的准入审计标准 | [gate-review-protocol.md](gate-review-protocol.md) |
| **Retrospective Protocol** | 定义周期性系统复盘与经验沉淀流程 | [retro-protocol.md](retro-protocol.md) |

## ✍️ 操作规范

1. **协议遵从**：所有核心器官的交互必须遵循上述定义的标准化协议。
2. **新增协议**：新协议需经过 RFC 流程，通过后归档至此目录。
