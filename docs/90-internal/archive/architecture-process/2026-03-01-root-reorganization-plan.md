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



# Root Files & Documentation Reorganization Plan

## 1. Root Scripts to Move

| File | Current | Destination | Reason |
|------|---------|-------------|--------|
| `mark_task_in_progress.py` | Root | `bin/devtools/` | Development tool |
| `run_tasks.sh` | Root | `bin/ops/` | Operational script |
| `setup_longcat.sh` | Root | `bin/ops/` | Operational script |
| `bos_cli` | Root | `bin/` | CLI entry point (symlink) |
| `bos_daemon.pid` | Root | `.runtime/` | Runtime data |
| `workers.pid` | Root | `.runtime/` | Runtime data |
| `.coverage` | Root | Remove or move to `.runtime/` | Build artifact |
| `.python-version` | Root | `.github/` | CI configuration |
| `version.json` | Root | Keep or move to `nucleus/` | Version info |

## 2. Data Files Consolidation

Move scattered data/cache files to centralized locations:
- Create `.runtime/data/` for runtime data
- Keep `.pytest_cache/`, `.mypy_cache/` as-is (tool-specific)
- Review and clean up `.hypothesis/`, `.benchmarks/`

## 3. Docs Naming Standardization

### Current Issues
Files without numeric prefixes in numbered directories:
- `Microkernel_Decoupling_Design.md` → `27-microkernel-decoupling-design.md`
- `BOS-URI_Contract_Protocol.md` → `30-bos-uri-contract-protocol.md`
- `Implementation_Fix_Recommendations.md` → `31-implementation-fix-recommendations.md`
- `Omni-Evolution_Whitepaper.md` → Move to whitepapers/ with proper naming
- `Rule_Layer_Restructuring.md` → `32-rule-layer-restructuring.md`
- `RFC-003-Universal-Storage-DAL.md` → Already has RFC prefix, keep

### Naming Convention
- All files in numbered directories: `{number}-{kebab-case-name}.md`
- No spaces, no underscores in filenames (except RFC, PRDs)
- Assessment files: `{number}-{type}-assessment.md`

## 4. Document Classification & Sync Mechanism

### Classification
| Type | Description | Examples |
|------|-------------|----------|
| **State** | Current system state, must be kept in sync | Architecture docs, API references, Status documents |
| **Process** | Historical records, no sync needed | Meeting notes, Phase reports, Decision records |
| **Reference** | Static reference material | RFCs, Standards, Specifications |

### State Document Sync Mechanism
1. **Trigger-based updates**: CI/CD pipeline detects changes in code
2. **Automated scanning**: Script scans code for architectural changes
3. **Diff reporting**: Generate reports showing what docs need updating
4. **Review gates**: PRs require doc sync verification
5. **Tool integration**: Use `bin/devtools/docs_alignment/` tools

### Implementation
- Use the existing `docs/tools/` (now `bin/devtools/docs_alignment/`) for automated scanning
- Add CI check: `python -m bin.devtools.docs_alignment.cli verify --threshold 90`
- Create `.github/workflows/doc-sync.yml` for automated checks
- Tag state docs with `Status: ACTIVE` in frontmatter

## 5. Entry Point Docs Update

### SOUL.md Updates Needed
- Update paths that changed (scripts/ → bin/devtools/)
- Update Last Sync date
- Verify all referenced paths exist

### README.md Updates Needed
- Update "Ignition" section for new paths
- Update any references to moved scripts
- Update bin/ structure reference

### AGENTS.md Updates Needed
- Review and update agent configurations
- Check for any path references

## 6. Implementation Order

1. Move root scripts to bin/
2. Move runtime data files to .runtime/
3. Fix docs naming (batch rename)
4. Create doc-sync mechanism (CI workflow)
5. Update entry point docs
6. Commit and push
