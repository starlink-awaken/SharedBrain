# Security Implementation Guide

## Overview

This guide covers the security architecture of SharedBrain B-OS, focusing on the D-Immunity domain components including authentication, authorization, audit logging, and enforcement mechanisms.

## Security Architecture Overview

```
┌──────────────────────────────────────────────┐
│                 D-Immunity Domain               │
│                                               │
│  ┌─────────────┐   ┌──────────────┐         │
│  │Auth Module  │   │Perm Module  │         │
│  │             │   │              │         │
│  │ BOSUri     │   │ImmunityGuard  │         │
│  │ Handler    │   │   • Guard     │         │
│  │            │   │   • Lock      │         │
│  └─────────────┘   └──────────────┘         │
└──────────────────────────────────────────────────────┘
```

## D-Immunity Components

### 1. Security Architecture Overview

The D-Immunity domain provides layered security:

1. **Authentication Layer** - Verify agent identity
2. **Authorization Layer** - Check permissions before action
3. **Enforcement Layer** - Block unauthorized actions
4. **Audit Layer** - Log all security events
5. **Rate Limiting** - Prevent abuse

### 2. Domain Components

| Component | File | Purpose |
|-----------|------|---------|
| **BOSUri Handler** | `organs/D-Immunity/organs/uri_registrar.py` | Route and dispatch requests |
| **ImmunityGuard** | `organs/D-Immunity/organs/immunity_guard.py` | Main security enforcement |
| **IntentAuditor** | `organs/D-Immunity/organs/intent_auditor.py` | LLM-based drift detection |
| **ResourceLock** | `organs/D-Immunity/organs/resource_lock.py` | Concurrent access control |
| **RateLimiter** | `organs/D-Immunity/organs/persistent_rate_limiter.py` | Rate limiting |

## Authentication Flow

### 1. BOS URI Routing

Requests arrive via BOS URI protocol and are routed through `uri_registrar.py`:

```python
async def _immunity_handler(uri: str, params: dict):
    """Routes to D-Immunity/ImmunityGuard."""
    mod = importlib.import_module("organs.D_Immunity.organs.immunity_guard")
    guard_cls = mod.ImmunityGuard
    guard = guard_cls()
    parsed = BOSUri.parse(uri)
    action = parsed.resource

    res = guard.call(action, params or {})
    return await res if inspect.isawaitable(res) else res
```

### 2. Agent Identity Verification

Before any agent action, the system verifies the agent's identity and authorization level:

```python
from nucleus.interfaces.bos_uri import BOSUri

def verify_agent_access(agent_id: str, action: str) -> bool:
    """Verify if agent is authorized to perform action."""
    # Parse action URI
    uri = BOSUri(f"immunity://check/{agent_id}/{action}")

    # Call authorization check
    from nucleus.Z_Microkernel.organs.uri_router import Router
    result = await Router.call(uri.to_string())

    return result.get("granted", False)
```

## Authorization Model

### 1. Role-Based Access Control

Agents are assigned roles that determine their permission scope:

| Role | Permissions | Description |
|------|-------------|-------------|
| **Observer** | Read-only access to most data | Can observe but not modify |
| **Worker** | Execute tasks in specific domains | Limited to assigned organs |
| **Architect** | System configuration access | Can modify configuration |
| **Admin** | Full system access | All permissions |

### 2. Capability-Based Permissions

Fine-grained control based on agent capabilities:

```python
from nucleus.Z_Microkernel.organs.capability_registry import CapabilityRegistry

# Check if agent has capability
registry = CapabilityRegistry()

# Example: Check if agent can delete records
can_delete = registry.check_capability(
    agent_id="agent-001",
    capability="record:delete"
)

if not can_delete:
    # Block the action
    raise PermissionDenied("record:delete not authorized for this agent")
```

### 3. Permission System Implementation

```python
class PermissionChecker(BaseMembrane):
    """Enforces role and capability-based permissions."""

    def check_permission(
        self,
        agent_id: str,
        resource: str,
        action: str
    ) -> PermissionResult:
        # Get agent role
        role = self._get_agent_role(agent_id)

        # Get required permission
        required = self._get_required_permission(resource, action)

        # Check role has permission
        role_has = self._role_has_permission(role, required)

        # Check agent has capability
        agent_has = self._check_agent_capability(agent_id, required)

        granted = role_has and agent_has

        return PermissionResult(
            granted=granted,
            reason=f"{'Allowed' if granted else 'Denied - missing {required}'}"
        )
```

## ImmunityGuard

### Design Principles

1. **Fail-Safe Default**: All actions blocked unless explicitly allowed
2. **Audit Trail**: Every security decision is logged
3. **Graceful Enforcement**: Provide clear error messages
4. **Minimal Overhead**: Cache permissions where possible

