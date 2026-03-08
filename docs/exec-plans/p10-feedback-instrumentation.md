---
Type: Document
Status: ACTIVE
Layer: L3
Authority: bos_daemon/metrics.py
Owner: '@Prime'
Created: 2026-06-10
Version: 1.0.0
Phase: 10
Summary: >
  User feedback loops and telemetry instrumentation plan for B-OS P10.
  Wires existing Prometheus metrics, SQLite log, evolution_metrics, and
  a new ./bos feedback command into a closed product feedback loop.
Tags:
  - telemetry
  - feedback-loops
  - instrumentation
  - metrics
---

# B-OS P10 — User Feedback Loops & Instrumentation Plan

> **Compatible with**: `bos_daemon/metrics.py`, `bin/ops/bos_monitor.py`,
> `organs/D_Governance/organs/evolution_metrics.py`, `data/db/core/`
>
> **Design constraint**: No external services, no user PII, no network egress.
> All signals captured on-node in Prometheus format and SQLite.

---

## 1. Instrumentation Architecture

B-OS already ships three telemetry layers. P10 connects them into one loop:

```
Layer 1 — Emission (what happened)
  bos_daemon/metrics.py          Prometheus counters/gauges (in-memory)
  bin/bos_cli/status.py          CLI invocation counters
  demos/*.py                     Demo execution signals

          ↓ every 30s (bos_monitor.py)

Layer 2 — Persistence (what we remember)
  data/db/core/metrics.db        SQLite rolling 30-day log
  data/feedback/YYYY-MM-DD.jsonl Qualitative feedback entries

          ↓ weekly (./bos committee evolution-report)

Layer 3 — Signal (what we learn)
  organs/D_Governance/organs/evolution_metrics.py
  organs/D_Governance/organs/retrospective.py
  conductor/tracks/<week>/       Human-readable pulse notes
```

---

## 2. New Metrics for P10 (6 additions)

Add these to `_METRIC_META` in `bos_daemon/metrics.py`:

```python
_METRIC_META: dict[str, tuple[str, str]] = {
    # ... existing metrics ...

    # P10 additions
    "bos_activation_step_total": (
        "counter",
        "Activation funnel steps completed — labels: step={boot,doctor,quickstart,dashboard,first_task}",
    ),
    "bos_first_task_latency_seconds": (
        "gauge",
        "Wall-clock seconds from daemon start to first task DONE",
    ),
    "bos_demo_run_total": (
        "counter",
        "Demo bundle executions — labels: bundle={01-quickstart,...,14-education-solutions}",
    ),
    "bos_cli_command_total": (
        "counter",
        "CLI command invocations — labels: command={status,task,committee,...}, outcome={ok,error}",
    ),
    "bos_feedback_score": (
        "gauge",
        "Rolling average user feedback score (1-5) from ./bos feedback entries",
    ),
    "bos_wow_event_total": (
        "counter",
        "Wow events emitted — labels: type={self_heal,energy_earn,memory_recall,genesis_trigger,federation_handshake,committee_decision}",
    ),
}
```

**Emission points** (where to call `metrics.inc(...)` or `metrics.set(...)`):

| Metric | File | Call Site | Code |
|--------|------|-----------|------|
| `bos_activation_step_total` | `bin/bos_cli/main.py` | After each activation command succeeds | `metrics.inc("bos_activation_step_total", labels={"step": "boot"})` |
| `bos_first_task_latency_seconds` | `bos_daemon/api.py` | When first task transitions to DONE | `metrics.set("bos_first_task_latency_seconds", time.time() - _daemon_start_time)` |
| `bos_demo_run_total` | `demos/RUN_ALL.sh` | Before each bundle run via Python wrapper | `metrics.inc("bos_demo_run_total", labels={"bundle": bundle_name})` |
| `bos_cli_command_total` | `bin/bos_cli/main.py` | Wrap `main()` router | `metrics.inc("bos_cli_command_total", labels={"command": cmd, "outcome": outcome})` |
| `bos_feedback_score` | `bin/bos_cli/feedback.py` | On each `./bos feedback` write | `metrics.set("bos_feedback_score", rolling_avg)` |
| `bos_wow_event_total` | Various organs | On wow event emission | `metrics.inc("bos_wow_event_total", labels={"type": "self_heal"})` |

