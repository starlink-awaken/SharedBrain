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
Approval: '*   获得批准后，状态更新为 `APPROVED`。'
Draft: '*   Worker 创建草稿，存放在 `drafts/` 或直接在 `active/` 标记为 `Status: DRAFT`。'
ID: 在文件 Frontmatter 中指定，通常为 `RFC-[YYYYMMDD]-[Seq]`
Implementation: '*   实施完成后，将 RFC 移动至 `archive/`。'
Rejection: '*   若未通过，移动至 `archive/`。'
Review: '*   提交给 Board 或相关 Worker 审议。'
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



# 📜 RFC — L3 提案上下文 (RFC Context)


---

## 1. 定义 (Definition)

**RFC (Request for Comments)** 是 SharedBrain 中用于提出、审议和记录重大变更的标准文档。L3 层负责管理 RFC 的全生命周期实例。

```
RFC ≝ {
    ID: <RFC-ID>,
    Title: <Title>,
    Author: <Worker Role>,
    Type: <Protocol | Standard | Feature>,
    Status: <DRAFT | REVIEW | APPROVED | REJECTED>,
    Content: <Markdown>
}
```

## 2. 目录结构 (Structure)

RFC 严格按照生命周期状态存放：

```
06-context/01-rfc/
├── active/          # 正在审议或实施中的 RFC
├── archive/         # 已批准并实施完成，或已废弃的 RFC
├── drafts/          # 草稿阶段的 RFC (可选)
└── templates/       # RFC 标准模板
```

## 3. 命名规范 (Naming)

- **文件**: `rfc--[topic]--[date].md`
- **示例**: `rfc--protocol-t--20260214.md`
- **ID**: 在文件 Frontmatter 中指定，通常为 `RFC-[YYYYMMDD]-[Seq]`

## 4. 生命周期 (Lifecycle Management)

1.  **Draft**:
    *   Worker 创建草稿，存放在 `drafts/` 或直接在 `active/` 标记为 `Status: DRAFT`。
2.  **Review**:
    *   提交给 Board 或相关 Worker 审议。
    *   状态更新为 `REVIEW`。
3.  **Approval**:
    *   获得批准后，状态更新为 `APPROVED`。
    *   进入实施阶段。
4.  **Implementation**:
    *   实施完成后，将 RFC 移动至 `archive/`。
    *   更新状态为 `IMPLEMENTED`。
5.  **Rejection**:
    *   若未通过，移动至 `archive/`。
    *   更新状态为 `REJECTED`。

## 5. 关联协议

- **L2 RFC Protocol**: 必须严格遵循 `04-governance/03-protocols/rfc-protocol.md` 定义的格式和流程。
- **L1 Document Standard**: 必须符合文档标准。
