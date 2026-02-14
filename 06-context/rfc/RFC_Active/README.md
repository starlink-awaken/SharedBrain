# 📋 RFC 操作速查卡 (RFC Quick Reference Card)

**Last Updated**: 2026-02-12
**Authority**: `Protocols/C-Hive.md §5`

---

## RFC 状态机

```
[DRAFT] ──提交──→ [REVIEW] ──通过──→ [APPROVED] ──实施──→ [IMPLEMENTED]
                     │
                     ├──否决──→ [REJECTED]
                     └──修改──→ [REVISION] ──重新提交──→ [REVIEW]
```

---

## 审议者操作步骤 (5 步)

当你收到 RFC 审议请求（通过 Inbox 或 @Prime 指派）：

```
Step 1: 读 RFC 原文 (Context/RFC_Active/{RFC文件}.md)
Step 2: 撰写审议反馈
Step 3: 反馈文件存入 Agents/Committee/Active/RFC_{缩写}_{日期}/
         命名: RFC_{缩写}_{Worker标识}_REVIEW_{日期}.md
         示例: RFC_RRI_Kiro_REVIEW_20260212.md
Step 4: 更新 Hive/Bulletin.md (可选 — 如果是重大发现)
Step 5: 通知协调者 (@Worker-Kiro) 反馈已提交
```

---

## 反馈文件模板

```markdown
# RFC 审议反馈 — {RFC 标题}

**Reviewer**: @Worker-{你的名字}
**Date**: {日期}
**RFC Version**: {版本}
**Overall Assessment**: APPROVE / APPROVE_WITH_CONDITIONS / REQUEST_CHANGES / REJECT

---

## 总体评价
(一段话概述你的整体判断)

## 优点
- ...

## 问题与建议
| # | 类型 | 章节 | 问题描述 | 建议 | 严重程度 |
|:---|:---|:---|:---|:---|:---|
| 1 | 设计 | §X | ... | ... | HIGH/MEDIUM/LOW |

## 结论
(最终建议和下一步)
```

---

## ⚠️ 关键规则

| 规则 | 说明 |
|:---|:---|
| 反馈唯一存储位置 | `Agents/Committee/Active/` 或 `Archive/` (按 RFC 分组) — **不是** `Memories/Feedback/` |
| `Memories/Feedback/` 用途 | 仅用于任务生命周期反馈 (PICKUP/DELIVERY)，见 `SoulInterface §10` |
| 命名规范 | `RFC_{缩写}_{Worker标识}_REVIEW[_版本]_{日期}.md` |
| Pre-Genesis 审批 | @Prime 直接决策（无 Board 投票） |

---

## 当前活跃 RFC

| RFC | 状态 | 说明 |
|:---|:---|:---|
| [Architecture v2 Genesis](../RFC_Archive/RFC_Architecture_v2_Genesis_20260211_DEPRECATED.md) | ✅ APPROVED (v2.3) | 主架构文档 |
| [Agent Governance Framework](RFC_Formalizing_Agent_Governance_20260211.md) | ENACTED → Amendment 03 | 已生效 |
| [AI Agent Engine v3](RFC_AI_Agent_Engine_v3_20260211.md) | OPEN | AI Agent 引擎提案 |
| [VISION Enhancement](../RFC_Archive/RFC_VISION_Enhancement_20260211_DEPRECATED.md) | OPEN | 愿景增强提案 |
| [Role Runtime Infrastructure](RFC_Role_Runtime_Infrastructure_20260212.md) | APPROVED (Blueprint) | 角色运行时基础设施 (20 模块，方向性批准) |
| [Committee Structure Standardization](RFC_Committee_Structure_Standardization_20260212.md) | APPROVED | 委员会结构标准化 (已实施) |
| [Structure Refactoring](../RFC_Archive/RFC_Structure_Refactoring_20260211_DEPRECATED.md) | SUPERSEDED | 已被 Architecture v2 取代 |
| [Task Priority & Accountability](RFC_Task_Priority_Accountability_20260212.md) | DRAFT | 任务优先级与问责机制 |
| [Three Realms Architecture](RFC_Three_Realms_Architecture_20260213.md) | REVIEW | 三界架构 — 概念边界与本体论框架 |
| [Synapse Protocol](RFC_Synapse_Protocol_v1_20260212.md) | APPROVED (v1.1) | 突触协议 (文档连接机制) |
| [Governance Freeze](RFC_Governance_Freeze_20260213.md) | PENDING_APPROVAL | 治理冻结与实践验证 |

---

*完整 RFC 流转协议见 `Protocols/C-Hive.md §5`*