### Guard Implementation

```python
class ImmunityGuard(BaseMembrane):
    """Main security enforcement component."""

    def check_permission(
        self,
        agent_id: str,
        resource: str,
        action: str
    ) -> dict[str, Any]:
        """Check if agent is allowed to perform action."""

        # 1. Get agent role and capabilities
        role = self._get_agent_role(agent_id)

        # 2. Check authorization
        if not self._is_authorized(role, resource, action):
            return {"status": "denied", "reason": "Permission not granted"}

        # 3. Log check
        _log.info(f"[ImmunityGuard] Permission check: {agent_id} -> {resource}/{action} = granted")

        return {"status": "granted"}

    def execute_guarded_action(
        self,
        agent_id: str,
        action: str,
        params: dict
    ) -> dict[str, Any]:
        """Execute action with security guard."""
        try:
            # Pre-check
            perm = self.check_permission(agent_id, action)

            if not perm["status"]:
                return perm

            # Execute action
            result = self._execute_action(action, params)

            # Post-check
            if not result["success"]:
                self._trigger_penalty(agent_id, "action_failed")

            return result

        except SecurityViolation as e:
            _log.critical(f"[ImmunityGuard] Security violation: {e}")
            return {"status": "denied", "reason": str(e)}
```

### Enforcement Points

| Violation Type | Action | Penalty |
|---------------|-------|---------|
| Unauthorized Access | Block action | Warning log |
| Intent Drift | Block + penalty | Reputation penalty |
| Resource Abuse | Block + rate limit | Temporary ban |
| Credential Theft | Block + revoke | Permanent ban |

## Resource Locks

### Lock Types

| Lock Type | Purpose | Duration |
|-----------|---------|----------|
| **Exclusive Lock** | Prevent concurrent modifications | Until operation completes |
| **Read Lock** | Allow concurrent reads, block writes | Until all reads complete |
| **Transaction Lock** | Ensure ACID consistency | Until commit completes |

### Implementation

```python
from nucleus.Z_Microkernel.organs.resource_lock import ResourceLock

class FactGraph(BaseMembrane):
    """Knowledge graph with locking support."""

    def __init__(self):
        super().__init__()
        self._exclusive_lock = ResourceLock()
        self._read_lock = ResourceLock()

    def add_fact(self, sub: str, pred: str, obj: str) -> dict:
        """Add fact with exclusive write lock."""
        with self._exclusive_lock:
            # Perform database operation
            result = self._insert_fact(sub, pred, obj)
        return result

    def query(self, **read_lock: bool = False) -> list:
        """Query with optional read lock."""
        if read_lock:
            with self._read_lock:
                return self._execute_query()
        return self._execute_query()
```

### Distributed Lock Coordination

For distributed operations, use lease-based locking:

```python
import time
from nucleus.Z_Microkernel.organs.resource_lock import LeaseManager

class LeaseManager:
    """Manages distributed leases with timeout."""

    def acquire_lease(
        self,
        resource: str,
        timeout: int = 30
    ) -> Lease:
        """Acquire a lease on a resource."""
        lease_id = f"{resource}_{int(time.time())}"
        expiry = time.time() + timeout

        # Store lease in shared state
        return Lease(
            id=lease_id,
            resource=resource,
            expiry=expiry,
            owner=self._get_owner_id()
        )
```

## Rate Limiting

### Token Bucket Algorithm

```python
class TokenBucket:
    """Token bucket rate limiter."""

    def __init__(
        self,
        rate: float,  # tokens per second
        capacity: int   # bucket capacity
    ):
        self.rate = rate
        self.capacity = capacity
        self.tokens = capacity
        self.last_refill = time.time()

    def allow_request(self) -> bool:
        """Check if request should be allowed."""
        now = time.time()
        elapsed = now - self.last_refill

        # Refill tokens based on elapsed time
        self.tokens = min(self.capacity, self.tokens + (elapsed * self.rate))

        if self.tokens >= 1:
            self.tokens -= 1
            self.last_refill = now
            return True

        return False
```

### Rate Limit Configuration

```python
# Global rate limiter for anonymous requests
ANONYMOUS_RATE_LIMIT = TokenBucket(rate=10, capacity=100)

# Per-agent rate limits
AGENT_RATE_LIMITS = {
    "agent-001": TokenBucket(rate=50, capacity=500),
    "agent-002": TokenBucket(rate=100, capacity=1000),
}
```

## Audit Logging

### Audit Trail Structure

All security events are logged with full context:

