---
Authority: docs/AGENTS.md
---

---
Version: 1.0.0
---

---
Status: ACTIVE
---

---
Type: Unknown
---

---
Owner: '@Unassigned'
---

---
Version: 1.0.0
---

---
Type: Document
Status: ACTIVE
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



# Scripts to Bin Merge Plan

## Analysis

### Current Structure

**scripts/** directory:
- `architecture_cleanup.py` - standalone cleanup script
- `architecture_consolidation.py` - consolidation script
- `cleanup_config.yaml` - configuration file
- `parallel_architecture_consolidation.py` - parallel consolidation
- `verify_consolidation.py` - verification script
- `architecture_cleanup/` - module (orchestrator, validator, etc.)
- `governance/` - governance scripts (architecture_validator.py)

**bin/** directory:
- `bos_cli/` - CLI tool
- `bos_daemon/` - daemon tools
- `devtools/` - development tools (many scripts)
- `examples/` - example scripts
- `ops/` - operational scripts

### Finding
The `scripts/` directory is redundant with `bin/devtools/`. All scripts in `scripts/` should be moved to appropriate locations in `bin/`.

## Merge Actions

| Source | Destination | Reason |
|--------|-------------|--------|
| `scripts/architecture_cleanup.py` | `bin/devtools/architecture_cleanup.py` | Development tool |
| `scripts/architecture_consolidation.py` | `bin/devtools/architecture_consolidation.py` | Development tool |
| `scripts/parallel_architecture_consolidation.py` | `bin/devtools/parallel_architecture_consolidation.py` | Development tool |
| `scripts/verify_consolidation.py` | `bin/devtools/verify_consolidation.py` | Development tool |
| `scripts/cleanup_config.yaml` | `bin/devtools/cleanup_config.yaml` | Config for cleanup tools |
| `scripts/architecture_cleanup/` | `bin/devtools/architecture_cleanup/` | Module consolidation |
| `scripts/governance/architecture_validator.py` | `bin/devtools/governance/architecture_validator.py` | Governance tool |

## Post-Merge Actions

1. Remove empty `scripts/` directory
2. Update any imports that reference `scripts/`
3. Verify all moved scripts still work correctly
4. Update documentation if needed
