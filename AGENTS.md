---
Type: RootNavigator
Layer: L0
Domain: shared-brain-bos
Status: ACTIVE
Updated: 2026-06-10
Authority: 1
Compiled-From: []
Keywords: [routing, navigation, setup, test, lint, git, ports, symlinks, entry-point]
---
# 🐋 SharedBrain B-OS — Global Agent Entry Point

> Scan this in 10 seconds, then go to the canonical doc.  Full detail lives in each directory's `AGENTS.md` and `docs/`.

## ⚡ Where to go

| Task | Go to |
|------|-------|
| Core routing / law rules | `nucleus/` |
| Business logic / add Worker | `organs/` |
| **Governance / committee / workflow** | **`organs/D-Governance/`** |
| API routes / daemon lifecycle | `nucleus/Z-Microkernel/infrastructure/bos_daemon/` |
| CLI commands / dev tools | `bin/` |
| Write / run tests | `tests/` |
| **Role definitions** | **`config/roles/`** ← P9 迁入（原 `roles/`） |
| **Plugin implementations** | **`config/plugins/`** ← P9 迁入（原 `plugins/`） |
| **External CLI Adapters** | **`organs/D-Execution/interfaces/`** ← Meta-Swarm Protocol |
| **MCP Server** | **`organs/D-Gateway/mcp_server/`** ← HTTP/SSE 支持 |
| Architecture deep-dive | `docs/20-architecture/` |
| System constitution | `SOUL.md` |

## 🧭 Top-level boundary classes

- `Core Runtime`: `nucleus/`, `organs/`, `bin/`, `config/`, `data/`, `tests/`, `deployment/`, `demos/`
- `Governance & Documentation`: `docs/`, `SOUL.md`, `AGENTS.md`, `README.md`, `conductor/`
- `Local / External Agent State`: `.agent/`, `.claude/`, `.gemini/`, `.kiro/`, `.omc/`, `.serena/`, `.sisyphus/`, `.plan/`
- `Ephemeral / Machine-local`: `.venv/`, `.pytest_cache/`, `.ruff_cache/`, `.hypothesis/`, `logs/`, `tmp*/`, `__pycache__/`

Rules:
- Do not add product/runtime code under `Local / External Agent State`.
- Treat these hidden tool directories as workstation or tool-integration assets unless a specific doc explicitly says otherwise.
- If a doc references files under those directories, read it as workflow context or historical evidence, not as a canonical runtime module.

## 🗺️ Layer dependency (single-direction — never reverse)

```
organs/D-* → nucleus/Z-Microkernel → nucleus/Z-Core → nucleus/Z-Spore
  (business)     (routing)              (law)            (genome)
```

## 🚫 Zero-tolerance rules

1. **No symlink deletion** — `D_*` / `Z_*` symlinks are architecture; loss = crash
2. **No reverse imports** — obey layer arrow above
3. **No raw Organ** — inherit `BaseMembrane`; never instantiate directly
4. **No hardcoded paths** — use `bos://` URIs or relative paths
5. **No Z-Core edits** — RFC + @Prime approval required
6. **No skipping tests** — run unit suite before every commit
7. **No missing frontmatter** — every new `.py` needs YAML `---` block

## 🔒 Reserved ports & symlinks

- `BOS_API_PORT=7420`  — FastAPI RPC
- `BOS_HEALTH_PORT=8080` — health/metrics
- `BOS_MCP_SSE_PORT=7421` — MCP HTTP/SSE for external CLI agents
- Symlinks: `organs/D_*→D-*`, `nucleus/Z_Core→Z-Core`, `nucleus/Z_Microkernel→Z-Microkernel`, `nucleus/Z_Spore→Z-Spore`

## ⚡ Mandatory commands

```bash
# Before every commit
python3 -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no
ruff check . 2>&1 | grep -v E902

# Metadata audit (new files)
python3 bin/metadata_audit.py --strict

# Git commit format
git -c core.hooksPath=/dev/null commit -m "type: message

Co-authored-by: Copilot <223556219+Copilot@users.noreply.github.com>"
```

## 📋 B-OS Import & Test Conventions (Phase 2/3/4 retrospectives)

**P-2-01** Root test files in `tests/unit/` use `test_m<N>_<feature>.py` (avoids subdirectory collisions).

**P-2-02** Import organs via underscore alias: `from organs.D_Gateway.organs.node_identity import …`
Never `sys.path.insert` + hyphen-directory import.

**P-3-01** Read API `__init__` signatures *before* writing integration tests (param names matter).

**P-3-02** New `tests/integration/` files use `test_m<milestone>_` prefix.

**P-4-01** BOS-URI cross-domain calls: `await self.call_uri("bos://domain/resource/action", {…})`
Direct cross-domain import is forbidden.

**P-4-02** BaseMembrane pattern: `class MyOrgan(BaseMembrane): def __init__(self): super().__init__(domain="D-X")`

**P-4-03** Python ≥ 3.13 only (`python3 --version`); `bun` for any JS/TS assets.

**P-5-01** Federation router tests: prefix `test_m4_` to avoid collision with organ-level tests.

**P-5-02** Plugin sandbox: memory_limit_mb is annotation-only (TD-010); do not assume enforcement.

**P-5-03** `data/db/core/` is auto-created on first FederationLedger init (TD-011 resolved).

**P-9-01** Governance/workflow code → `organs.D_Governance.organs.*` (not `nucleus.governance.*` or `nucleus.workflow.*`; those dirs removed in P9).

**P-9-02** Built-in roles → `config/roles/<role>.md`; built-in plugins → `config/plugins/examples/`; old root `roles/` and `plugins/` dirs deleted in P9.

**P-9-03** No new root-level runtime domains. New functionality goes into `nucleus/` (kernel tier) or `organs/D-*/` (domain tier). `conductor/` is docs-first governance/orchestration guidance; limited support code is allowed there only when it remains non-runtime-core and is explicitly documented.

**P-10-01** Cognitive Sifting: Long-running agent tasks should utilize `D-Memory-Sifter` (Think-and-Rank) to filter context before main inference.

**P-10-02** Agentic Memory: Proactively call `bos://D-Memory/store` after significant milestones. Use `forget` to resolve contradictions.

## 📚 Canonical docs

| Topic | Path |
|-------|------|
| Quick start | `docs/00-overview/02-quick-start.md` |
| Architecture | `docs/20-architecture/` · `docs/50-reference/53-architecture-simplified.md` |
| User guides | `docs/30-user-guides/` |
| Operations | `docs/40-operations/` |
| API reference | `docs/60-api/` |
| ADR decisions | `docs/90-internal/governance/adr/` |
| Tech debt | `docs/25-implementation/milestones/tech-debt-tracker.md` |

---

*Update `Updated:` and the route table when adding/removing top-level directories.*
*Validate: `python3 organs/D-Logos/organs/context_compiler.py --validate AGENTS.md`*
