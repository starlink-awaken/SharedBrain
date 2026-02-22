---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 04-governance/03-standards/directory-governance-spec.md
Updated: '2026-02-16'
Created: 2026-02-16
Layer: L2
Constraint: STRICT
Type: Standard
---
## 0. 形式化摘要 ≝

```
System hygiene standard ≝ { ... }
```



# 🧹 System Hygiene Standard
> Meta-Mechanism Reference: 06-context/30-areas/rfc/active/rfc--discussion-to-protocol-mechanism--20260216.md

## 1. 目的 (Objective)

确保 SharedBrain 资产库的整洁、有序和可维护性。通过强制执行命名、位置和元数据规范，防止系统熵增。

## 2. 命名规范 (Naming Convention)

- **Kebab-case**: 所有文件名和目录名必须使用全小写字母和中划线 `-`。
  - ✅ `system-hygiene-standard.md`
  - ❌ `SystemHygieneStandard.md`, `system_hygiene.md`, `system hygiene.md`
- **角色前缀**: 角色 Profile 文件必须以 `@` 开头。
  - ✅ `@worker-claude.md`
- **系统文件**: 根目录下的核心系统文件使用全大写。
  - ✅ `SOUL.md`, `METAX.md`, `AGENTS.md`

## 3. 目录与位置规范 (Location & Structure)

- **语义归位**: 文件必须存放在与其 `SemanticLayer` 对应的支柱目录中。
- **禁止冗余索引**: 严禁在支柱根目录以外的深层目录中创建 `README.md`, `INDEX.md` 或 `AGENTS.md`。
- **禁止孤岛**: 任何新目录必须在所属支柱的 `.layermap.yaml` 中有明确定义，或继承自父目录。

## 4. 元数据规范 (Metadata)

- **Frontmatter**: 所有 Markdown 文件必须包含标准的 YAML Frontmatter。
- **必填字段**: `Status`, `Version`, `Owner`, `Created`, `Layer`, `Type`。

## 5. 强制执行机制 (Enforcement)

- **运行时拦截**: `InSituGovernor` 在执行 `write` 或 `create` 操作时，会自动校验命名和位置规范。违规操作将被物理拦截并抛出 `GovernanceViolation`。
- **定期审计**: 系统通过 `NeuralPulsar` 定期运行 `hygiene-check.py` 扫描全仓库。
- **提交拦截**: 部署 Git Hooks 拦截不符合规范的提交。

## 6. 豁免规则 (Exemptions)

- `.git`, `.venv`, `node_modules` 等第三方/工具目录。
- 以 `.` 开头的隐藏文件。
- 经 @Prime 特许的特殊资产。
