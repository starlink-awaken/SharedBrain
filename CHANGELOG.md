# Changelog

All notable changes to SharedBrain are documented in this file.

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).
Versioning follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [5.4.0] — 2026-02-28 — *Immune & Dreaming*

### Added
- **RFC-032 ImmuneSubscriber** (Ring 4): Autonomous security scan every 6 pulses → `threat_overlay.json` (CLEAN/WARN/CRITICAL)
- **RFC-033 DreamingSubscriber** (Ring 5): Autonomous knowledge consolidation every 4 pulses → `dream_reports/`
- **RFC Intelligence Fabric**: `./brain rfc` command suite — 12 sub-commands for full RFC lifecycle management
- **PDD Engine (RFC-020)**: Unified proposal-driven development workflow with HIVE_CORE.db as SSOT
- **Dashboard v2**: 3 new panels — RFC status, Hive Ring subscribers, capability matrix
- **Capability Matrix v5.4**: 15 realized capabilities (added PDD Engine, GeneMaster, ImmuneSubscriber, DreamingSubscriber)
- **`brain help`** RFC lifecycle section with 12 new commands
- `CHANGELOG.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md` standard open-source files

### Changed
- Dashboard header now shows version + live timestamp
- `version.json` updated to `5.4.0`
- `README.md` rewritten to v5.4 with Quick Pulse status table and core subsystem table
- `HIVE_CORE.db` untracked from git (74 MB — use git-lfs or external storage if needed)

### Fixed
- Removed stray `02-heaven/test_shield.md` (TAMPERED CONTENT artifact)
- Cleaned stray test DB files from project root
- Fixed `.gitignore` typo: `text_amp.db-wal` → `test_amp.db-wal`

---

## [5.3.0] — 2026-02-27 — *RFC Triage + Governance Hardening*

### Added
- **RFC-ARCHITECTURE governance hardening program** — unified governance compliance tooling
- `governance_compliance.py` — unified compliance checker
- `rfc_scanner.py` — RFC index builder for HIVE_CORE.db
- `rfc_events.py` — RFC lifecycle event emitter
- `tasks.py` command module — full RFC lifecycle + tasks commands
- 71 new tests: `test_governance_compliance.py`, `test_rfc_scanner.py`, `test_rfc_commands.py`
- `runbook.md` — battle-tested operational procedures

### Changed
- RFC triage complete: 22 IMPLEMENTED, 3 PLANNED, 3 SUPERSEDED, 1 CLOSED
- Merged `origin/copilot/create-strategy-analysis-report` branch (22 conflicts resolved)

---

## [5.2.0] — 2026-02-26 — *PDD Engine + GEP Fingerprinting*

### Added
- **RFC-020 PDD Engine**: `brain propose / pdd-status / close` fully operational
- GEP fingerprinting system (Schnorr ZKP-based identity proofs)
- Mock sovereignty mode for CI/CD testing
- GeneMaster (`RFC-002/007`): gene distillation from high-quality experience fragments
- GENE Pack API v2

### Changed
- Brain CLI v5 bridge — Bun-powered TypeScript dispatcher
- All RFC commands now route through `commands/tasks.py`

---

## [5.1.0] — 2026-02-24 — *Symbiosis Blueprint + Phase 3*

### Added
- **Phase 3 Symbiosis Blueprint** — multi-agent economic cooperation protocols
- Sprint-0 automation and global-todo.md task board
- `memrl` command suite — MemRL intent/experience/gene/utility tracking
- Offline cache (`offline sync / cache get / set`)

---

## [5.0.0] — 2026-02-20 — *The Great Wiring (Epoch Beta)*

### Added
- **V5 Sovereign Telemetry**: ZK-PoA 2.0 identity locking, Sandbox L4, EventBus
- **Nectar Reward Loop**: automated EU Minting/Staking/Slashing/Dividends
- **AMP Adaptive De-noising**: tri-stage noise filtering (Semantic/Physical/Evolutionary)
- **Hive Pulse Engine**: 300s autonomous heartbeat with Ring 1–3 subscribers
- `EvolutionSubscriber`, `MetabolismSubscriber`, `BackpropSubscriber`
- `qmd` command suite — Quantum Memory Distillate node management
- Full governance compliance pipeline (4-gate pre-commit hook)
- 838+ test suite with SQLite-based integration tests

### Changed
- Architecture maturity: 100/100 (Epoch Beta fully achieved)
- All 11 pillars (00–10) stabilized with frontmatter governance

---

## [4.0.0] — 2026-02-15 — *Constitutional Foundation*

### Added
- 11-pillar constitutional architecture (00-origin through 10-support)
- Layer system: L-2 through L4 with enforcement
- SOUL.md — constitutional axioms for agents
- METAX.md — 5D cognitive loop architecture spec
- Governance check + link check pre-commit gates
- `./brain` CLI wrapper (Bun → Deno → Python fallback chain)
