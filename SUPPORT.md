---
Type: Guide
Status: ACTIVE
Version: 1.0.0
Owner: "@Prime"
Updated: "2026-04-28"
Authority: AGENTS.md
Layer: L-1
Summary: Support and escalation paths for users, contributors, and operators of SharedBrain B-OS.
---

# Support

If you need help with SharedBrain B-OS, use the path that matches the problem type so maintainers can triage it quickly.

## Before opening a request

- read `README.md` for the current quick-start path
- check `docs/30-user-guides/README.md` for CLI behavior
- check `docs/40-operations/README.md` for deployment, runbook, and troubleshooting guidance
- run the local verification commands if your issue is reproducible in a checkout

## Where to ask for help

### Usage questions

Open a GitHub issue or discussion describing:

- what you were trying to do
- the command or workflow you ran
- the observed output

### Bug report

Open a bug report when you can reproduce incorrect behavior. Include:

- platform and Python version
- commit SHA or release version
- reproduction steps
- expected vs actual behavior
- relevant logs or screenshots

### Security issues

Do not file public exploit details as a normal bug report. Follow `SECURITY.md`.

### Feature requests

Open a feature request with the user problem, expected workflow, and why existing commands or docs are insufficient.

## Maintainer expectations

Maintainers will prioritize issues with a clear reproduction path, current-version evidence, and enough context to reproduce safely.
