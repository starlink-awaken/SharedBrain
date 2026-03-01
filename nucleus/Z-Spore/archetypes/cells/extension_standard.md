---
Type: Standard
Status: ACTIVE
Authority: Z-Spore/dna/R0-ACT-SYS-AX01-14_holographic_routing_axiom.md
Layer: L0
Constraint: '[!!] EXTENSION_STANDARD'
---

# 📐 07-扩展资源标准化协议 (Extension Standardization)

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