---

## 3. Metrics Persistence (`bos_monitor.py` upgrade)

`bin/ops/bos_monitor.py` currently polls daemon health. P10 extends it to scrape
`/metrics` and write to SQLite:

```python
# bin/ops/bos_monitor.py  (P10 additions)

import sqlite3
from pathlib import Path

DB_PATH = Path("data/db/core/metrics.db")

def _ensure_schema(conn: sqlite3.Connection) -> None:
    conn.execute("""
        CREATE TABLE IF NOT EXISTS metrics_log (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            ts          INTEGER NOT NULL,
            metric_name TEXT NOT NULL,
            labels      TEXT,
            value       REAL NOT NULL
        )
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_metrics_log_ts_name
        ON metrics_log (ts, metric_name)
    """)
    conn.commit()

def scrape_and_persist(interval_seconds: int = 30) -> None:
    """Scrape /metrics and append to metrics.db every interval_seconds."""
    # Parse Prometheus text format, insert rows
    # Purge rows older than 30 days
    pass  # full impl in bos_monitor.py
```

**Schema design**:
- `ts`: Unix timestamp (INTEGER, indexed)
- `metric_name`: metric name string
- `labels`: JSON string of label key-value pairs (nullable)
- `value`: float value

**Retention**: rolling 30-day window. Rows older than `now - 30*86400` are deleted
in the same transaction as the insert.

**Query examples** (for `./bos committee evolution-report`):

```sql
-- CLI command frequency (last 7 days)
SELECT labels, SUM(value) AS calls
FROM metrics_log
WHERE metric_name = 'bos_cli_command_total'
  AND ts >= strftime('%s', 'now', '-7 days')
GROUP BY labels
ORDER BY calls DESC;

-- Activation funnel conversion (last 30 days)
SELECT
  json_extract(labels, '$.step') AS step,
  SUM(value) AS count
FROM metrics_log
WHERE metric_name = 'bos_activation_step_total'
GROUP BY step;

-- EU balance trend (hourly last 24h)
SELECT
  strftime('%Y-%m-%dT%H:00:00', ts, 'unixepoch') AS hour,
  AVG(value) AS avg_eu
FROM metrics_log
WHERE metric_name = 'bos_eu_balance'
  AND ts >= strftime('%s', 'now', '-1 day')
GROUP BY hour;
```

---

## 4. Qualitative Feedback: `./bos feedback`

### 4.1 Command Spec

```
Usage: ./bos feedback [OPTIONS]

Options:
  --score INTEGER  Satisfaction score 1-5 (1=frustrated, 5=delighted)
  --note TEXT      Free-form note (max 500 chars)
  --context TEXT   What you were doing: last-task | demo | docs | general
  --help           Show this message and exit.
```

### 4.2 Storage Format

Each entry written to `data/feedback/YYYY-MM-DD.jsonl` (one JSON object per line):

```json
{
  "ts": "2026-06-10T14:23:11Z",
  "score": 4,
  "note": "task submit was confusing — expected progress bar",
  "context": "last-task",
  "snapshot": {
    "bos_version": "5.4.1",
    "commands_last_5": ["status", "task submit", "task list", "status", "feedback"],
    "eu_balance": 9847,
    "tasks_today": 3,
    "domains_online": 9
  }
}
```

No PII. No command arguments (only command names). No file contents.

### 4.3 Feedback Aggregation

`./bos status` adds a feedback summary line:

```
Feedback: 7 entries this week | avg score: 4.1/5 | last: 2h ago
```

`./bos committee evolution-report` includes a feedback section:

