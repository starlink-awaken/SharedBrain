---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for 20260303-technical-design.md'
Tags:
- auto-metadata
Authority: docs/AGENTS.md
---

## 0. 形式化摘要 ≝

```logic
Document(Name) :
    Define(Goal)    : [待补充 - 一句话描述文档目标]
    Define(Scope)   : [待补充 - 适用范围]
□ (Success_Criteria)
Constraint: "[!!]" (关键约束)
```

## 🤖 AI Semantic Context

> **AI 指引**: [待补充 - AI 应如何理解和使用此文档]
>
> **使用时机**:
> 1. [场景 1 - 待补充]
> 2. [场景 2 - 待补充]
>
> **禁止行为**:
> - [禁止事项 1 - 待补充]



# TECHNICAL DESIGN: SharedBrain B-OS Namespace & Holographic Registry

## 1. Problem Statement
The current SharedBrain B-OS architecture relies on non-standard `sys.path` manipulation to resolve internal dependencies and 'Organ' modules. This creates:
- High cognitive load for developers.
- Fragile dependency resolution.
- Poor IDE and static analysis support.
- Tight coupling between physical file paths and logical system URIs.

## 2. Proposed Solution: PEP 420 Namespace & Holographic Registry
We propose a dual-layer solution that standardizes the physical structure while preserving the biological 'Organ' metaphor.

### 2.1 Physical Layer: PEP 420 Namespace
Standardize all project components under the `bos.*` namespace.
- **Nucleus**: `bos.nucleus.spore`, `bos.nucleus.core`, `bos.nucleus.microkernel`.
- **Organs**: `bos.organs.<domain>`.

### 2.2 Logical Layer: Holographic Registry
A metadata-driven discovery engine that maps `bos://` URIs to standard Python module paths.
- **Discovery**: Scans `bos.organs` for modules with YAML frontmatter.
- **Mapping**: Decouples `bos://execution` from `/Volumes/Model/Workspace/SharedBrain/organs/D-Execution/organs/coordinator.py`.
- **Resolution**: `URIRouter` uses the registry to dynamically import modules via `importlib`.

## 3. Implementation Details

### 3.1 BaseMembrane 2.0
The new `BaseMembrane` (in `bos.nucleus.microkernel.base_membrane`) is the foundation of the refactored system.
- **Absolute Imports**: Uses `from bos.nucleus...` instead of relative or path-hacked imports.
- **BOS-URI Integration**: Provides a `call()` method that routes through the `URIRouter` and `HolographicRegistry`.

### 3.2 Holographic Registry Scanning
The registry uses `pkgutil.walk_packages` to discover organs at runtime, ensuring that adding a new organ is as simple as placing a file in `bos/organs/` with the correct metadata.

## 4. Migration Strategy
A 5-phase plan ensures a smooth transition:
1. **Preparation**: Create namespace structure and `bos-sdk`.
2. **Nucleus Migration**: Move core components and update internal imports.
3. **Organ Migration**: Move functional domains and implement the Registry.
4. **Cleanup**: Remove all legacy `sys.path` hacks.
5. **Verification**: Full test suite validation.

## 5. Benefits
- **Standardization**: Follows Python best practices.
- **Scalability**: New organs can be added without modifying core routing logic.
- **Maintainability**: Clear separation between physical location and logical role.
- **Security**: Enables granular security policies per namespace.
