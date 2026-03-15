---
Type: Implementation
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L4
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Summary: Holographic registry design for decoupled component discovery in core evolution.
Tags:
- implementation
- core-evolution
- registry
- discovery
---

## 0. 形式化摘要 ≝

```logic
Document(CoreEvolutionHolographicRegistryDesign) :
    Define(Goal)    : 说明 holographic registry 如何支撑解耦发现与演化式注册
    Define(Scope)   : 组件发现、注册抽象、解耦加载与相关设计边界
□ (Registry_Design_Clear ↔ Contributors_can_explain_how_registry_abstractions_replace_fragile_coupling)
Constraint: "[!!] Registry design docs must keep discovery abstractions distinct from concrete bootstrap hacks"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当任务涉及组件发现、注册机制或解耦式加载时，参考本页。
>
> **使用时机**:
> 1. 设计 registry 能力时
> 2. 评审 registry 与 namespace 的协同关系时
>
> **禁止行为**:
> - 不要把临时导入补丁重新包装成 registry 设计

# Holographic Registry Design

## 1. Overview
The Holographic Registry decouples physical module paths from logical `bos://` URIs by scanning YAML frontmatter in `bos.organs.*` modules.

## 2. Metadata Schema
Every Organ module must include a YAML frontmatter block:
```python
""""""
```

## 3. Registry Logic
1. **Scan Phase**: Use `pkgutil.walk_packages` to iterate through `bos.organs`.
2. **Extraction Phase**: Parse the first docstring of each module to extract YAML.
3. **Mapping Phase**: Store mappings in a central `HolographicRegistry`:
   - `bos://execution` -> `bos.organs.execution.main_controller`
   - `bos://execution/coordinator` -> `bos.organs.execution.coordinator`

## 4. URI Resolution
`URIRouter.resolve(uri)` will:
1. Parse `uri` (e.g., `bos://economy/ledger/consume`).
2. Query `HolographicRegistry` for the module mapping.
3. Dynamically import the module: `importlib.import_module(module_name)`.
4. Call the appropriate handler on the Organ instance.
