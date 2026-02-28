# SharedBrain — Copilot Instructions

## Build, Test & Lint

```bash
# Install
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Full test suite
pytest tests/ -v

# Single test file
pytest tests/test_<name>.py -v

# Lint (zero violations required on staged .py files)
ruff check . --fix

# Governance + link integrity check
make check
# or equivalently:
./brain check

# Run pre-commit gates manually (without committing)
bash .git/hooks/pre-commit
```

The pre-commit hook runs 4 gates in order: ruff lint → file size check → governance check → resonance (INDEX.md propagation). All must pass before commit proceeds.

## Architecture

SharedBrain is a constitutionalized AI infrastructure organized into **11 numbered pillars** (00–10), each with a Layer designation (L-2 to L4):

| Pillars | Role |
|---------|------|
| 00–02   | Foundation — Origin, Philosophy, Heaven (L0 laws; SEALED) |
| 03–04   | Control — Vision strategy, Governance standards |
| 05–06   | Action — Actors/agents, Active context & RFCs |
| 07–10   | Persistence — Memory/state, Infrastructure, Output, Support scripts |

**Core entry points:**
- `./brain` — CLI wrapper (tries Bun → Deno → Python fallback at `10-support/03-bridge/brain.ts` / `sharedbrain-interface.py`)
- `08-infrastructure/02-systems/` — Core subsystems: `governance/`, `core/`, `pao/`, `hive/`, `sovereign/`, `memory/`, etc.
- `10-support/01-scripts/` — Governance, synapse, link-check, and other operational scripts
- `07-memory/02-state/` — Live SQLite databases: `event_log.db`, `energy_ledger.db`, `omniscient_chain.db`

**Key system files:**
- `SOUL.md` v1.3.0 — Digital Life Constitution; defines existence, ontology, epistemology, ethics, life cycle, and the Soul Handshake awakening ritual
- `METAX.md` — 5D cognitive loop architecture spec
- `AGENTS.md` — Pillar matrix overview (auto-generated; do not edit directly)
- `CONFIGURATION.md` — Centralized YAML-format config reference

## Conventions

### Markdown Frontmatter (Required for all .md in 00–10 pillars)

Every `.md` file inside a numbered pillar directory **must** start with YAML frontmatter containing these required fields:

```yaml
---
Type: Knowledge        # Document | Standard | Protocol | Config | Knowledge | Matrix ...
Status: ACTIVE         # ACTIVE | DRAFT | DEPRECATED | ARCHIVED | REVIEW
Version: '1.0'
Owner: '@Worker-Name'
Authority: 04-governance/INDEX.md   # required for compliance check
Created: '2026-02-20'
Layer: L2              # L-2 | L-1 | L0 | L1 | L2 | L3 | L4
---
```

L0 files (`02-heaven/`) are `Constraint: SEALED` — never modify them directly.

### File Naming

- English only; underscore `_` as word separator for most files
- Dates as suffix in `YYYYMMDD` format: `RFC_Vision_20260211.md`
- Versions before dates: `RFC_Architecture_v2_20260211.md`
- kebab-case is also accepted for scripts and some project files

### Python

- Max **400 lines** per file (warning at 401–800; commit **blocked** at >800 — split into modules)
- Ruff with `line-length = 100`, target Python 3.10+
- Never use bare `# noqa` — always specify the rule code: `# noqa: E701`
- `lib/` modules are held to `mypy` strict mode

### Commits

Format: `<prefix>(<scope>): <short description>`

| Prefix | Use |
|--------|-----|
| `feat` | New feature |
| `fix` | Bug fix |
| `refactor` | Restructure, no behavior change |
| `test` | Tests only |
| `docs` | Documentation only |
| `style` | Formatting, whitespace |
| `chore` | Build, deps, CI |

### Tests

- Test count must never decrease — PRs that remove tests without replacement are rejected
- Use `tmp_path` fixtures for file I/O tests
- Prefer real SQLite databases over mocks (Article IX integration test standard)
- Test files live in `tests/`; named `test_*.py`

### Governance Scripts

- `10-support/01-scripts/governance_check.py` (underscore) — unified governance checker; supports `--fix`, `--verbose`, `--layer`
- `10-support/01-scripts/governance-check.py` (hyphen) — thin subprocess wrapper for backward compat
- Both scripts ignore `.conductor/` and `.omc/` (auto-generated dirs)

### Git / Repo Hygiene

- `07-memory/09-audit/` is a **nested git repo** with 23k+ files — it is in `.gitignore` and must **never** be re-tracked
- If `git add` fails with exit 128, check for a stale `.git/index.lock`
- `AGENTS.md` is auto-generated — do not edit directly

## Context Navigation

Avoid full-repo scans. Use targeted lookups:

```bash
./brain find <keyword>          # semantic search
./brain context --target <path> # load context for a specific path
./brain dashboard               # system-wide health overview
```

Each `INDEX.md` in a pillar directory serves as the entry point for that pillar's content.
