---
Authority: docs/AGENTS.md
---

---
Owner: '@Unassigned'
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
{}
---

---
Owner: '@Unassigned'
---

---
Version: 1.0.0
---

---
Type: ADR
Status: Accepted
Layer: L1
Phase: 4-6
Date: 2026-01-15
Authority: '@Prime, @Architect'
Summary: Python cannot import from hyphenated directory names. Load-bearing symlinks (D_*→D-*, Z_*→Z-*) bridge the canonical hyphenated names to importable underscore aliases. Never delete these symlinks.
Tags:
  - symlinks
  - python-import
  - naming-convention
  - architecture
  - phase-4-6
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



# ADR-009: Symlink Architecture for Hyphenated Directories

**Status:** Accepted
**Date:** 2026-01-15
**Deciders:** @Prime, @Architect
**Supersedes:** [ADR-004](./ADR-004-symlink-architecture-kernel-visibility.md) — Symlink Architecture for Kernel Visibility (retrospective)

---

## Context

B-OS biological naming uses hyphens for domain and nucleus layer directories:
`D-Execution`, `D-Memory`, `D-Economy`, `D-Gateway`, `D-Genesis`, `D-Immunity`,
`D-Logos`, `D-Excretion`, `D-Monitoring`, and the nucleus layers `Z-Microkernel`,
`Z-Core`, `Z-Spore`.

Hyphens are meaningful in the B-OS ontology — they signal a "domain boundary
marker" in the directory name. Biological nomenclature (`D-` = domain, `Z-` =
layer) was established in the Phase 4 architecture spec and appears throughout
documentation, READMEs, and spec files.

**The problem**: Python's import system treats directory names as package names.
Package names must be valid Python identifiers. Hyphens are not valid in Python
identifiers — `import organs.D-Execution.organs.worker_pool` raises a
`SyntaxError` at parse time, before even reaching the file system.

---

## Decision

Create **load-bearing symlinks** alongside every hyphenated directory, providing
an underscore-aliased name that Python can import:

### `organs/` symlinks

| Symlink (importable) | Target (canonical) | Created |
|---------------------|-------------------|---------|
| `organs/D_Economy` | `organs/D-Economy` | 2026-03-04 |
| `organs/D_Excretion` | `organs/D-Excretion` | 2026-03-04 |
| `organs/D_Execution` | `organs/D-Execution` | 2026-03-04 |
| `organs/D_Gateway` | `organs/D-Gateway` | 2026-03-04 |
| `organs/D_Genesis` | `organs/D-Genesis` | 2026-03-04 |
| `organs/D_Immunity` | `organs/D-Immunity` | 2026-03-04 |
| `organs/D_Logos` | `organs/D-Logos` | 2026-03-05 |
| `organs/D_Memory` | `organs/D-Memory` | 2026-03-04 |
| `organs/D_Monitoring` | `organs/D-Monitoring` | 2026-03-07 |

### `nucleus/` symlinks

| Symlink (importable) | Target (canonical) |
|---------------------|-------------------|
| `nucleus/Z_Microkernel` | `nucleus/Z-Microkernel` |
| `nucleus/Z_Core` | `nucleus/Z-Core` |
| `nucleus/Z_Spore` | `nucleus/Z-Spore` |

**`D_Governance` is a special case**: it exists as a real directory (not a symlink)
because the `D-Governance` domain directory was created with the underscore name
as its primary form. All other `D_*` entries are symlinks.

### Import convention

All source code imports via the underscore alias:

```python
# ✅ Correct — uses symlink alias
from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
from organs.D_Execution.organs.uri_router import BosURIRouter
from organs.D_Memory.organs.fact_graph import FactGraph
from organs.D_Economy.organs.energy_ledger import EnergyLedger

# ❌ Wrong — hyphenated name is not a valid Python identifier
from organs.D-Execution.organs.uri_router import BosURIRouter  # SyntaxError
```

Documentation, directory listings, and file paths use the **canonical hyphenated
names**. Python source code uses the **underscore symlink aliases**.

### Governance tool exception

`bin/devtools/cleanup/remove_invalid_organ_directories.py` explicitly knows
about this convention and must never remove `D_*` or `Z_*` symlinks, even
though they appear to be "duplicate" directories.

---

## Rationale

**Minimal change principle**: Renaming all hyphenated directories to underscored
ones would require updating hundreds of documentation references, spec files,
README headers, and git history. The symlink approach preserves the canonical
names while making Python happy.

**Transparency**: `ls -la organs/` immediately shows which entries are symlinks
and what they point to. There is no hidden magic — anyone can verify the mapping
with a single command.

**OS support**: macOS (HFS+, APFS) and Linux (ext4) both support symlinks natively.
The CI environment (GitHub Actions / macOS runner) resolves symlinks correctly
for Python imports.

**No runtime overhead**: Python resolves symlinks once at import time via the
file system. There is no per-call indirection cost after the first import.

---

## Consequences

### Positive
- Python can import any domain using the underscore alias without special loader hacks
- Canonical hyphenated names are preserved in all documentation and specs
- `ls organs/` shows both the canonical directories and their importable aliases
- Adding a new hyphenated domain requires only: `ln -s D-NewDomain D_NewDomain`
- Git tracks symlinks as first-class objects; the mapping is version-controlled

### Negative
- **CRITICAL: Deleting a `D_*` symlink breaks all Python imports for that domain.**
  This has happened during cleanup passes that treated symlinks as redundant copies.
  The `remove_invalid_organ_directories.py` governance tool was updated to
  explicitly preserve these symlinks.
- Some editors (VSCode, PyCharm) may show the same code tree twice (once under
  `D-Execution`, once under `D_Execution`), causing confusion for new developers
- IDE navigation may follow symlinks and show duplicate file references
- Windows (without Developer Mode symlink support) cannot use this architecture;
  B-OS is currently macOS/Linux only

---

## Alternatives Considered

**Rename all hyphenated directories to underscored**: `D-Execution` → `D_Execution`.
Rejected: breaks hundreds of documentation cross-references, spec files, and the
B-OS ontological naming convention established in Phase 4.

**Custom Python import finder**: A `sys.meta_path` hook that translates
`D_Execution` imports to the hyphenated directory at runtime. Rejected: adds
invisible magic to every Python process, is fragile across Python versions, and
is harder to debug than a filesystem-level symlink.

**Namespace packages**: Using `pkgutil`-style namespace packages to bridge names.
Rejected: same complexity as custom import finder; namespace packages add their
own import resolution complexities.

**Accept underscored directory names as canonical**: Use `D_Execution` as the
real directory name throughout documentation too. Rejected: conflicts with the
established biological naming convention and existing Phase 4–6 documentation.
