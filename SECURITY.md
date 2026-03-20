---
Type: Policy
Status: ACTIVE
Version: 1.0.0
Owner: "@Prime"
Updated: "2026-03-14"
Authority: AGENTS.md
Layer: L-1
Summary: SharedBrain B-OS vulnerability reporting and responsible disclosure policy.
---

# Security Policy

SharedBrain B-OS includes CLI, daemon, MCP, and multi-agent runtime surfaces. Security issues should be reported through a responsible disclosure process so maintainers can triage and fix them without exposing users unnecessarily.

## Supported versions

| Version | Status | Notes |
| --- | --- | --- |
| `5.5.x` (Omega) | ✅ Active | 当前版本，接收所有安全更新 |
| `5.4.x` (Beta) | ⚠️ Security-only | 仅接收关键安全补丁 |
| `< 5.4.0` | ❌ End of Life | 不再维护 |

## Responsible disclosure

Please follow responsible disclosure for suspected vulnerabilities:

1. Prefer GitHub private vulnerability reporting or a repository security advisory flow when available.
2. Do not publish exploit details, credentials, or sensitive environment data in a public issue.
3. If the repository does not expose a private reporting route, open a minimal issue requesting a private maintainer contact path without including the exploit itself.

## What to include in a report

- affected version or commit
- environment details
- reproduction steps
- observed impact
- any mitigation already identified

## What happens next

Maintainers will review the report, reproduce the issue when possible, prepare a fix or mitigation, and document the outcome in release notes or the changelog when appropriate.

## In scope

- `bos` CLI and daemon runtime behavior
- MCP server and transport surfaces
- auth, approval, governance, and routing paths
- container and deployment defaults
- credential handling and secrets exposure