```
User Feedback (last 7 days)
  Entries: 7    Avg score: 4.1/5    Min: 2    Max: 5
  Contexts: last-task (4), docs (2), demo (1)

  Recent notes:
  • "task submit was confusing — expected progress bar" [score:3]
  • "EU earn notification felt great" [score:5]
  • "governance commands still undiscoverable" [score:2]
```

---

## 5. Wow Event Instrumentation

Wow events are the highest-signal feedback data. Each organ emits them; the CLI surfaces
them. Full mapping:

### 5.1 Self-Heal Event

**Emitted by**: `organs/D-Immunity/organs/monitoring/alert_manager.py`

```python
# After auto-remediation succeeds:
get_metrics_collector().inc(
    "bos_wow_event_total",
    labels={"type": "self_heal"}
)
logger.info("⚕️ Auto-healed: %s in %s", violation_type, domain)
```

**Surfaced by**: `./bos status` → `Wow events (24h): 1 (self-heal: 1)`

### 5.2 Energy Earn Event

**Emitted by**: `organs/D-Economy/organs/reward_engine.py`

```python
# When nectar > eu_spent for a task:
if nectar_earned > eu_spent:
    get_metrics_collector().inc(
        "bos_wow_event_total",
        labels={"type": "energy_earn"}
    )
    # CLI will print: 🍯 +N EU Nectar (efficiency: X%)
```

### 5.3 Memory Recall Event

**Emitted by**: `organs/D-Memory/organs/nks/` — when a query hits prior session data

```python
get_metrics_collector().inc(
    "bos_wow_event_total",
    labels={"type": "memory_recall"}
)
```

### 5.4 Genesis Trigger Event

**Emitted by**: `organs/D-Genesis/organs/autonomous_evolver.py`

```python
get_metrics_collector().inc(
    "bos_wow_event_total",
    labels={"type": "genesis_trigger"}
)
```

### 5.5 Federation Handshake Event

**Emitted by**: `organs/D-Gateway/organs/node_identity.py` or P2P discovery code

```python
get_metrics_collector().inc(
    "bos_wow_event_total",
    labels={"type": "federation_handshake"}
)
```

### 5.6 Committee Decision Event

**Emitted by**: `organs/D_Governance/organs/committee.py`

```python
# When a committee vote reaches quorum:
get_metrics_collector().inc(
    "bos_wow_event_total",
    labels={"type": "committee_decision"}
)
```

---

## 6. Evolution Metrics Integration

`organs/D_Governance/organs/evolution_metrics.py` already models system growth.
P10 pipes metric data into it to make the loop concrete.

### 6.1 Weekly Data Flow

```
Sunday 23:59  bos_monitor.py  →  generates weekly_summary.json in data/db/core/
Monday 00:00  ./bos committee evolution-report  →  reads weekly_summary.json
                                                  →  calls evolution_metrics.py
                                                  →  prints digest
                                                  →  writes conductor/tracks/<week-N>/pulse.md
```

### 6.2 Weekly Summary Schema (`data/db/core/weekly_summary.json`)

```json
{
  "week": "2026-W23",
  "generated_at": "2026-06-08T23:59:00Z",
  "tasks": {
    "submitted": 47,
    "done": 44,
    "failed": 3,
    "success_rate": 0.936
  },
  "eu": {
    "consumed": 2847,
    "nectar_earned": 312,
    "balance_delta": -2535,
    "efficiency": 0.11
  },
  "cli": {
    "commands_total": 203,
    "top_commands": [
      {"command": "task submit", "count": 89},
      {"command": "status", "count": 67},
      {"command": "dashboard", "count": 32}
    ],
    "least_used": [
      {"command": "federation", "count": 2},
      {"command": "possess", "count": 1}
    ]
  },
  "demos": {
    "bundles_run": 8,
    "pass_rate": 1.0
  },
  "feedback": {
    "entries": 7,
    "avg_score": 4.1,
    "score_distribution": {"1": 0, "2": 1, "3": 1, "4": 3, "5": 2}
  },
  "wow_events": {
    "total": 3,
    "by_type": {
      "energy_earn": 2,
      "self_heal": 1
    }
  },
  "domains": {
    "online": 9,
    "total": 9,
    "warnings": ["D-Monitoring degraded"]
  }
}
```

