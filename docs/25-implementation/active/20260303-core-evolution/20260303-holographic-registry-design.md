---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for 20260303-holographic-registry-design.md'
Tags:
- auto-metadata
Authority: docs/AGENTS.md
---

# Holographic Registry Design

## 1. Overview
The Holographic Registry decouples physical module paths from logical `bos://` URIs by scanning YAML frontmatter in `bos.organs.*` modules.

## 2. Metadata Schema
Every Organ module must include a YAML frontmatter block:
```python
"""
---
Type: Organ
Domain: execution
Resource: coordinator
Version: 1.0.0
---
"""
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
