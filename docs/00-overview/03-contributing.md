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



# Contributing to SharedBrain B-OS

Welcome. This guide covers how to contribute code, scripts, organs, and documentation to the SharedBrain B-OS project.

---

## Table of Contents

- [Quick Start](#quick-start)
- [Repository Layout](#repository-layout)
- [Development Workflow](#development-workflow)
- [Adding a Devtool](#adding-a-devtool)
- [Adding or Modifying an Organ](#adding-or-modifying-an-organ)
- [Coding Standards](#coding-standards)
- [Testing Requirements](#testing-requirements)
- [YAML Metadata Standard](#yaml-metadata-standard)
- [Commit Convention](#commit-convention)
- [Pre-commit Hooks](#pre-commit-hooks)
- [Architecture Rules](#architecture-rules)

---

## Quick Start

```bash
# Clone and bootstrap
git clone <repo-url> SharedBrain
cd SharedBrain

# Create a virtualenv (recommended)
python3.13 -m venv .venv
source .venv/bin/activate

# Install Python deps
pip install -r requirements/core.txt
pip install -r requirements/dev.txt

# Install pre-commit hooks
pre-commit install

# Verify everything works
bin/bos-dev lint
bin/bos-dev test
```

---

## Repository Layout

```
SharedBrain/
├── bin/
│   ├── bos-dev          # Unified devtools entry point
│   ├── devtools/        # 50+ developer scripts (see DEVTOOLS_CATALOG.md)
│   └── ops/             # Operations scripts
├── nucleus/             # Core constitutional layer
│   └── Z-Core/          # Z-Microkernel and law files
├── organs/              # Cognitive organs (D-* domains)
├── conductor/           # Orchestration layer
├── tests/               # Test suite
│   ├── unit/
│   └── integration/
├── docs/                # Documentation
│   ├── DEVTOOLS_CATALOG.md
│   └── CONTRIBUTING.md  # This file
├── .agent/ .claude/ .gemini/ ...   # Local/external agent or MCP workflow state
└── pyproject.toml    # Tooling config for the repo-root runtime model
```

Important boundary:

- Hidden tool directories such as `.agent/`, `.claude/`, `.gemini/`, `.kiro/`, `.omc/`, `.serena/`, `.sisyphus/`, `.plan/` are not core product modules.
- Treat them as local workstation state, external agent integration assets, or workflow evidence unless a canonical doc explicitly promotes something inside them.
- New runtime/product code belongs in `nucleus/`, `organs/`, `bin/`, or `config/`, not in those hidden directories.

---

## Development Workflow

We follow a **micro-cycle** approach:

1. **Plan** — Understand the problem; check if an existing devtool already solves it.
2. **Test First** — Write failing tests before writing code (TDD: Red → Green → Refactor).
3. **Implement** — Minimal implementation to make tests pass.
4. **Lint & Check** — `bin/bos-dev lint && bin/bos-dev check`
5. **Commit** — Follow the commit convention below.
6. **Push** — `git push origin HEAD`

### Daily Commands

```bash
bin/bos-dev lint      # Ruff: lint + auto-fix
bin/bos-dev test      # pytest unit tests
bin/bos-dev check     # Architecture + governance review
bin/bos-dev health    # Live TUI dashboard
bin/bos-dev audit     # Authority chain audit
bin/bos-dev scan      # Scan for hardcoded paths
bin/bos-dev validate  # Validate rules
bin/bos-dev catalog   # Open devtools catalog
```

---

## Adding a Devtool

### 1. Create the script

All devtools live in `bin/devtools/`. Follow this template:

```python
#!/usr/bin/env python3
"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: "@YourHandle"
Summary: One-line description of what this tool does.
---
"""

import argparse
import sys


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="One-line description of what this tool does.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python bin/devtools/my_tool.py
  python bin/devtools/my_tool.py --verbose
""",
    )
    parser.add_argument("--verbose", "-v", action="store_true", help="Enable verbose output")
    args = parser.parse_args(argv)

    # Your implementation here
    ...


if __name__ == "__main__":
    main()
```

### 2. Requirements for all devtools

- ✅ YAML metadata header (see [YAML Metadata Standard](#yaml-metadata-standard))
- ✅ `argparse` with `--help` — every tool must be self-documenting
- ✅ `if __name__ == "__main__": main()` pattern
- ✅ Exit with `sys.exit(1)` on error, `0` on success
- ✅ No hardcoded absolute paths — use `BOS_ROOT` env var or relative paths

### 3. Register in the catalog

Add your tool to the appropriate section in `docs/DEVTOOLS_CATALOG.md`.

### 4. Optionally add to `bin/bos-dev`

If the tool is commonly used, add a subcommand to `bin/bos-dev`.

---

## Adding or Modifying an Organ

Organs live in `organs/D-<Domain>/`. Each organ `.md` file **must** have:

```yaml
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: "@YourHandle"
Layer: D-<Domain>
Constraint: <CONSTRAINT_CODE>
Summary: Brief summary of organ purpose.
Tags:
  - tag1
  - tag2
---
```

Run `bin/devtools/scan_organs_metadata.py` after adding/modifying organs to verify compliance.

---

## Coding Standards

### Python

- **Python 3.13+** — use modern syntax (`match`, `|` union types, `dict[str, int]` not `Dict`)
- **Ruff** for linting and formatting — `bin/bos-dev lint` runs it
- **Type hints** on all public functions
- **Docstrings** on all public classes and functions (Google style)
- No bare `except:` — always catch specific exceptions
- No hardcoded absolute paths — use `os.environ.get("BOS_ROOT", os.getcwd())`

### Shell Scripts

- `#!/usr/bin/env bash` shebang
- `set -euo pipefail` at the top
- Quote all variables: `"$var"` not `$var`

### TypeScript (if applicable)

- Use `bun` (not npm/yarn/pnpm)
- Strict mode enabled

---

## Testing Requirements

Tests live in `tests/`. We follow TDD — **tests before code**.

```bash
# Run unit tests
pytest tests/unit/ -v

# Run with coverage
pytest tests/unit/ --cov=. --cov-report=term-missing

# Run a specific test file
pytest tests/unit/test_my_feature.py -v
```

### Test structure

```
tests/
├── unit/           # Fast, isolated, no I/O
├── integration/    # Real services, real databases
└── conftest.py     # Shared fixtures
```

### Rules

- Unit tests must be fast (< 1s each)
- Integration tests may use real SQLite databases — prefer real over mocks
- Test file names: `test_<module_name>.py`
- Test function names: `test_<behaviour_description>`

---

## YAML Metadata Standard

Every Python file in this repo should have a YAML metadata header immediately after the module docstring:

```python
"""
---
Type: <Infrastructure | Tool | Organ | Library | Hook>
Status: <ACTIVE | EXPERIMENTAL | DEPRECATED>
Version: 1.0.0
Owner: "@YourHandle"
Summary: One-line summary.
---
"""
```

Verify compliance: `bin/devtools/scan_organs_metadata.py`

---

## Commit Convention

We use **conventional commits**:

```
<type>(<scope>): <short description>

[optional body]

Co-authored-by: Copilot <223556219+Copilot@users.noreply.github.com>
```

### Types

| Type | When to Use |
|------|------------|
| `feat` | New feature or capability |
| `fix` | Bug fix |
| `dx` | Developer experience improvement |
| `refactor` | Code change with no behaviour change |
| `test` | Adding or fixing tests |
| `docs` | Documentation only |
| `chore` | Tooling, deps, config |
| `perf` | Performance improvement |

### Examples

```
feat(economy): add EU surplus redistribution organ
fix(uri-router): resolve token collision on concurrent requests
dx: unified bos-dev entry point and devtools catalog
test(smart-runner): add NKS selector contract tests
docs(contributing): initial CONTRIBUTING guide
```

---

## Pre-commit Hooks

The following hooks run automatically on `git commit`:

| Hook | What it Checks |
|------|---------------|
| `yaml_metadata_hook.py` | All staged `.py` files have valid YAML metadata |
| `hardcoded_path_hook.py` | No hardcoded absolute paths in staged files |
| `code_quality_hook.py` | Ruff lint passes, no obvious code quality issues |

To run hooks manually:

```bash
pre-commit run --all-files
```

To skip hooks in exceptional circumstances (document why in your commit message):

```bash
git commit --no-verify -m "chore: emergency hotfix <reason>"
```

---

## Architecture Rules

SharedBrain B-OS follows the **Nine Articles of Development**. The most relevant for contributors:

| Article | Rule |
|---------|------|
| I | Every feature starts as a standalone library |
| II | Every library exposes a CLI (text in, text out) |
| III | No code before tests |
| VII | Maximum 3 projects for initial implementation — no future-proofing |
| VIII | Trust the framework; no unnecessary wrapper layers |
| IX | Test in realistic environments; real DBs over mocks |

Run `bin/bos-dev check` to verify your changes comply with architecture rules before pushing.

---

## Questions?

- Check `docs/DEVTOOLS_CATALOG.md` for available tools
- Check `docs/ARCHITECTURE_SIMPLIFIED.md` for system overview
- Open an issue or start a discussion in the repository
