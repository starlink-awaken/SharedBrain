---
Type: Document
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Layer: L3
Authority: bos_daemon/metrics.py
Created: 2026-06-10
Phase: 10
Summary: 'User feedback loops and telemetry instrumentation plan for B-OS P10. Wires
  existing Prometheus metrics, SQLite log, evolution_metrics, and a new ./bos feedback
  command into a closed product feedback loop.

  '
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
| `bos_demo_run_total` | `docs/archive/legacy_20260428/demos/RUN_ALL.sh` | Before each bundle run via Python wrapper | `metrics.inc("bos_demo_run_total", labels={"bundle": bundle_name})` |
| `bos_cli_command_total` | `bin/bos_cli/main.py` | Wrap `main()` router | `metrics.inc("bos_cli_command_total", labels={"command": cmd, "outcome": outcome})` |
| `bos_feedback_score` | `bin/bos_cli/feedback.py` | On each `./bos feedback` write | `metrics.set("bos_feedback_score", rolling_avg)` |
| `bos_wow_event_total` | Various organs | On wow event emission | `metrics.inc("bos_wow_event_total", labels={"type": "self_heal"})` |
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