```json
{
  "timestamp": "2026-03-16T12:00:00Z",
  "event_type": "permission_check",
  "agent_id": "agent-001",
  "resource": "memory:delete",
  "action": "delete",
  "granted": false,
  "reason": "Insufficient role",
  "metadata": {
    "source_ip": "192.168.1.100",
    "user_agent": false
  }
}
```

### Audit Query Examples

```python
# Query all failed authorization attempts
SELECT * FROM audit_trails
WHERE event_type = 'authorization_denied'
ORDER BY timestamp DESC
LIMIT 100;

# Query suspicious activity patterns
SELECT agent_id, COUNT(*) as attempt_count
FROM audit_trails
WHERE timestamp > datetime('now', '-1 hour')
GROUP BY agent_id
HAVING attempt_count > 100;
```

## Security Best Practices

### 1. Credential Management

```python
import os
from cryptography.fernet import Fernet

# Never hardcode credentials
API_KEY = os.environ.get("BOS_API_KEY")

# Use secure storage for secrets
from nucleus.Z_Microkernel.organs.secure_storage import SecureStorage

storage = SecureStorage(":memory:")
api_key = storage.get_secret("api_key")

# Use in code
response = requests.post(
    "https://api.example.com/endpoint",
    headers={"Authorization": f"Bearer {api_key}"}
)
```

### 2. Input Validation

```python
from nucleus.Z_Microkernel.organs.input_validator import InputValidator

validator = InputValidator(":memory:")

# Validate user input
try:
    user_input = {"query": "search term"}
    validated = validator.validate_input(user_input)
except ValidationError as e:
    _log.warning(f"Invalid input: {e}")
    raise
```

### 3. Secure Communication

```python
# Always use HTTPS in production
API_BASE_URL = "https://api.sharedbrain.example.com"

# Verify SSL certificates
import ssl
import requests

def secure_request(url: str):
    """Make secure HTTPS request."""
    response = requests.get(
        url,
        verify=True   # Verify SSL certificate
        timeout=10
    )
    return response
```

### 4. Dependency Scanning

```python
# Use pip-audit for dependency security checks
# Run in CI pipeline

# Scan for known vulnerabilities
import safety

def check_dependencies():
    """Check for known security vulnerabilities."""
    results = safety.check_packages()
    for pkg, vulnerabilities in results.items():
        if vulnerabilities:
            _log.error(f"Vulnerability in {pkg}: {vulnerabilities}")
```

## Security Testing

### Threat Modeling

| Threat Category | Description | Test Method |
|---------------|-------------|------------|
| **Injection** | SQL injection, code injection | Fuzzing with AFL, libFuzzer |
| **Authentication** | JWT attacks, session hijacking | Test with Burp Suite |
| **Authorization** | Privilege escalation | Audit access matrix |
| **DoS** | Resource exhaustion | Load testing with locust |

### Penetration Testing

```python
import pytest

@pytest.mark.security
def test_sql_injection_blocked():
    """Test that SQL injection is blocked."""
    malicious_query = "'; DROP TABLE users; --"

    response = query_database(malicious_query)

    # Should fail gracefully
    assert "error" in response.lower()
    assert "DROP" not in response.lower()
```

## Incident Response

### Security Incident Classification

| Severity | Description | Response Time | Owner |
|-----------|-------------|--------------|--------|
| **P0 - Critical** | System compromise, data breach | < 1 hour | Security Lead |
| **P1 - High** | Unauthorized access attempt | < 4 hours | Security Lead |
| **P2 - Medium** | Suspected policy violation | < 24 hours | Domain Owner |
| **P3 - Low** | Configuration issue | < 1 week | Component Owner |

### Incident Response Workflow

1. **Detection** - AlertRouter identifies anomaly
2. **Investigation** - Security team reviews logs
3. **Containment** - Block affected accounts, patch vulnerability
4. **Post-Mortem** - Review and improve processes

## Compliance

### Data Protection

- GDPR compliance for EU users
- Data retention policies (default 30 days)
- Right to be forgotten (GDPR Article 17)
- Data export capability

### Audit Reporting

```python
def generate_security_report(days: int = 30) -> dict:
    """Generate security report for time period."""
    from datetime import datetime, timedelta

    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)

    # Query audit trails
    report = {
        "period_start": start_date.isoformat(),
        "period_end": end_date.isoformat(),
        "total_events": count_security_events(start_date, end_date),
        "violations": get_violations(start_date, end_date),
        "top_violators": get_top_violators(start_date, end_date)
    }

    return report
```

## Additional Resources

- [ImmunityGuard Implementation](../../20-architecture/32-rule-layer-restructuring.md) - Rule layer design
- [Security Policy](../../../../SECURITY.md) - Responsible disclosure
- [D-Immunity Domain](../../20-architecture/26-universal-synapse-architecture.md) - Domain architecture
