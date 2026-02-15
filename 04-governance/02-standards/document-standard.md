---
Status: ACTIVE
Version: 1.0
Created: 2026-02-15
Owner: @Worker-Antigravity
Authority: 04-governance/INDEX.md
Layer: L2
Constraint: STRICT
---

# 📄 文档标准 (Document Standard) — L2 治理层

---
Status: ACTIVE
Version: 4.1 (Philosophy-Restructured)
Created: 2026-02-12
Updated: 2026-02-15
Author: @Worker-Antigravity
Owner: @Board (Scribe)
Authority: [02-heaven/05-fabrication/file-rule.md](02-heaven/05-fabrication/file-rule.md)
Layer: L2 治理层 (Governance Standard)
Constraint: 🔴 MANDATORY
---

## 0. 形式化摘要 ≝

```
DocumentStandard : Standard ⊂ Fabrication
内涵  ≝ {TripleLayerContent, SemanticMetadata, KebabLinking, MOFMapping}
外延  ≝ {f | f ∈ Markdown ∧ validates(f, governance_check.py)}
公理  ≝
    (S1) ∀f ∈ Doc: hasMetadata(f, {Status, Version, Owner, Authority})
    (S2) ∀f ∈ {L0, L1, L2}: hasContentStructure(f, {Layer0, Layer1, Layer2})
    (S3) Layer0_Syntax ≝ {≝, ∀, ∃, □, ◇, ⊢, ⊣, ⊕}
    (S4) ∀f ∈ Doc: hasMOF(f, {M0..M3})
前置  ⊣ {L0: FileRule, L-1: Philosophy Constitution §2.5}
衍化  ⊢ {L3: RFC_Implementation, L4: Documentation_Tooling}
映射  ⊢ MOF::M2 (Governance Model)
```

## 1. 内容结构标准 (Triple-Layer Loading Protocol) 🔴

根据 L-1 哲学总纲 §2.5，所有核心层级文件必须遵循以下结构：

### Layer 0: 形式化摘要 (Formal Summary) 🔴
*   **用途**: 供 AI 高速解析，作为系统长程记忆的"锚点"。
*   **必需符号**: 必须包含 `≝` (定义), `∀` (全称), `∃` (存在), `□` (必然), `◇` (可能)。
*   **关联属性**: 形式化描述 **前置 (⊣)**, **衍化 (⊢)**, **冲突 (⊕)**, **映射 (MOF)**。

### Layer 1: 形式化接口 (Formal Interface) 🟠
*   **用途**: 定义模块间的耦合关系与约束矩阵。
*   **必需内容**: 映射表、能力矩阵、层级关系图（推荐用 Mermaid）。

### Layer 2: 详细解释 (Detailed Explanation) ⚠️
*   **用途**: 供人类及 Worker 进行上下文理解与案例参考。
*   **要求**: 保持清晰的非嵌套标题结构，使用语义化的 Markdown。

## 2. 元数据标准 (Metadata Standard) 🔴

所有正式文档顶部必须包含 YAML Frontmatter 且包含以下字段：

| 字段 | 描述 | 校验规则 |
|:---|:---|:---|
| **Status** | 生命周期状态 | `ACTIVE`, `DRAFT`, `ARCHIVED`, `DEPRECATED` |
| **Version** | 文档版本 | `X.Y` (主版本.次版本) |
| **Owner** | 文档负责人 | 有效的角色标识符 (e.g., `@Prime`, `@Board`) |
| **Authority** | 授权依据 | 指向更高层级的文件路径或 RFC 编号 |
| **Constraint** | 约束级别 | `🔴 MANDATORY`, `🟠 STRICT`, `⚠️ REQUIRED` 等 |

## 3. 命名与链接标准 (Naming & Linking) 🔴

### 3.1 Naming ⛔
*   **全小写连字符**: `my-document-name.md`
*   **禁止**: 驼峰命名、下划线 (除 `INDEX.md` 等特殊标记)、中文字符。

### 3.2 Linking
*   **根路径引用**: `[Link Text](01-philosophy/...)`
*   **Backtick Reference**: 在正文中使用反引号包裹完整路径，如 `/04-governance/INDEX.md`。

## 4. 验证与审计 (Enforcement) 🔴

1. **自动门禁**: `governance_check.py` 会读取上述元数据，缺失关键字段的 PR 将无法通过。
2. **逻辑验证**: 未通过 `Pillar-10` 解析或 Layer 0 语法错误的文件，将被标记为 `Status: BROKEN`。

---
*Verified by: @Worker-Antigravity*
*Deducted from: L-1 Philosophy Constitution §2.5*
