---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# Security Best Practices

Comprehensive security guidelines for SharedBrain B-OS.

## Overview

Security is built into B-OS architecture. This guide covers:

- Deployment security
- Access control
- Data protection
- Audit and compliance
- Incident response

## Deployment Security

### Network Security

#### 1. Firewall Configuration

```bash
# Allow only necessary ports
sudo ufw allow 22/tcp      # SSH
sudo ufw allow 80/tcp      # HTTP
sudo ufw allow 443/tcp     # HTTPS
sudo ufw allow 7420/tcp    # B-OS API (restricted)
sudo ufw enable
```

#### 2. TLS/SSL Configuration

```yaml
# config/security.yaml
security:
  tls:
    enabled: true
    cert_file: /etc/ssl/certs/bos.crt
    key_file: /etc/ssl/private/bos.key
    min_version: "1.3"  # TLS 1.3 only
```

Generate certificates:
```bash
# Let's Encrypt
certbot certonly --standalone -d your-domain.com

# Or self-signed for testing
openssl req -x509 -newkey rsa:4096 -keyout key.pem -out cert.pem -days 365
```

### Container Security

```dockerfile
# Dockerfile best practices
FROM python:3.13-slim

# Run as non-root user
RUN useradd -m -u 1000 bos
USER bos

# Don't run as root
WORKDIR /app
COPY --chown=bos:bos . .

# Security updates
RUN apt-get update && apt-get upgrade -y

# Minimal attack surface
RUN rm -rf /var/lib/apt/lists/*
```

## Access Control

### Role-Based Access Control (RBAC)

```yaml
# config/roles.yaml
roles:
  admin:
    permissions:
      - "*:*"  # Full access
    
  developer:
    permissions:
      - "D-Execution:*"
      - "D-Memory:read"
      - "D-Memory:write"
    denied:
      - "D-Governance:*"
    
  readonly:
    permissions:
      - "*:read"
```

Assign roles:
```bash
./bin/bos role assign @alice developer
./bin/bos role assign @bob readonly
```

### API Key Management

```bash
# Generate API key
./bin/bos key create --name "production-api" --role developer

# Set expiration
./bin/bos key create --name "temp-key" --expires 24h

# Revoke key
./bin/bos key revoke <key-id>

# Rotate keys
./bin/bos key rotate <key-id>
```

### Multi-Factor Authentication

```yaml
# config/security.yaml
security:
  mfa:
    enabled: true
    methods:
      - totp  # Time-based OTP
      - webauthn  # Hardware keys
    required_for:
      - admin
      - production
```

## Data Protection

### Encryption at Rest

```yaml
# config/security.yaml
security:
  encryption:
    at_rest:
      enabled: true
      algorithm: AES-256-GCM
      key_management: vault
```

### Encryption in Transit

```python
# Always use HTTPS
import httpx

async with httpx.AsyncClient(
    base_url="https://api.bos.local",
    verify=True  # Verify certificates
) as client:
    pass
```

### Secrets Management

```bash
# Store secrets in vault
./bin/bos secret store db.password "<secure-password>"
./bin/bos secret store api.key "<api-key>"

# Use in configuration
./bin/bos config set database.password "${secrets.db.password}"
```

### Data Classification

| Level | Handling | Example |
|-------|----------|---------|
| Public | No restriction | Documentation |
| Internal | Authenticated access | Metrics |
| Confidential | Role-based access | User data |
| Secret | Vault + MFA | API keys, passwords |

## Audit and Compliance

### Audit Logging

```yaml
# config/audit.yaml
audit:
  enabled: true
  events:
    - authentication
    - authorization
    - data_access
    - configuration_change
  retention: 90d
  destination:
    - file: /var/log/bos/audit.log
    - syslog: audit.bos.local
```

### Compliance Reporting

```bash
# Generate compliance report
./bin/bos audit report --period 30d --format pdf

# Check policy compliance
./bin/bos audit check --policy soc2
```

### Immutable Audit Logs

```bash
# Forward to SIEM
cat /var/log/bos/audit.log | fluentd

# Or use built-in forwarding
./bin/bos audit forward --target https://siem.company.com
```

