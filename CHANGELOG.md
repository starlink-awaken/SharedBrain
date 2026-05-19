---
Type: Document
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
# Changelog

## [2.8.0-DELTA] - 2026-04-28
### 🚀 Major Evolution
- **Longevity Sentinel Physical Stress Test**: Completed 35-step end-to-end evolution cycle. Verified autonomous tool synthesis, multi-agent deliberation (@Council), and resilient failover.
- **Architectural Naming Unification**: Standardized all domain naming to `D_Domain` convention across codebase, documentation, and configuration files (replacing legacy `D-Domain`).
- **Technical Debt Remediation**: Resolved P0/P1 debts including `hypothesis` dependency gaps and formal validation script failures.

### ✨ Added
- **Neural Tool Factory (D_Genesis)**: Fully functional synthesis logic for Python-based tool generation.
- **HealthSpan Index**: New evolved tool (`biomarker_integrator.py`) for composite cellular health scoring.
- **React Dashboard**: Polished frontend for Longevity Sentinel monitoring.

### 🔧 Fixed
- **EvolutionForge Async Bridging**: Corrected `asyncio.run()` logic for handling async LLM responses in sync paths.
- **Agent Polling Stability**: `AgentDaemonBase` now respects explicitly passed `instance_id` for reliable task claiming.
- **Import Topology**: Fixed violations in test modules to satisfy the project's dependency contract.

### 📦 Changed
- **Worker Pool Scaling**: Upgraded `bos_daemon` to support dynamic process pool expansion (up to 8 workers).
- **Product Documentation**: Completely reorganized `product.md` with hierarchical capability mapping.
- **State Persistence**: Switched TUI dashboard to track the canonical `synapse_registry.db`.

---
## [2.7.5] - 2026-04-23
- Initial Debt Analysis and Remediation Plan.
- Refactored D-Execution type hints.
