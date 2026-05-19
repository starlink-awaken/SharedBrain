---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Track Specification: Comprehensive Iteration & Debt Remediation

## 1. Overview
This track defines a comprehensive iteration project for SharedBrain B-OS aimed at addressing critical technical debt, security vulnerabilities, and architectural violations identified in the recent Technical Audit. The goal is to ensure the system strictly aligns with its Omni-Sovereign vision and that all existing features remain functional and robust.

## 2. Core Objectives
- **Security:** Completely eliminate RCE vulnerabilities stemming from dangerous dynamic code execution (`eval`/`exec`).
- **Architecture:** Restore strict microkernel boundaries by resolving all L1/L2 layer violations.
- **Code Quality:** Incrementally refactor monolithic modules and enforce strict static typing.

## 3. Remediation Requirements
1. **Layer Violation Resolution:**
   - Audit and fix the 46 known layer violations across `D_Domains` (L2) and `Z-Microkernel` (L1).
   - Create or extend appropriate Z-Microkernel Facades (e.g., `path_facade.py`, `dna_facade.py`) to safely expose Z-Spore/Z-Core functionality to Organs.
2. **Security Hardening (Sandboxing):**
   - Replace all `eval()` calls with `ast.literal_eval()`, `ast.parse()`, or secure JSON parsing.
   - Replace all `exec()` dynamic imports with safe `importlib` implementations and explicit module whitelists.
3. **Incremental Monolith Extraction:**
   - Gradually extract functions and classes from monolithic files (like `execution_coordinator.py` and `agent_orchestrator.py`) into smaller, single-responsibility modules.
   - Maintain the existing public facades to avoid breaking dependent systems during extraction.
4. **Strict Typing:**
   - Introduce Python type hints to core modules.
   - Configure MyPy for strict checking on updated modules.

## 4. Non-Functional Requirements
- **CI/CD Enforcement:** Add automated security and architecture compliance checks to the GitHub Actions pipeline.
- **Backward Compatibility:** No existing features, `bos` CLI commands, or internal `bos://` URI routes may be broken during the refactor.

## 5. Acceptance Criteria
- [ ] Automated security scanners (e.g., Bandit) confirm **Zero** `eval()` or `exec()` usages in the codebase.
- [ ] Custom layer validation script (`validate_layer_isolation.py`) reports **Zero** layer violations.
- [ ] Strict Typing (`mypy --strict`) passes for all refactored core modules.
- [ ] All integration tests and the Zeta+3 Proof of Life demo (`docs/archive/legacy_20260428/demos/reproduce_zeta_3.py`) run successfully.

## 6. Out of Scope
- Adding new product features or creating new `D_Organs`.
- Complete rewrites or redesigns of existing monoliths (we are performing incremental extraction only).
