---
Type: Knowledge
Status: ACTIVE
Version: 1.0
Created: 2026-02-20
Owner: TBD
Layer: L2
---


# 04-Governance Layer

**Purpose**: Governance Layer - Standards, Protocols, and RFCs
**Score**: 509 (high complexity, distinct domain)
**Files**: 101 files, 9 subdirectories, 94 code files

## STRUCTURE
```
04-governance/
├── 01-standards/         # Technical standards, conventions
├── 02-protocols/         # System protocols, interfaces
├── 03-rfc-workflow/      # RFC lifecycle management
└── 04-compliance/        # Compliance checking, enforcement
```

## WHERE TO LOOK
| Component | Location | Role |
|-----------|----------|------|
| Standards | 01-standards/ | Coding standards, architecture patterns |
| Protocols | 02-protocols/ | Interface definitions, communication protocols |
| RFC workflow | 03-rfc-workflow/ | RFC lifecycle (proposal → approval → implement) |
| Compliance | 04-compliance/ | Enforcement of governance rules |

## CONVENTIONS
- RFC workflow drives all changes
- Standards enforce architecture consistency
- Protocols define inter-system communication
- YAML frontmatter for all governance docs

## ANTI-PATTERNS
- NEVER implement RFCs without Board approval
- NEVER bypass compliance checks
- DEPRECATED RFCs - Check status before use

## NOTES
- Governance layer enforces constitutional constraints
- Compliance checks run through In-situ Governor