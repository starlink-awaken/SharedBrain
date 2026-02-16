---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 06-context/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L3
Constraint: REQUIRED
---

## 0. 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。



# 📋 RFC 操作速查卡 (RFC Quick Reference Card)

**Last Updated**: 2026-02-15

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
Step 1: 读 RFC 原文 (06-context/01-rfc/active/{RFC文件}.md)
Step 2: 撰写审议反馈
Step 3: 反馈文件统一归档至 reviews/{rfc-slug}/ 子目录
         命名: {reviewer}--review(--vN可选)--{date}.md
         示例: reviews/governance-sync/trae--review--20260215.md
Step 4: 更新 08-infrastructure/01-hive/Bulletin.md (可选 — 如果是重大发现)
Step 5: 通知协调者反馈已提交
```

---

## 反馈文件模板

详见 `06-context/01-rfc/templates/review-template.md`

---

## ⚠️ 关键规则

| 规则 | 说明 |
|:---|:---|
| 反馈唯一存储位置 | `06-context/01-rfc/active/reviews/{rfc-slug}/` — **不是** `07-memory/01-feedback/` |
| `07-memory/01-feedback/` 用途 | 仅用于任务生命周期反馈 (PICKUP/DELIVERY)，见 `04-governance/02-standards/soul-interface.md §10` |
| 命名规范 | RFC: `rfc--{slug}--YYYYMMDD.md`；Proposal: `prop--{slug}--YYYYMMDD.md`；包: `pack--{slug}/`；评审：`reviews/{slug}/{reviewer}--review(--vN可选)--YYYYMMDD.md` |
| Pre-Genesis 审批 | @Prime 直接决策（无 Board 投票） |
| RFC 模板 | `06-context/01-rfc/templates/rfc-template.md` |

---

## L-2/L-1/L0 命名与结构契约

- L-2 治理契约
  - 目录分层：active/ archive/ templates/ reviews/
  - 生命周期：DRAFT→REVIEW→APPROVED→IMPLEMENTED→ARCHIVED（否决/修订分支）
  - 影响扩散：APPROVED 后必须生成 Impact→GLOBAL_TODO 注入任务（仅协调者/@Worker-Kiro 或 RFC Sponsor 可写）
  - 注入 Schema：
    - fields: task_title, owner, priority(P0-P2), layer(L1-L4), rationale, source_rfc, due(optional)
    - Bulletin：重大影响需同步公告（C-Hive §2.1/§3.1）
- L-1 哲学契约
  - 熵减：统一命名、规范存放，评审文件集中在 reviews/
  - 语义锚定：slug 使用受控词汇表（governance-sync / unified-constraint-framework / layer-promotion / layer-thinking / synapse / task-dispatch / daa-mechanism / org-gov / personnel-gov / report-gov / role-runtime-infra / ai-agent-v3 / 3ra-arch）
  - 正交设计：RFC 正文与评审分离、提案与包分离
- L0 世界观约束
  - 不改 02-heaven/；所有规则引用以 UCF 为单一真理源
  - Protocol-T 覆盖声明：每个 RFC 必须声明覆盖层级及触发条件

---

## 一致性验证与影响扩散流程

1. 审议通过（APPROVED）
2. 评审者或 Sponsor 在 RFC 正文追加 Impact 列表
3. 协调者根据 Impact 生成 GLOBAL_TODO 任务（按 Schema）
4. 运行治理校验脚本：
   - `python 10-support/01-scripts/governance_check.py`
   - `python 10-support/01-scripts/link_check.py`
5. 重大变更同步 Bulletin（GOVERNANCE_UPDATE）
6. 定期回看 reviews/{slug}/，补齐 vN 序列与修订记录

---

## 当前活跃 RFC

| RFC | 状态 | 文件 |
|:---|:---|:---|
| Layer Promotion Protocol | SUPERSEDED | [RFC_Pack_Genesis_v2/Module_C_Immune/rfc--layer-promotion--20260215.md](./RFC_Pack_Genesis_v2/Module_C_Immune/rfc--layer-promotion--20260215.md) |
| Synapse Protocol v2 | APPROVED | [RFC_Pack_Genesis_v2/Module_B_Mind/rfc--synapse-v2--20260215.md](./RFC_Pack_Genesis_v2/Module_B_Mind/rfc--synapse-v2--20260215.md) |
| Synapse Protocol v1 | APPROVED (v1.1) | [rfc--synapse-v1--20260212.md](../../../09-output/02-archive/orphans/rfc--synapse-v1--20260212.md) |
| Standardized Review Process | DRAFT | [rfc--review-process--20260214.md](./rfc--review-process--20260214.md) |
| Three Realms Architecture | REVIEW | [rfc--3ra-arch--20260213.md](./rfc--3ra-arch--20260213.md) |
| Task Dispatch System | DRAFT | [rfc--task-dispatch--20260214.md](./rfc--task-dispatch--20260214.md) |
| Governance Freeze | PENDING_APPROVAL | [rfc--governance-freeze--20260213.md](./rfc--governance-freeze--20260213.md) |
| Personnel Governance | DRAFT | [rfc--personnel-gov--20260213.md](./rfc--personnel-gov--20260213.md) |
| Organizational Governance | DRAFT | [rfc--org-gov--20260214.md](./rfc--org-gov--20260214.md) |
| Formalizing Agent Governance | ENACTED | [../archive/rfc--formalize-agent-gov--20260211.md](../archive/rfc--formalize-agent-gov--20260211.md) |
| Committee Structure | APPROVED | [../archive/rfc--committee-structure--20260212.md](../archive/rfc--committee-structure--20260212.md) |
| Role Runtime Infrastructure | APPROVED (Blueprint) | [rfc--role-runtime-infra--20260212.md](./rfc--role-runtime-infra--20260212.md) |
| Task Priority & Accountability | DRAFT | [rfc--task-priority--20260212.md](./rfc--task-priority--20260212.md) |
| Report Governance | DRAFT | [rfc--report-gov--20260214.md](./rfc--report-gov--20260214.md) |

## 已归档 RFC

| RFC | 状态 | 文件 |
|:---|:---|:---|
| Architecture v2 Genesis | DEPRECATED | [archive](../archive/rfc--archive-v2-genesis--20260211.md) |
| VISION Enhancement | DEPRECATED | [archive](../archive/rfc-vision--enhancement-20260211-deprecated.md) |
| Structure Refactoring | DEPRECATED | [archive](../archive/rfc--structure-refactoring--20260211.md) |
| Three Realms v1 (Pre) | SUPERSEDED | [archive](../archive/rfc--3ra-v1-pre--20260213.md) |

---

*完整 RFC 流转协议见 `04-governance/03-protocols/c-hive.md §5`*
