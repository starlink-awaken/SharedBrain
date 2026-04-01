---
Type: Guide
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Layer: L1
Constraint: "[!!] Root CONTRIBUTING.md is the canonical GitHub community entrypoint"
Summary: Contributor workflow, validation commands, and contribution boundaries for SharedBrain B-OS.
Tags:
- contributing
- workflow
- tdd
- validation
---

## 0. 形式化摘要 ≝

```logic
Document(ContributingGuide) :
    Define(Goal)    : 帮助贡献者按项目约束准备环境、开发、验证并提交变更
    Define(Scope)   : 代码、测试、文档、运维脚本与 PR 工作流
□ (Contribution_Ready ↔ Contributor_can_change_code_and_verify_safely)
Constraint: "[!!] Root CONTRIBUTING.md remains canonical for repository community tooling"
```

## 🤖 AI Semantic Context

> **AI 指引**: 需要解释本项目贡献流程时，可先给出 root `CONTRIBUTING.md`，本页作为 docs 内导航副本与延伸说明。
>
> **使用时机**:
> 1. 贡献者准备开发环境和验证命令时
> 2. 需要从 docs 导航到贡献规范时
>
> **禁止行为**:
> - 不要把过期脚本、历史路径或未验证命令写成贡献标准



# Contributing to SharedBrain B-OS

> Canonical repository community entrypoint: [`/CONTRIBUTING.md`](../../CONTRIBUTING.md)

Welcome. This guide covers how to contribute code, scripts, organs, and documentation to the SharedBrain B-OS project.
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
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: "@YourHandle"
Summary: One-line description of what this tool does.## Adding or Modifying an Organ

Organs live in `organs/D-<Domain>/`. Each organ `.md` file **must** have:

```yaml```

Run `bin/devtools/scan_organs_metadata.py` after adding/modifying organs to verify compliance.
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
Type: <Infrastructure | Tool | Organ | Library | Hook>
Status: <ACTIVE | EXPERIMENTAL | DEPRECATED>
Version: 1.0.0
Owner: "@YourHandle"
Summary: One-line summary.## Commit Convention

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

- Check [开发工具目录](../05-reference/52-devtools-catalog.md) for available tools
- Check [简化架构说明](../05-reference/53-architecture-simplified.md) for system overview
- Open an issue or start a discussion in the repository
