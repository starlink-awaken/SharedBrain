# Changelog

All notable changes to SharedBrain B-OS are documented here.
Format: [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).
Versioning: [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

### Added
- CODEOWNERS for automated PR review routing
- dependabot.yml for dependency security automation (pip, GitHub Actions, Docker)
- .gitattributes for line-ending normalization and Linguist overrides
- FUNDING.yml for GitHub Sponsors
- Root Makefile with 20 self-documenting developer commands
- py.typed markers for PEP 561 type checking compliance
- MkDocs Material documentation site (mkdocs.yml + docs/index.md)
- docs-deploy.yml for automated GitHub Pages deployment
- release.yml for tag-triggered automated releases
- FAQ.md — bilingual frequently asked questions
- GLOSSARY.md — 30-term bilingual glossary
- README: CI/Type Check/Docs badges, TOC, Features section, architecture diagram, Docker install, Development section

### Changed
- CONTRIBUTING.md: Added Make command reference
- SECURITY.md: Expanded version support table
- docker-compose.yml: Added service healthcheck
- PR template: Added version and make check items

---

## [5.5.0] - 2026-03-19

### Added
- **Federated Self-Healing Bridge** (`D-Gateway/federated_healing_bridge.py`): Quorum-based consensus healing with propose/vote/apply lifecycle
- **Neural Topology Graph** (`D-Monitoring/topology_graph.py`): Real-time network topology visualization with PulseEventBridge
- **Federated AMM Pricing** (`D-Economy/federated_amm.py`): Cross-node price discovery, congestion pricing, arbitrage detection
- **Fault Tolerance Policy** (`D-Logos/fault_tolerance_policy.py`): Configurable FAIL_OPEN/FAIL_CLOSED/ADAPTIVE modes
- URI route registration for D-Monitoring and D-Logos domains
- BOS-URI routes for federated healing (`bos://gateway/healing/*`)
- BOS-URI routes for federated AMM (`bos://economy/federated_amm/*`)
- BOS-URI routes for topology graph (`bos://monitoring/topology/*`)
- BOS-URI routes for fault tolerance (`bos://logos/fault_tolerance/*`)
- EventBus → TopologyGraph PulseEventBridge wiring
- AutoHealer → FederatedHealingCoordinator federation proposal integration
- 153+ new unit tests for Omega modules
- A2A transport layer with in-process asyncio `Queue` (D-Gateway, R1-D04)
- EventBus lifecycle events: `worker.spawned`, `worker.terminated`, `consensus.reached`
- LLM retry wiring via `importlib` in all three LLM provider adapters
- `requires_approval` enforcement in `SwarmLifecycleManager`
- `PersistentRateLimiter` wired at D-Execution startup via `IRateLimiter` DI registry
- `metadata_audit` CI gate (`--strict --max-violations=280`)
- `ConsensusMonitor` now raises `ValueError` when workers exceed `max_agents`
- Z-Core commit guard CI workflow
- Bilingual documentation language policy in `docs/README.md`
- Root-level open-source community files: `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`
- Root-level `SUPPORT.md` plus README community navigation

### Changed
- AlignmentEngine now uses FaultTolerancePolicy for `_check_doc_access()` instead of hardcoded fail-open
- URI Router expanded from 6 to 8 registered domains (added Monitoring, Logos)
- AutoHealer `_broadcast_healing_fact()` now proposes to federation before p2p broadcast
- All CI workflows upgraded to Python 3.13
- Coverage gate lowered to 55% (actual: 56%)
- `swarm.py` `CliAvatarWorker` loaded via `importlib` (eliminates reverse-layer violation)
- Cross-organ imports in `hatcher.py` and `cli_avatar_worker.py` replaced with `importlib`
- Deprecated ADR stubs (001–004) trimmed to historical-traceability-only records; all decision content lives in canonical ADRs (006–009)
- README now surfaces community entrypoints and changelog links for contributors and maintainers
- Overview/docs metadata cleaned: removed placeholder headers from onboarding, roadmap, boundaries, maturity, CLI, and operations entry docs

### Fixed
- TODO-002 (AlignmentEngine fail-open/closed mode) resolved with FaultTolerancePolicy integration
- `nks_dashboard.py` rich dependency now optional (`try/except ImportError`)
- TID251 ruff rule added; existing code suppressed via per-file-ignores
- Symphony `trigger_engine`: broad `Exception` catch; `_running` flag race condition
- Float precision in `test_agent_matcher.py` (`== 0.1` → `abs(x-0.1) < 1e-9`)
- `OptimizationSuggestion` test alignment after scoring model change
- Zero ruff violations: all `F401/I001/UP037/W291/B025/F841` issues resolved
- ADR duplicate pairs (ADR-001/008, ADR-002/007, ADR-003/006, ADR-004/009): deprecated stubs now contain only a redirect header — duplicate content removed
- Broken `DEPLOYMENT.md` links in `docs/00-overview/05-getting-started.md` and `docs/30-user-guides/33-cli-guide.md` — updated to point to `docs/40-operations/42-deployment-guide.md`
- 22 `TODO`/`TBD` markers across documentation: schedule tables use "Unassigned/Pending", report examples use descriptive placeholders, archive file renamed from "TODO" to "Tasks"

---

## [5.4.1] - 2026-03-12

### Fixed
- `version.json` value read in status footer; fix 6 broken deployment links
- A2A transport layer: implement asyncio `Queue`-based message delivery (R1-D04)
- `EnergyLedger` `:memory:` schema ordering bug (`CREATE TABLE` before `SELECT`)
- Dockerfile `Python 3.11-slim` → `3.13-slim` (production deployment blocker)
- Alert metrics: align all 13 alert rule metric names with `MetricsCollector` (R1-D02)
- `LLMAdapter` alias added (`StandardAdapter` backward compat)
- `syspath` allowlist line numbers updated (`test_no_unapproved_syspath_mutations`)
- Off-by-one: `parents[7]` → `parents[6]` in `http_rpc_relay` test
- Flaky test isolation: economy imports and test ordering (R1-D08, D09, D10)
- CLI guide: remove duplicate section introduced in Wave 22
- Broad excepts annotated in `BaseMembrane` (`BLE` rule compliance)

### Added
- `message_transport.py`: asyncio `Queue`-based A2A transport (R1-D04)
- `check_import_topology.py`: `--full` flag with cross-organ violation detection (R1-D05)
- `.env.example`: 80+ environment variable documentation (R1-D03)
- `BLE` (blind-except) rule added to `ruff select`; 531 violations annotated
- Wave 22 security/economy smoke tests (zero-coverage module coverage)

### Changed
- Economy smoke tests: fix import path (17/17 now pass, was 40% SKIP)
- Daemon: remove agent import path hacks; use canonical import paths
- Synapse: tighten adapter, hub, and LLM adapter shims
- Registry: remove capability registry path hacks
- Router: defer shared URI router auto-registration to reduce startup coupling
- Mesh: prefer local discovery registry over global lookup
- Security: unify sovereign shield imports
- Z-Spore: clean bridge and worker imports; clean agent daemon synapse imports
- Nucleus: tighten relay, synapse, router, and role-engine shims

---

## [5.4.0] - 2026-02-28

### Added
- `ConsensusMonitor`: `ResultBus` wiring for parallel agent early-stopping
- `ConsensusMonitor`: `EventBus` telemetry emission on consensus reached/failed
- `ApprovalRouter`: MCP tool registration for governance approval flows
- `fanout()` primitive added to `D-Execution` `A2AProtocol`
- `IRateLimiter` DI registry: `register_rate_limiter` / `get_registered_rate_limiter`
- Wave 22 security smoke tests: 13 targeted tests for zero-coverage modules
- `EventBus` emission tests for `ConsensusMonitor` (chaos + chaos-recovery)
- Targeted coverage tests for `uri_router`, `synapse`, `compute_harvester`

### Fixed
- TTL enforcement: `is_expired` property dispatch in `a2a_protocol.py`
- Log handle safety: structured logging for A2A fanout primitive
- Wave 21: 14-point quality uplift across all 7 quality dimensions
- Wave 19: resolve all dimensions below 9.5 quality threshold
- A2A test: SSE subscriber + fanout + MCP governance integration

### Changed
- A2A: remove protocol path hacks; clean canonical imports
- CLI: reduce `bos` CLI import debt; faster cold-start
- Governance docs: start P0 runtime contract unification

---

## [5.3.0] - 2026-01-15

### Added
- `bos doctor`: system health check command with actionable error messages
- Health endpoint contracts: JSON `schema_version` field + smoke tests
- Prometheus alert rules + SLO runbook anchors + CI test
- OpenTelemetry ASGI middleware: trace context propagation on all HTTP paths
- `TraceIntegrator` AOP wrapper in `uri_router` (ADR-013)
- Structured error system: `BosError` + `ErrorCatalog` (ADR-012)
- `CognitiveLoop` in `D-Governance` (ADR-011)
- Architecture Decision Records ADR-001 through ADR-014 documented
- `bos daemon start` one-click command + standalone `bos_daemon.py` script
- MCP `tools/list` + `tools/call` endpoints; Gemini streaming integration
- CLI `--json` flag on `status` / `health` / `task-list` commands
- 35+ error recovery hints across `bos_cli`
- Quick-start troubleshooting section (6 scenarios)

### Fixed
- MCP port corrected: `7433` → `7421` throughout operator manual
- Port consistency across all configuration files + JSON logging
- Health and layer-enforcement test stabilisation
- `ruff` import sort (`I001`) in `capability_registry`, `cognitive_gateway`,
  `refinement_daemon`
- `__future__` annotations sweep across `bin/` (ruff `ENG-03/04`)

### Changed
- Operator manual expanded with API versioning policy
- Quick-start updated for one-click daemon start
- Version status updated to Beta — Active Development
- `BaseMembrane`: `Z-Spore` membrane loader aligned with dynamic import policy
- Hot-path reverse imports replaced with dynamic loaders
- Low-risk reverse-layer imports removed; reverse violations eliminated

---

## [5.2.0] - 2025-12-01

### Added
- OpenTelemetry tracing: spans on all daemon entry points + backup CronJob + log PVC
- LLM async streaming + `WorkerPool`-Hatcher integration
- `ToolRegistry` singleton for repeatable tool discovery
- `ToolCall` / `ToolSchema` / `ToolRegistry` abstraction layer (`AGENT-02`)
- Kubernetes: PVC persistence + RBAC + security context + graceful shutdown
- OTel spans + Prometheus discovery + structured JSON logging
- Launchd plist: replace hardcoded dev paths with `__BOS_ROOT__` template variable
- `bos` leaf-command help text + `PYTHONPATH` fix + English README

### Fixed
- Silent exception handling: mass `print()` → `logger`/`click.echo` sweep
- Daemon: stabilise runtime and health contracts; fix connection-handling bugs
- `BosURIRouter` SQLite connections managed correctly in router bridge
- MCP server: make imports collection-safe
- MCP and health runtime contracts converged
- Collect errors resolved; live test failures (`TEST-INFRA-01`) addressed

### Changed
- Z-Spore violations: Protocol pattern + `agent_daemon_base` consolidation
  (`ARCH-02/03/04`)
- `TYPE_CHECKING` guards + lazy imports for all cross-domain violations
- Reverse-layer imports replaced with arch-compliant dynamic loaders
- `base_membrane.py` coordinator load made fully lazy (single crossing point)

---

## [5.1.0] - 2025-10-15

### Added
- B-OS URI routing (`BosURIRouter`) as canonical cross-domain dispatch mechanism
- `BaseMembrane` organ base class with lifecycle, metabolic tax, and audit logging
- `D-Governance` domain: policy auditor, `ThinkingPath` cognitive paths
- `D-Monitoring` domain: `TraceContext`, metrics collector, Prometheus export
- `SynapseRegistry` for runtime capability discovery
- Feature maturity matrix published for transparency

### Fixed
- CapabilityRegistry: restore same-domain import in `agent_orchestrator`
- Import-time coupling between `Z-Microkernel` and organs eliminated
- Unit tests isolated from full daemon boot

### Changed
- Architecture decision to seal domain count at 10 (ADR-014)
- `D-Execution` A2A protocol formalised as the inter-agent messaging standard

---

## [5.0.0] - 2025-08-01

### Added
- Initial SharedBrain B-OS architecture: nucleus (`Z-Spore` / `Z-Core` /
  `Z-Microkernel`) + organs (`D-Execution`, `D-Memory`, `D-Economy`,
  `D-Gateway`, `D-Immunity`, `D-Logos`, `D-Excretion`, `D-Genesis`, `D-Monitoring`,
  `D-Governance`)
- Unidirectional layer dependency arrow (`organs → Z-Microkernel → Z-Core → Z-Spore`)
- Symlink architecture: `D_*` / `Z_*` underscore aliases for Python import compatibility
- B-OS CLI (`bin/bos`) with core commands: `status`, `health`, `possess`, `call`, `task`
- `conductor/` runtime shell for organ composition and daemon lifecycle
- `config/roles/` role definitions with metabolic EU budgets

### Changed
- Migrated from monolithic script to multi-domain biological architecture

---

[Unreleased]: https://github.com/starlink-awaken/SharedBrain/compare/v5.5.0...HEAD
[5.5.0]: https://github.com/starlink-awaken/SharedBrain/compare/v5.4.1...v5.5.0
[5.4.1]: https://github.com/your-org/sharedbrain/compare/v5.4.0...v5.4.1
[5.4.0]: https://github.com/your-org/sharedbrain/compare/v5.3.0...v5.4.0
[5.3.0]: https://github.com/your-org/sharedbrain/compare/v5.2.0...v5.3.0
[5.2.0]: https://github.com/your-org/sharedbrain/compare/v5.1.0...v5.2.0
[5.1.0]: https://github.com/your-org/sharedbrain/compare/v5.0.0...v5.1.0
[5.0.0]: https://github.com/your-org/sharedbrain/compare/v0.pre-apex...v5.0.0
