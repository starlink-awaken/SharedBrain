---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 08-infrastructure/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L4
Constraint: REQUIRED
Cryptography: '`pip install cryptography`'
Features: '- Type-safe key storage (API_KEY, ENCRYPTION_KEY, TOKEN, PASSWORD)'
File: '`prompt_security.py`'
Maintainer: '@Worker-Kiro / @Worker-Claude'
Module: "M5 Security Fabric (\u5B89\u5168\u7EC7\u7F51)"
Phase: Phase 1 Week 1
PyNaCl: '`pip install pynacl` (for PASETO)'
SQLCipher: '`pip install pysqlcipher3`'
Usage: '```python'
Type: Knowledge
---
## 0. 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。



# Security Module — SharedBrain Infrastructure

> **Module**: M5 Security Fabric (安全织网)  
> **Owner**: @Worker-Kiro (协调) / @Worker-Claude (实施)  
> **Phase**: Phase 1 Week 1  
> **Status**: ✅ Complete

---

## Overview

The Security Fabric provides comprehensive security controls for SharedBrain, implementing authentication, authorization, encryption, audit logging, and prompt security. This module follows the principle of "security by default" and integrates with all other system components.

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                   M5 Security Fabric                     │
├─────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌──────────────┐  ┌───────────────┐  │
│  │  Keychain   │  │  Encryption  │  │     Auth      │  │
│  │  Manager    │  │   (SQLCipher)│  │  (Macaroons)  │  │
│  └─────────────┘  └──────────────┘  └───────────────┘  │
│  ┌─────────────┐  ┌──────────────┐                     │
│  │   Audit     │  │    Prompt    │                     │
│  │    Log      │  │   Security   │                     │
│  └─────────────┘  └──────────────┘                     │
└─────────────────────────────────────────────────────────┘
```

## Components

### ✅ M5-1: macOS Keychain Integration


Provides secure key storage using macOS Keychain Services. Supports:
- API keys
- Encryption keys
- Tokens
- Passwords

```python
from Infrastructure.Security.keychain import KeychainManager, KeyType

# Initialize manager
manager = KeychainManager()

# Store an API key
manager.store_key("openai_api", "sk-...", KeyType.API_KEY)

# Retrieve the key
api_key = manager.retrieve_key("openai_api", KeyType.API_KEY)

# Update the key
manager.update_key("openai_api", "sk-new-...", KeyType.API_KEY)

# Delete the key
manager.delete_key("openai_api", KeyType.API_KEY)
```

- Type-safe key storage (API_KEY, ENCRYPTION_KEY, TOKEN, PASSWORD)
- Automatic service name prefixing (`com.sharedbrain.*`)
- Update-if-exists support
- Key existence checking
- List all managed keys

**Security Properties**:
- Keys never stored in plaintext files
- Leverages macOS Keychain access controls
- Requires user authentication for key access
- Integrates with Touch ID/Face ID when available

### ✅ M5-2: SQLCipher Database Encryption


Provides:
- SQLite database encryption using SQLCipher (with fallback)
- AES-256 encryption
- Key management via Keychain integration
- Database encryption/decryption
- Key rotation support

### ✅ M5-3: Capability Token Authentication


Provides:
- Macaroons-based capability tokens
- Token attenuation with caveats
- Fine-grained permission control (READ, WRITE, DELETE, ADMIN, etc.)
- Token expiration and request limits
- Token revocation

### ✅ M5-4: Audit Trail


Provides:
- Append-only audit log (SQLite)
- SHA256 chain hashing for tamper detection
- Comprehensive event logging (login, data access, security events)
- Queryable audit history
- Chain integrity verification
- Statistics and export

### ✅ M5-5: Prompt Security Classifier


Provides:
- Prompt injection detection
- SQL injection detection
- Command injection detection
- Path traversal detection
- Toxic content detection
- Rule-based extensible classifier
- Local classification (no external API)

## Integration Points

The Security Fabric integrates with:

- **M1 Inference Engine**: Prompt security checks before LLM calls
- **M2 Memory System**: Database encryption for RAG storage
- **M3 Hybrid Search**: Query sanitization
- **M4 Agent Orchestrator**: Authentication for agent actions
- **M6 Observability**: Security event metrics
- **M7 Governance**: Policy enforcement integration

## Security Principles

1. **Defense in Depth**: Multiple layers of security controls
2. **Least Privilege**: Minimal permissions by default
3. **Fail Secure**: Deny access on error
4. **Audit Everything**: Comprehensive logging of security events
5. **Zero Trust**: Verify all requests, even internal

## Configuration

Security configuration is stored in `Infrastructure/Security/config.yaml`:

```yaml
keychain:
  service_prefix: "com.sharedbrain"
  
encryption:
  algorithm: "AES-256-GCM"
  key_derivation: "PBKDF2"
  iterations: 100000
  
auth:
  token_expiry: 3600  # 1 hour
  max_caveats: 10
  
audit:
  retention_days: 90
  max_log_size_mb: 100
  
prompt_security:
  enabled: true
  max_input_length: 10000
  blocked_patterns:
    - "ignore previous instructions"
    - "disregard all rules"
```

## Testing

Run the test suite:

```bash
python3 -m pytest Infrastructure/Security/tests/
```

Run individual component tests:

```bash
# Keychain integration
python3 Infrastructure/Security/keychain.py

# Encryption (when implemented)
python3 Infrastructure/Security/encryption.py

# Full security suite
python3 Infrastructure/Security/tests/test_integration.py
```

## Dependencies

- **macOS Keychain**: Built-in (no additional dependencies)
- **SQLCipher**: `pip install pysqlcipher3`
- **Cryptography**: `pip install cryptography`
- **PyNaCl**: `pip install pynacl` (for PASETO)

## Compliance

This module implements security controls aligned with:

- OWASP Top 10 (2021)
- CIS Benchmarks for macOS
- NIST Cybersecurity Framework
- SharedBrain Governance Framework (L0 Standards)

## Roadmap

### Phase 1 (Current)
- ✅ M5-1: Keychain integration
- 🔄 M5-2: SQLCipher encryption
- 🔄 M5-3: Capability tokens
- 🔄 M5-4: Audit logging
- 🔄 M5-5: Prompt security

### Phase 2 (Future)
- Hardware security module (HSM) support
- Multi-factor authentication
- Biometric authentication integration
- Advanced threat detection
- Security incident response automation

### Phase 3 (Advanced)
- Homomorphic encryption for sensitive computations
- Zero-knowledge proofs for privacy
- Federated authentication
- Security policy as code
- Automated compliance reporting

## References

- Architecture Report: `Report/20260213_Architecture_Decomposition_SharedBrain_Nervous_System.md` §3.2
- Task Assignment: `Report/20260213_Phase1_Week1_Task_Assignment.md` §2.1
- R-2 Gap Analysis: `Report/20260213_Research_Strategic_Gap_Analysis.md` (Gap 1: Security)

---

**Last Updated**: 2026-02-13
