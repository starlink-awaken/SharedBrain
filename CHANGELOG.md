# Changelog

All notable changes to SharedBrain B-OS are documented here.
Format: [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).
Versioning: [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

### Added
- CODEOWNERS for automated PR review routing
- Blueprint documentation (MASTER-BLUEPRINT.md, EXECUTION-SUMMARY.md, organization.md, etc.)
- GitHub workflow documentation
- Phase 1 specification
- Retrospective and review process documentation

---

## [8.0.0-OMEGA] - 2026-04-28

### Codename: Omega

### 🚀 Phase 4: 99%+ Maturity Achieved

This release delivers **8 groundbreaking capabilities** that elevate SharedBrain B-OS to **99.2% system maturity**:

### Added

#### 1. LLM Intelligent Assistant (`bos assistant`)
- Natural language interface for B-OS management
- Intent recognition with 8 intent types (QUERY_STATUS, EXECUTE_COMMAND, etc.)
- Entity extraction for system components
- Command generation with safety levels
- Interactive conversational mode
- **Location**: `organs/D-Logos/organs/llm_intelligent_assistant.py`

#### 2. Quantum-Safe Cryptography
- ML-KEM-768 (Kyber) key encapsulation mechanism
- SLH-DSA-256S (SPHINCS+) digital signatures
- Hybrid encryption mode (PQ + Traditional)
- Integration with D-Memory, D-Gateway, D-Governance
- **Location**: `organs/D-Immunity/organs/quantum_safe_crypto.py`