---

## 7. Activation Funnel Measurement

The activation funnel is the primary product health signal. Measure it:

```
Step            Metric label          Expected conversion
─────────────────────────────────────────────────────────
Clone           (not measured)        100%
Install         boot                  90%  (some fail pip install)
./bos boot      boot → doctor         85%
./bos doctor    doctor → quickstart   80%
./bos quickstart quickstart → first   75%
First DONE task first_task → dashboard 70%
./bos dashboard  dashboard            50%
```

Query to get current funnel in SQLite:

```sql
WITH funnel AS (
  SELECT
    json_extract(labels, '$.step') AS step,
    SUM(value) AS count
  FROM metrics_log
  WHERE metric_name = 'bos_activation_step_total'
    AND ts >= strftime('%s', 'now', '-30 days')
  GROUP BY step
)
SELECT step, count,
  ROUND(100.0 * count / (SELECT MAX(count) FROM funnel), 1) AS pct_of_top
FROM funnel
ORDER BY count DESC;
```

---

## 8. Monitoring Dashboard Integration

`./bos dashboard` (TUI) gains a "Feedback" panel in P10:

```
┌─── B-OS Live Dashboard ─────────────────────────────────────────────────┐
│ SYSTEM  v5.4.1 Epoch Beta · 9/9 domains · 🟢 OK                       │
│ EU      Balance: 9,847 · Burn: 42/hr · Nectar: +12 last task           │
│ TASKS   Running: 2 · Queue: 0 · Done today: 7 · Failed: 0              │
│ WOW     Events (24h): 3 · energy_earn: 2 · self_heal: 1                │
│ FEEDBACK Score: 4.1/5 (7 entries) · Last: 2h ago                       │
└─────────────────────────────────────────────────────────────────────────┘
```

The Feedback panel reads from `data/feedback/` directly (no daemon call needed).

---

## 9. Privacy & Data Governance

- All data stored in `data/` (already in `.gitignore` for sensitive content)
- `data/feedback/` should be added to `.gitignore`
- `data/db/core/metrics.db` is local-only, no sync
- No metric label contains user input text (only command names, bundle names, event types)
- `./bos feedback --note` text is stored locally only
- Running `./bos feedback --purge` deletes all feedback files (user control)

Add to `.gitignore`:
```
data/feedback/
data/db/core/metrics.db
data/db/core/weekly_summary.json
```

---

## 10. Implementation Checklist

| Item | File | Complexity | Week |
|------|------|-----------|------|
| Add 6 metrics to `_METRIC_META` | `bos_daemon/metrics.py` | S (4 lines) | W1 |
| Emit `bos_activation_step_total` | `bin/bos_cli/main.py` | S | W1 |
| Emit `bos_cli_command_total` | `bin/bos_cli/main.py` | S | W1 |
| `./bos feedback` command | `bin/bos_cli/feedback.py` (new) | M | W2 |
| `bos_monitor.py` SQLite persist | `bin/ops/bos_monitor.py` | M | W2 |
| Weekly summary generator | `bin/ops/bos_monitor.py` | M | W2 |
| `./bos committee evolution-report` | `bin/bos_cli/committee.py` | M | W3 |
| Wow event emission in organs | Various (6 files) | S each | W2-W3 |
| Dashboard feedback panel | `bin/bos_cli/status.py` | S | W3 |
| `.gitignore` update | `.gitignore` | XS | W1 |

---

*Cross-reference: `p10-product-ops-plan.md` Part 3 for context.*
*Cross-reference: `p10-release-cadence.md` for when metrics are reviewed in committee.*
