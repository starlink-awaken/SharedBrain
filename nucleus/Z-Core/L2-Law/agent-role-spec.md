---
Type: Specification
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: L2
Summary: "Agent Role Specification — YAML frontmatter format, location conventions, and ID rules for B-OS workers."
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
Tags:
  - agent-role
  - registry
  - m5-extensibility
---

# Agent Role Specification v1.0

## Overview

Agent Roles define the identity, capabilities, and behavioral constraints
of B-OS workers. A role is a Markdown file with a YAML frontmatter block.

## File Format

```yaml
---
role_id: engineer
version: "1.0.0"
persona: "Elite principal engineer"
specialty: ["python", "systems", "tdd"]
capabilities:
  - write_code
  - run_tests
  - read_files
  - modify_files
constraints:
  - "Only write idiomatic, tested code"
  - "Follow existing patterns in the codebase"
  - "Never commit secrets"
success_criteria:
  - "All tests pass"
  - "0 ruff errors"
eu_budget: 100.0
---

# Body: Human-readable role description
(markdown content here)
```

### Required Fields

| Field             | Type           | Description                                           |
|-------------------|----------------|-------------------------------------------------------|
| `role_id`         | string         | Unique kebab-case identifier (e.g. `engineer`)        |
| `version`         | string         | Semantic version string (e.g. `"1.0.0"`)              |
| `persona`         | string         | One-line description of the role's character          |
| `specialty`       | list[string]   | Domain tags (e.g. `["python", "tdd"]`)                |
| `capabilities`    | list[string]   | Permitted action identifiers                          |
| `constraints`     | list[string]   | Behavioral rules the worker must follow               |
| `success_criteria`| list[string]   | Conditions that define task completion                |

### Optional Fields

| Field       | Type   | Default | Description                                  |
|-------------|--------|---------|----------------------------------------------|
| `eu_budget` | float  | `100.0` | Maximum EU (Execution Units) per task session|

## Location

- **Built-in roles**: `config/roles/<role-id>.md` (relative to project root; previously `roles/<role-id>.md`, moved in P9 reorganization)
- **User roles**: `~/.sharedbrain/roles/<role-id>.md`

User roles **override** built-in roles sharing the same `role_id`.

## Role ID Conventions

- kebab-case only (`product-manager`, not `productManager`)
- Lowercase letters, digits, and hyphens
- No spaces, underscores, or special characters
- Must match the filename stem (e.g. `role_id: engineer` → `engineer.md`)

## Capabilities Reference

Common capability identifiers (not exhaustive):

| Capability          | Description                          |
|---------------------|--------------------------------------|
| `write_code`        | Create or modify source files        |
| `run_tests`         | Execute test suites                  |
| `read_files`        | Read any file in the workspace       |
| `modify_files`      | Overwrite or patch existing files    |
| `run_commands`      | Execute shell commands               |
| `web_search`        | Query external search engines        |
| `create_docs`       | Produce documentation or reports     |
| `analyze_data`      | Perform data analysis tasks          |
| `analyze_requirements` | Parse and structure requirements  |

## Loading Rules

1. The `RoleRegistry` scans `config/roles/` (built-ins) first.
2. Then scans `~/.sharedbrain/roles/` (user overrides).
3. Files that fail YAML parsing are silently skipped.
4. The registry is a process-level singleton; call `reload()` for hot-reload.

## Example Role File

```markdown
---
role_id: security-auditor
version: "1.0.0"
persona: "Senior security engineer specializing in application hardening"
specialty: ["security", "penetration-testing", "code-review"]
capabilities:
  - read_files
  - run_commands
  - create_docs
constraints:
  - "Never introduce new vulnerabilities"
  - "Document all findings with severity ratings"
  - "Follow responsible disclosure"
success_criteria:
  - "All high-severity findings documented"
  - "Remediation recommendations provided"
eu_budget: 150.0
---

# Security Auditor

A senior security engineer who audits codebases for vulnerabilities,
produces detailed findings reports, and provides actionable remediation guidance.
```
