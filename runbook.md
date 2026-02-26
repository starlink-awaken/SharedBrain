---
Type: Runbook
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: 02-heaven/05-fabrication/architecture.md
Created: '2026-02-26'
Layer: L4
Maturity: 80
Constraint: REQUIRED
---

# SharedBrain Operational Runbook

> **Battle-tested procedures for operating, recovering, and maintaining SharedBrain.**
> When something breaks at 2am, start here.

---

## Table of Contents

1. [Quick Reference](#1-quick-reference)
2. [Environment Setup](#2-environment-setup)
3. [Database Reference](#3-database-reference)
4. [Common Incident Procedures](#4-common-incident-procedures)
5. [Database Backup & Recovery](#5-database-backup--recovery)
6. [Rollback Procedures](#6-rollback-procedures)
7. [Security Procedures](#7-security-procedures)
8. [Monitoring & Observability](#8-monitoring--observability)
9. [Pre-commit Gate Reference](#9-pre-commit-gate-reference)
10. [Architecture Reference](#10-architecture-reference)

---

## 1. Quick Reference

The most important commands. Start here.

```bash
./brain check       # Run governance check
./brain status      # System status + GovernanceRegistry stats
./brain dashboard   # Full dashboard
./brain health      # Health check
```

| Command | When to Use |
|---|---|
| `./brain check` | After any structural change; CI equivalent locally |
| `./brain status` | First command when diagnosing an unknown problem |
| `./brain dashboard` | Full situational awareness — all pillars at once |
| `./brain health` | Lightweight liveness probe; safe to run frequently |

---

## 2. Environment Setup

### Prerequisites

| Requirement | Version | Config File |
|---|---|---|
| Python | 3.10 | `.python-version` |
| Node.js | 18 | `.nvmrc` |
| pnpm | latest | `pnpm-workspace.yaml` |

### Install Dependencies

```bash
# Python runtime deps
pip install -r requirements.txt

# Python dev/test deps
pip install -r requirements-dev.txt

# Node deps
pnpm install
```

### Configure Environment

```bash
# Copy the example and fill in required values
cp .env.example .env
```

Open `.env` and set at minimum:

- `SOVEREIGN_KEY` — required for system identity and signing
- `OPENAI_API_KEY` / `ANTHROPIC_API_KEY` — if using LLM integrations

> **NEVER commit `.env` to git.** It is in `.gitignore`. If you accidentally stage it, run `git rm --cached .env` immediately.

---

## 3. Database Reference

SharedBrain uses SQLite throughout. All databases are file-based; no server required.

### Primary Databases

| Database | Location | Purpose | Key Tables |
|---|---|---|---|
| `HIVE_CORE.db` | repo root | Core system events, audit trail, governance runs | `audit_events`, `violations`, `governance_runs`, `events`, `ledger` |
| `hive_memory.db` | repo root | Memory persistence (primary) | varies |
| `l0_audit.db` | repo root | L0 (02-heaven) audit trail | varies |

### Extended Storage

| Path | Purpose |
|---|---|
| `07-memory/04-sqlite/` | Neural bus, system state, task pool, consensus, hive nodes |
| `07-memory/02-state/` | Energy ledger, event log, omniscient chain |
| `07-memory/11-backups/` | SQLite snapshots — **intentional versioned backups, do not delete** |

### ⚠️ CRITICAL: WAL Files

**Never commit `*.db-shm`, `*.db-wal`, or `*.db-journal` files.** These are SQLite write-ahead log artifacts — they are in `.gitignore` and must stay there. If they appear in `git status`, something went wrong.

```bash
# Verify they are excluded
git check-ignore -v *.db-wal *.db-shm *.db-journal
```

---

## 4. Common Incident Procedures

### 4.1 Governance Check Failing

Governance failures block CI and pre-commit. Diagnose and fix systematically.

```bash
# Full diagnosis — see all violations
python3 10-support/01-scripts/governance_check.py

# Auto-fix what can be fixed automatically
python3 10-support/01-scripts/governance_check.py --fix

# Check a specific file only
python3 10-support/01-scripts/governance_check.py --path <file>
```

**Triage flow:**
1. Run without `--fix` first to understand the scope
2. Apply `--fix` for mechanical issues (missing frontmatter fields, formatting)
3. Manual intervention required for: missing Authority references, layer violations, broken cross-references

---

### 4.2 WAL File Stuck (Database Locked)

Symptoms: `database is locked`, large `*.db-wal` files, stale `-shm` artifacts.

```bash
# Checkpoint specific critical databases
python3 -c "
import sqlite3
for db in ['HIVE_CORE.db', 'hive_memory.db', 'l0_audit.db']:
    try:
        con = sqlite3.connect(db)
        con.execute('PRAGMA wal_checkpoint(TRUNCATE)')
        con.close()
        print(f'✓ {db} checkpointed')
    except Exception as e:
        print(f'✗ {db}: {e}')
"

# OR: checkpoint everything at once (preferred)
python3 10-support/01-scripts/wal_checkpoint.py
```

**Checkpoint modes:**

| Mode | Behavior | When to Use |
|---|---|---|
| `PASSIVE` | Non-blocking, best-effort | Default; safe anytime |
| `FULL` | Waits for readers to finish | Before backup |
| `RESTART` | FULL + resets WAL header | When WAL is large |
| `TRUNCATE` | RESTART + truncates WAL file | Recovering disk space |

If checkpointing fails with "database is locked," find the locking process:

```bash
lsof | grep "HIVE_CORE.db"   # macOS/Linux
# Kill the offending PID if it's a stale process
```

---

### 4.3 CI Pipeline Failing

Check the specific failure category in GitHub Actions output, then apply the targeted fix.

**Ruff lint failure:**
```bash
ruff check . --fix   # auto-fix safe issues
ruff check .         # verify clean
```

**Test failure:**
```bash
# Standard test run (excludes integration tests requiring external services)
pytest tests/ -v \
  --ignore=tests/test_siliconflow_integration.py \
  --ignore=tests/test_nvidia_integration.py \
  --ignore=tests/test_ollama_integration.py

# Run a single failing test with full output
pytest tests/<test_file>.py::test_name -v -s
```

**Governance failure:**
```bash
python3 10-support/01-scripts/governance_check.py --fix
python3 10-support/01-scripts/governance_check.py   # verify clean
```

**Dependency vulnerability:**
See [Section 4.4](#44-dependency-vulnerabilities-found).

---

### 4.4 Dependency Vulnerabilities Found

```bash
# Python: audit requirements
pip-audit -r requirements.txt

# JavaScript: audit node packages
pnpm audit

# Fix JS vulnerability (update to patched version)
pnpm update <package>@<patched-version>
pnpm install
pnpm audit   # verify resolved
```

For Python vulnerabilities, update `requirements.txt` with the patched version, then re-audit.

---

### 4.5 Git Lock File Error

Symptom: `fatal: Unable to create '.git/index.lock': File exists`

Cause: A previous git operation was interrupted (crash, force-kill, etc.).

```bash
# Safe to remove if no git operation is currently running
rm -f .git/index.lock
git status   # verify clean state
```

> Do not remove `.git/index.lock` if another git process is actively running — verify with `ps aux | grep git` first.

---

## 5. Database Backup & Recovery

### Manual Backup

```bash
python3 10-support/01-scripts/auto_backup.py
```

### WAL Checkpoint Before Backup (Best Practice)

Always checkpoint WAL files before a backup to ensure a consistent snapshot:

```bash
python3 10-support/01-scripts/wal_checkpoint.py --mode FULL
```

Or manually for fine-grained control:

```bash
python3 -c "
import sqlite3, glob
for db in glob.glob('**/*.db', recursive=True):
    if not any(x in db for x in ['node_modules', '.runtime', '11-backups', '09-audit']):
        try:
            con = sqlite3.connect(db)
            con.execute('PRAGMA wal_checkpoint(PASSIVE)')
            con.close()
        except: pass
print('Checkpoint complete')
"
```

### Recovery from Snapshot

```bash
# List available backups
python3 10-support/01-scripts/restore_backup.py --list

# Dry run first — always
python3 10-support/01-scripts/restore_backup.py --backup <file> --dry-run

# Restore (only after dry run confirms correct target)
python3 10-support/01-scripts/restore_backup.py --backup <file>
```

> Backups are stored in `07-memory/11-backups/`. These are **intentional** — do not prune them without reviewing the retention policy.

---

## 6. Rollback Procedures

### Rollback Last Commit

```bash
git revert HEAD --no-commit
git commit -m "revert: rollback <description>"
```

### Rollback to Specific Commit

```bash
# Find the target commit
git log --oneline -10

# Revert the range (non-destructive)
git revert <hash>..HEAD --no-commit
git commit -m "revert: rollback to <hash>"
```

### ⛔ NEVER use `git reset --hard` on `main`

`git reset --hard` rewrites history — this breaks other contributors and any CI reference to those commits. **Always use `git revert`**, which creates a new commit preserving the audit trail.

| ✅ Safe | ⛔ Dangerous |
|---|---|
| `git revert HEAD` | `git reset --hard HEAD~1` |
| `git revert <hash>..HEAD` | `git push --force` on main |

---

## 7. Security Procedures

### Full Security Scan

```bash
# Python vulnerability audit
pip-audit -r requirements.txt

# JavaScript vulnerability audit
pnpm audit

# Static code analysis for security issues
bandit -r 08-infrastructure/02-systems/ -ll
```

### Update Vulnerable JavaScript Package

```bash
pnpm update <package>@<version> --filter <workspace>
pnpm install
pnpm audit     # verify resolved
```

### Rotate a Compromised Key

1. Immediately revoke the compromised key at the provider
2. Generate a new key
3. Update `.env` locally (never in git)
4. Update the secret in GitHub Actions (Settings → Secrets → Actions)
5. Run `./brain health` to confirm system comes up clean
6. Add an entry to `HIVE_CORE.db` `audit_events` table documenting the rotation

---

## 8. Monitoring & Observability

### Check Governance Run History

```bash
python3 -c "
import sqlite3
con = sqlite3.connect('HIVE_CORE.db')
rows = con.execute(
    'SELECT run_at, violations_found, violations_fixed, duration_ms '
    'FROM governance_runs ORDER BY run_at DESC LIMIT 10'
).fetchall()
for r in rows:
    print(r)
con.close()
"
```

### System Status (includes GovernanceRegistry last run)

```bash
./brain status
```

### Check Audit Trail

```bash
python3 -c "
import sqlite3
con = sqlite3.connect('HIVE_CORE.db')
rows = con.execute(
    'SELECT timestamp, event_type, actor, summary '
    'FROM audit_events ORDER BY timestamp DESC LIMIT 20'
).fetchall()
for r in rows:
    print(r)
con.close()
"
```

### Check Active Violations

```bash
python3 -c "
import sqlite3
con = sqlite3.connect('HIVE_CORE.db')
rows = con.execute(
    'SELECT file_path, violation_type, severity, detected_at '
    'FROM violations WHERE resolved_at IS NULL '
    'ORDER BY severity DESC, detected_at DESC'
).fetchall()
print(f'{len(rows)} unresolved violations')
for r in rows:
    print(r)
con.close()
"
```

---

## 9. Pre-commit Gate Reference

The pre-commit hook (`.git/hooks/pre-commit`) enforces three sequential gates on every commit:

| Gate | Tool | What It Checks |
|---|---|---|
| 1 | `ruff` | Lint — fast, style and correctness |
| 2 | `governance_check.py` | Structural integrity — frontmatter, Authority, layer compliance |
| 3 | `resonance_engine.py` | System-wide impact analysis — cross-pillar ripple effects |

### Bypass (Emergency Hotfixes Only)

```bash
git commit --no-verify -m "emergency: <reason>"
```

> **⚠️ Mandatory follow-up** after any `--no-verify` commit:
> ```bash
> python3 10-support/01-scripts/governance_check.py --fix
> ```
> Open a follow-up issue documenting the bypass reason and remediation steps.

---

## 10. Architecture Reference

### Layer Stack

```
L-2: 00-origin      — Genesis declarations (immutable)
L-1: 01-philosophy  — Meta-model
L0:  02-heaven      — Universal laws (MUST NOT violate)
L1:  03-vision      — Strategy
L2:  04-governance  — Standards, RFCs
L3:  05-actors      — Roles; 06-context — Active work
L4:  07-memory      — Persistence; 08-infrastructure — Systems
     09-output      — Reports; 10-support — Scripts/tools
```

### Authority Hierarchy

```
L0 (02-heaven) > L1 (03-vision) > L2 (04-governance) > L3 (05-actors / 06-context) > L4
```

Higher layers cannot be overridden by lower layers. If L4 implementation conflicts with L0 law, the implementation is wrong — not the law.

### Key Components

| Component | Location | Role |
|---|---|---|
| Brain CLI | `./brain` | Shell dispatcher — entry point for all operational commands |
| Conductor | `./conductor` | Orchestration engine |
| GovernanceRegistry | `10-support/01-scripts/` | Writes to `HIVE_CORE.db governance_runs` table |
| CI/CD | `.github/workflows/ci.yml` | GitHub Actions pipeline |
| Pre-commit | `.git/hooks/pre-commit` | Local 3-gate enforcement |

---

*This runbook reflects system state as of v1.0.0. Keep it updated when procedures change — a stale runbook is worse than no runbook.*
