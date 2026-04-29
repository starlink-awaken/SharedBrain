---
Type: Protocol
Status: ACTIVE
Authority: nucleus/Z-Core/L1-Intent/rules/R1-ACT-SYS-VS01-int_01_vision_statement.md
Layer: L2
Constraint: '[!]'
Protection: SACRED
Membrane:
  Protocol: Constitutional_Contract_v1
  Interfaces:
  - name: query_rights
    desc: 查询 Agent 在此法框架下的权限边界。
  Constraints:
  - trigger: SENSITIVE_OP
    action: InquisitionEngine.check_authority
    desc: 敏感操作必须匹配宪法授权。
Class: Cell
Created: '2026-03-01'
Updated: '2026-03-01'
Version: 1.0.0
Upstream: Z-Core/L1-Intent/rules/R1-ACT-SYS-VS01-int_01_vision_statement.md
Summary: 关于 R2-HER-SYS-CT01-law_81_ssot_conflict_resolution.md 的定义，主要涵盖 ---。
Tags:
- cell
- system-core
---

## 0. 形式化摘要 ≝



## 🤖 AI Semantic Context
> **AI 指引**: 这是系统的宪法。它规定了 Agent 的权限边界和核心禁令。你在执行敏感操作（如删除资产、跨域访问）前，必须检索此文件。

```
Ssot conflict resolution ≝ { ... }
```



# SSOT 冲突解决协议 (SSOT Conflict Resolution)

## 1. 核心原则
`.layermap.yaml` 是 SharedBrain 物理结构的唯一真实来源 (SSOT)。任何物理层与 `.layermap.yaml` 的不一致均视为“架构漂移”。

## 2. 冲突检测流程
系统（通过 `Neural Pulsar` 或 `./brain audit`）定期扫描物理目录并与 `.layermap.yaml` 对比：
1.  **Orphan Detection**: 物理存在但 `.layermap.yaml` 未定义的目录/文件。
2.  **Missing Detection**: `.layermap.yaml` 定义但物理不存在的资产。
3.  **Metadata Mismatch**: 物理位置正确但 Frontmatter 中的 `Layer` 或 `Owner` 与 `.layermap.yaml` 冲突。

## 3. 解决策略 (Resolution Strategies)

| 冲突类型 | 默认动作 | 解决逻辑 |
| :--- | :--- | :--- |
| **Orphan** | `QUARANTINE` | 将孤岛资产移动至 `data/archive/02-archive/orphans/`，并发出警报。 |
| **Missing** | `ALERT` | 标记资产为 `LOST`，请求 @Prime 确认是否从备份恢复。 |
| **Mismatch** | `FORCE_ALIGN` | 以 `.layermap.yaml` 为准，自动更新文件 Frontmatter。 |

## 4. 人工确认门控 (Human-in-the-loop)
涉及以下操作时，必须经过 @Prime 或 High-Privilege Worker 确认：
- 永久删除孤岛资产。
- 修改 L0/L1 层级的 SSOT 定义。
- 跨层级的大规模资产移动。

---
*维护者: @CTO-Antigravity*

## 元机制族引用

- 元机制族引用：`data/organs/memory/05-docs/docs/knowledge/distilled/active/pack--egmp-meta-mechanisms--20260216/README.md`
