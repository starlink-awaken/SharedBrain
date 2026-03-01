---
Type: Legacy
Status: ACTIVE
Authority: Z-Core/L0-Genome/rules/R0-ACT-SYS-GN01-02_genesis.md
Layer: L0
Constraint: '[!]'
Membrane:
  Protocol: Standard_Contract_v1
  Interfaces:
  - name: lint
    hook: Z-Spore/engine/primordial_toolkit.py
    desc: 根据此标准执行格式化或规范检查。
  Constraints:
  - trigger: POST_WRITE
    action: audit_compliance
    desc: 产出物必须 100% 符合此标准细则。
Class: Gene
Created: '2026-03-01'
Updated: '2026-03-01'
Version: 1.0.0
Upstream: Z-Core/L0-Genome/rules/R0-ACT-SYS-GN01-02_genesis.md
Summary: 关于 R0-ACT-SYS-ST01-03_document_standard.md 的定义，主要涵盖 ---。
Tags:
- gene
- system-core
---

# 📄 B-OS 文档与资产标准 (Document & Artifact Standard)



## 🤖 AI Semantic Context
> **AI 指引**: 这是你在输出代码或文档时的“格律”。必须严格遵守，否则会导致系统性熵增，引发审计系统的删除动作。

## 0. 形式化摘要 (Formalism Summary) ≝

```logic
Document_Standard(File) : 
    Requires(Frontmatter) ∧ Requires(Formalism_Summary) ∧ Requires(Constraint_Matrix)
    Validate(Frontmatter.Layer) ∈ [-2..4]
    Validate(Naming_Convention) == "lowercase-kebab-case"
□ (System_Integrity ↔ ∀ f ∈ VFS: conformsTo(Document_Standard, f))
Constraint: "[!!]" (Strict_Format_Enforcement)
```

## 1. 约束矩阵 (AI-Friendly Constraint Matrix)

| 标识 | 描述 | 级别 |
| :--- | :--- | :--- |
| **[!!]** | **结构强制**: 严禁创建缺失 YAML Frontmatter 或形式化摘要的 .md 文件。 | MANDATORY |
| **[!!]** | **内容实质化 (Content Realization)**: 严禁在文档中使用占位符、假数据或待实现标记。所有描述必须是物理存在的真实内容。 | MANDATORY |
| **[!]** | **算子化**: 约束描述必须使用 `[!]`, `[!!]`, `[?]`, `[X]` 等语义算子。 | MANDATORY |

## 2. 物理格式规范 (Physical Format)

### 2.1 YAML Frontmatter [!!]
每一个文件必须以 YAML 开头，包含以下必填字段：
- `Type`: 对象类别（DNA, Law, Organ, Cell, Seed）。
- `Status`: 生命状态（ACTIVE, DORMANT, DEPRECATED）。
- `Authority`: 溯源授权链条。
- `Layer`: 所属脉轮层级（L-2 至 L4）。
- `Constraint`: 演化约束等级。

### 2.2 形式化模块 [!]
标题 H1 之后必须紧跟 `## 0. 形式化摘要 (Formalism Summary) ≝` 模块，包含一段 ````logic```` 代码块。

### 2.3 约束矩阵模块 [!]
形式化摘要之后必须包含 `## 1. 约束矩阵 (AI-Friendly Constraint Matrix)`，以表格形式量化 AI 的行为边界。

## 3. 命名与寻址
- **[!] 命名**: 必须使用 `01-name-of-file.md` 这种带有顺序编号的小写 kebab-case。
- **[!!] 根目录**: 严禁在根目录创建除 7 脉轮之外的非授权目录。

---
*“格式即秩序，结构即生命。”*