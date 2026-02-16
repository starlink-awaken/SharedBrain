---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 10-support/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L4
Constraint: REQUIRED
Type: Knowledge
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



# 📐 Templates — 文档模板索引 (Cognition Assets)


---

## 1. 概览 (Overview)

`10-support/03-templates/` 包含系统的所有官方文档模板。这是系统的**一致性基石 (Consistency)**。

**核心功能**:
- 确保所有新文件的结构一致。
- 自动生成元数据 (Frontmatter)。
- 明确责任人与授权。
- 引导内容按标准填写。

## 2. 模板清单 (Inventory)

### 2.1 核心模板 (Core)
| 模板 | 描述 | 状态 | 适用场景 |
|:---|:---|:---|:---|
| `rfc-template.md` | RFC 提案标准模板。 | ✅ | [01-rfc] |
| `profile-template.md` | 角色 PROFILE 标准模板。 | ✅ | [05-actors] |
| `ten-pillar-template.md` | 十柱架构通用模板。 | ✅ | [Governance] |

### 2.2 辅助模板 (Support)
- `architecture-assessment-report-template.md`: 架构评估报告。
- `sprint-checklist-template.md`: 冲刺检查清单。

## 3. 使用规范 (Usage)

所有基于模板创建的文件，必须：
1.  **完整保留** 必要的 Frontmatter 元数据。
2.  **明确填写** `Status`, `Version`, `Owner`, `Authority` 字段。
3.  **遵守** L2 Document Standard。

### 3.1 创建 RFC
1. 复制 `rfc-template.md` 到 `06-context/01-rfc/{active|drafts}/`。
2. 重命名为 `rfc--[topic]--[date].md`。
3. 遵循 RFC Protocol 填写内容。

### 3.2 创建 PROFILE
1. 复制 `profile-template.md` 到 `05-actors/03-workers/`。
2. 重命名为 `@worker-[name].md`。
3. 遵循 Soul Interface 填写内容。

## 4. 维护 (Maintenance)

- 模板变更需走 RFC 流程。
- 定期由 @Worker-Kiro 检查模板合规性。