## Vulnerability Management

### Dependency Scanning

```bash
# Python dependencies
pip install safety
safety check -r requirements.txt

# Container scanning
trivy image sharedbrain/bos:latest

# SAST (Static Analysis)
bandit -r organs/
```

### Security Updates

```bash
# Check for updates
./bin/bos security check-updates

# Apply security patches
./bin/bos security update --type security
```

### Penetration Testing

```bash
# Built-in security scan
./bin/bos security scan --level standard

# Advanced scan
./bin/bos security scan --level comprehensive
```

## Incident Response

### Security Incident Playbook

#### 1. Detection

```bash
# Check for suspicious activity
./bin/bos security incidents --status open

# Monitor failed auth
./bin/bos logs --filter "auth.failure" --tail 100
```

#### 2. Containment

```bash
# Disable compromised account
./bin/bos user disable @compromised_user

# Revoke all sessions
./bin/bos session revoke-all @compromised_user

# Enable emergency mode
./bin/bos security emergency-mode enable
```

#### 3. Investigation

```bash
# Export audit logs
./bin/bos audit export --user @compromised_user --period 7d

# Trace data access
./bin/bos audit trace --data-id <data-id> --period 7d
```

#### 4. Recovery

```bash
# Rotate all keys
./bin/bos key rotate-all

# Force password reset
./bin/bos user force-password-reset @compromised_user

# Disable emergency mode
./bin/bos security emergency-mode disable
```

### Incident Response Team

| Role | Responsibility | Contact |
|------|---------------|---------|
| Security Lead | Overall response | security@company.com |
| On-call Engineer | Technical response | oncall@company.com |
| Legal | Compliance | legal@company.com |
| Communications | External comms | pr@company.com |

## Secure Development

### Code Review Checklist

- [ ] No hardcoded secrets
- [ ] Input validation
- [ ] Output encoding
- [ ] Error handling (no info leak)
- [ ] Authentication checks
- [ ] Authorization checks
- [ ] Audit logging
- [ ] No SQL injection
- [ ] No XSS vulnerabilities

### Secure Coding Patterns

```python
# Good - input validation
from pydantic import BaseModel, validator

class UserInput(BaseModel):
    username: str
    
    @validator('username')
    def validate_username(cls, v):
        if not v.isalnum():
            raise ValueError('Username must be alphanumeric')
        return v

# Good - parameterized queries
result = await db.execute(
    "SELECT * FROM users WHERE id = $1",
    [user_id]  # Never use f-strings for SQL
)

# Good - secure logging
import logging
logger = logging.getLogger(__name__)

# Sanitize sensitive data
logger.info(f"User {user_id} accessed resource")  # OK
# logger.info(f"Password: {password}")  # NEVER!
```

## Compliance Frameworks

### SOC 2

```bash
# Enable SOC 2 controls
./bin/bos compliance enable soc2

# Generate evidence
./bin/bos compliance evidence --framework soc2 --period 90d
```

### GDPR

```yaml
# config/compliance.yaml
compliance:
  gdpr:
    enabled: true
    data_retention: 7y
    right_to_erasure: true
    data_portability: true
```

### HIPAA (if applicable)

```yaml
compliance:
  hipaa:
    enabled: true
    encryption_required: true
    audit_logging: true
    access_controls: strict
```

## Security Checklist

### Deployment

- [ ] TLS enabled
- [ ] Firewall configured
- [ ] Non-root user
- [ ] Secrets in vault
- [ ] Audit logging enabled
- [ ] Monitoring configured

### Operations

- [ ] RBAC configured
- [ ] API keys rotated
- [ ] MFA enabled for admins
- [ ] Backup encryption
- [ ] Incident response plan
- [ ] Security contacts defined

### Development

- [ ] Dependency scanning
- [ ] SAST in CI/CD
- [ ] Code review required
- [ ] Security tests
- [ ] Documentation updated

---

*For security issues, contact: security@sharedbrain.local*

*See also: [Security Policy](../../SECURITY.md)*
