---
Type: Standard
Status: ACTIVE
Version: "1.0"
Owner: '@Worker-Antigravity'
Authority: 04-governance/INDEX.md
Created: "2026-02-18"
Updated: "2026-02-18"
Layer: L2
Constraint: REQUIRED
---
## 0. 形式化摘要 ≝

```
Capability standard ≝ { ... }
```



# 🧩 能力图谱标准 (Capability Matrix Standard)

本标准定义了 SharedBrain 系统的功能特性 (Features) 与 Agent 能力 (Capabilities) 的管理、维护与查询规范。

---

## 1. 核心目标
1.  **自我认知**: 让 AI Agent 能够快速查询系统当前具备、正在开发或已完成调研的能力。
2.  **路线图对齐**: 统一管理 RFC 提案与物理实现之间的状态转换。
3.  **动态发现**: 为 `Hybrid Cortex` 提供能力路由依据。

---

## 2. 能力生命周期 (Status Definitions)

| 状态 | 描述 |
| :--- | :--- |
| `RESEARCHED` | 已完成调研，具备理论基础，等待 RFC 或实施。 |
| `PLANNED` | 已通过 RFC 审议，列入开发计划。 |
| `WIP` | 正在开发/集成中。 |
| `ACTIVE` | 已上线，通过全量测试，可被 Agent 调用。 |
| `DEPRECATED` | 已废弃或被更高阶能力取代。 |

---

## 3. 管理机制：`capability-matrix.json`

系统在 `08-infrastructure/02-systems/skillforge/capability-matrix.json` 维护一份结构化的能力清单。

### 数据结构示例：
```json
{
  "evolution-engine": {
    "name": "演化引擎",
    "layer": "L3",
    "status": "RESEARCHED",
    "rfc": "rfc-evolution-engine-v1",
    "description": "支持系统能力的自主晋升与策略迭代。"
  }
}
```

---

## 4. 查询协议 (Discovery Protocol)

Agent 必须通过以下指令获取系统能力：
*   **对外网关**: `./brain capability` (查看活跃能力)
*   **对内网关**: `./_brain features --all` (查看全量路线图)

---
*维护者: @Worker-Antigravity*
# Meta-Mechanism: 06-context/01-rfc/active/rfc--discussion-to-protocol-mechanism--20260216.md
