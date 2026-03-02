---
Type: Law
Status: ACTIVE
Version: 1.0.0
Owner: @Prime
Layer: L2-Law
Constraint: [!!] Law 层文档定义系统行为规则，修改需要法律修订流程
Summary: 'Auto-distilled logic for R2-ACT-SYS-CE01-extension_standard.md via Shadow Reasoning.'
Tags:
- governance
- law
- rule
---

# 📐 07-扩展资源标准化协议 (Extension Standardization)
## 0. 形式化摘要 ≝

```logic
Law ≡ Constraint + Enforcement + Penalty
Protocol ≡ Procedure + Validation + Audit
Authority ≡ Z-Core/L1-Intent/rules/R1-ACT-SYS-VS01-int_01_vision_statement.md
```



## 1. Skill (技能) 规范
- **路径**: `Z-Spore/archetypes/skills/`
- **格式**: Markdown + YAML Frontmatter。
- **元数据**: 必须包含 `Capabilities` (能力标签) 和 `Prompt_Template`。

## 2. Workflow (工作流) 规范
- **路径**: `Z-Spore/archetypes/workflows/`
- **格式**: JSON/YAML。
- **内容**: 描述一个有向无环图 (DAG)，定义 Agent 间的任务传递顺序。

## 3. MCP Server 规范
- **注册**: 必须在 `CapabilityRegistry` 中以 `infra.mcp` 类型注册。
- **协议**: 必须遵循 Model Context Protocol 标准。

---
*"无规矩不成利维坦，无标准不成生命。"*
