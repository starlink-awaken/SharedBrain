---
Type: Document
Status: ACTIVE
Layer: L1
Authority: nucleus/Z-Core/L1-Intent/
Owner: '@Prime'
Created: 2026-06-10
Version: 1.0.0
Phase: 10
Summary: >
  Non-enterprise product operations plan for B-OS P10 (Synaptic Consolidation) —
  covering user activation, documentation, examples, demos, release rituals, and
  committee cadence to maximize usability gains and perceived polish.
Tags:
  - product-ops
  - activation
  - usability
  - release-cadence
---

# B-OS P10 — Product Operations Plan
## Synaptic Consolidation: From Working System to Wow Experience

> **Scope**: Next iteration (P10) operational layer — product ops, activation,
> docs/demo polish, feedback loops, release rituals, and committee cadence.
> Grounded in v5.4.1 Epoch Beta and the CLI/daemon workflow as of 2026-06-10.
>
> **Not covered here**: Technical P10 implementation plan (see `Phase-10-Consolidation.md`)
> and detailed instrumentation wiring (see `p10-feedback-instrumentation.md`).

---

## Part 1 — Operational Plan: P10 Product Operations

### 1.1 The Activation Problem

At v5.4.1 the system is functionally complete at ~72/100. The gap to perceived polish is
not feature-missing — it is **time-to-wow**. A fresh clone takes >10 minutes before the
user sees anything satisfying. The activation funnel is:

```
Clone → Install → Start daemon → See status → Submit task → Get result → Feel the magic
  ✅       ✅        ⚠️ complex     ⚠️ noisy      ⚠️ opaque     ⚠️ raw        ❌ rare
```

P10 product ops targets every `⚠️` and `❌` above.

---

### 1.2 Activation Milestones

| ID | Milestone | Definition of Done | Owner |
|----|-----------|-------------------|-------|
| A1 | **Sub-5-minute boot** | `./bos boot` gets daemon running and passes `./bos doctor` in ≤5 min from clean clone | @Nyx |
| A2 | **First result in 2 min** | After boot, `./bos quickstart` returns a visible, formatted result in ≤2 min | @Nyx |
| A3 | **Demo suite green** | `demos/RUN_ALL.sh` passes all 14 scenario bundles with no manual intervention | @Omega |
| A4 | **Docs cover every CLI command** | `docs/30-user-guides/33-cli-guide.md` has a working example for every `./bos` subcommand | @Nyx |
| A5 | **One-line health signal** | `./bos status` renders a single-line "System OK / degraded / down" verdict before the full report | @Prime |

---

### 1.3 User Activation Flow

The canonical first-run experience for P10:

```
Step 0  git clone + venv + requirements/core.txt            [<2 min]
Step 1  ./bos boot                                          [<1 min]
        → starts daemon, checks ports 7420/8080
        → runs ./bos doctor (auto-fix mode)
        → prints: "🐋 B-OS v5.4.1 ready — 9 domains online"

Step 2  ./bos quickstart                                    [<2 min]
        → runs demo_01_system_boot.py silently
        → submits a "Hello, B-OS" task
        → streams the agent execution trace
        → prints energy balance delta (EU consumed/earned)

Step 3  ./bos dashboard                                     [ongoing]
        → live TUI: workers, tasks, EU balance, domain health
```

**Key activation instrument**: `./bos quickstart` command (new in P10).
See Part 2 for the demo package that backs it.

---

### 1.4 Seven Operations Tracks for P10

#### Track OPS-1 — Boot Polish

| Item | File | Action |
|------|------|--------|
| Unify startup output | `bos_daemon/main.py` | Single banner line with version + port + domain count |
| Add `./bos boot` alias | `bin/bos_cli/main.py` | Wraps daemon start + doctor in one command |
| Doctor auto-fix mode | `bin/bos_cli/doctor.py` | Add `--fix` flag: auto-remediate missing env vars |
| Daemon PID to runtime dir | `bos_daemon/main.py` | Write `data/run/bos.pid` not project root |

#### Track OPS-2 — CLI Signal Quality

| Item | Current | P10 Target |
|------|---------|-----------|
| `./bos status` header | Multi-section verbose | Single-line verdict + collapsible detail |
| Task submit feedback | Raw JSON response | Progress spinner → "Task submitted: #abc123" |
| Error messages | Stack traces | Human-readable: what failed, what to try |
| Committee output | Plain text | Table with status badges (APPROVED / PENDING / REJECTED) |

#### Track OPS-3 — Documentation Completeness

Priority gaps (from Phase-10 maturity matrix):

| Gap | Target Doc | Action |
|-----|-----------|--------|
| D-Monitoring is 12/100 | `docs/30-user-guides/34-monitoring-guide.md` | New guide: metrics endpoints, Prometheus scrape, alert config |
| D-Governance is 30/100 | `docs/30-user-guides/35-governance-guide.md` | New guide: committee lifecycle, ADR workflow, CLI commands |
| No onboarding narrative | `docs/00-overview/02-quick-start.md` | Rewrite as narrative walkthrough (not just code blocks) |
| CLI guide incomplete | `docs/30-user-guides/33-cli-guide.md` | Add missing commands: `ask`, `federation`, `swarm`, `committee` |
| No troubleshooting index | `docs/08-troubleshooting/` (new) | Top-10 errors + resolution table |

#### Track OPS-4 — Example Hardening

The `demos/` tree has 14 bundles but many are illustrative examples. P10 target:

| Bundle | Current State | P10 Action |
|--------|--------------|-----------|
| `01-quickstart` | Partially runnable | Full `./bos quickstart` integration |
| `02-core-scenarios` | Demo script | Wire to live daemon API at port 7420 |
| `05-benchmark` | Standalone | Connect to `bos_daemon/metrics.py` output |
| `06-business-scenarios` | Realistic | Add LLM-key detection + graceful no-key path |
| `08-troubleshooting` | Docs only | Convert to runnable repair scripts |

**New example target**: `demos/examples/feedback_loop_demo.py` — shows EU consumption,
task trace, NKS memory write, and committee trigger in one 50-line script.

#### Track OPS-5 — D-Monitoring Activation

D-Monitoring is currently a 12/100 shell. For P10 product ops this is the single highest
leverage item because every other track depends on being able to observe the system.

Minimum viable monitoring stack (no new external deps):

```
bos_daemon/metrics.py     →  /metrics (port 8080, already live)
                               ↓
bin/ops/bos_monitor.py    →  poll every 30s, write to data/db/core/metrics.db
                               ↓
./bos dashboard           →  read metrics.db, render TUI (already exists)
```

P10 adds two metrics that directly drive the "wow" loop:
- `bos_first_task_latency_seconds` — time from daemon start to first task result
- `bos_activation_funnel_step` — counter per step (boot / doctor / quickstart / dashboard)

These are added to `bos_daemon/metrics.py` (4 lines) and read by `./bos status`.

#### Track OPS-6 — Energy Visibility

The EU economy is B-OS's most distinctive feature and currently invisible in the default
UX. P10 surfaces it at every touchpoint:

- `./bos status` shows: `EU Balance: 9,847 (+23 last task)`
- `./bos task submit` shows: `Estimated: 12 EU | Actual: 9 EU | Nectar earned: +3 EU`
- `./bos dashboard` adds EU burn-rate sparkline (last 10 tasks)
- All demo scripts print EU delta at completion

This costs zero new code — `bos_eu_balance` and `bos_eu_spent_total` are already tracked.

#### Track OPS-7 — Constitutional Hygiene

Each P10 PR checklist (in addition to existing test/ruff/metadata gates):
- [ ] Does this change surface something new to the user? If yes, is it in the CLI guide?
- [ ] Does this change touch the EU flow? If yes, is the delta visible in status output?
- [ ] Does this change add a new metric? If yes, is it registered in `_METRIC_META` in `bos_daemon/metrics.py`?

---

## Part 2 — Doc / Example / Demo Package

### 2.1 Documentation Package (P10)

**Priority-ordered delivery sequence:**

```
Week 1  docs/00-overview/02-quick-start.md          REWRITE (narrative walkthrough)
Week 1  docs/30-user-guides/33-cli-guide.md         COMPLETE (all commands)
Week 2  docs/30-user-guides/34-monitoring-guide.md  NEW
Week 2  docs/30-user-guides/35-governance-guide.md  NEW
Week 3  docs/00-overview/TROUBLESHOOTING.md         NEW (top-10 errors)
Week 3  docs/50-reference/metrics-reference.md      NEW (all Prometheus metrics)
Week 4  docs/00-overview/01-product-overview.md     REFRESH (Epoch Gamma narrative)
```

**Template for every new guide** (enforced via `config/templates/`):
```markdown
## What this guide covers  [1 sentence]
## Prerequisites           [bullet list, include env vars needed]
## Walkthrough             [narrative, not just code blocks]
## Common errors           [table: symptom → cause → fix]
## Reference               [link to CLI guide / API docs]
```

### 2.2 Example Package (P10)

Three new example files to ship with P10:

**`demos/examples/activation_demo.py`** — The "wow in 60 seconds" demo:
```
1. Check daemon health (port 8080)
2. Submit "Hello, B-OS" task via port 7420 API
3. Poll until DONE
4. Print trace hops + EU consumed + Nectar earned
5. Query NKS for the stored result
Total: ~50 lines, zero LLM key required
```

**`demos/examples/feedback_loop_demo.py`** — Shows the closed loop:
```
1. Submit task
2. Read evolution metrics from D-Governance
3. Print system "before/after" fingerprint
4. Show committee deliberation triggered by task outcome
Total: ~80 lines
```

**`demos/examples/committee_flow_demo.py`** — Governance in action:
```
1. Create a proposal via ./bos committee create
2. Add deliberation items
3. Trigger vote
4. Print ADR output
Total: ~60 lines, uses bin/bos_cli/committee.py
```

### 2.3 Demo Bundle Upgrades (P10)

| Bundle | P10 Change | Rationale |
|--------|-----------|-----------|
| `01-quickstart` | Add daemon health pre-check + graceful skip if down | Eliminates #1 user frustration (demo fails if daemon not running) |
| `02-core-scenarios` | Wire `MessageEnvelope` flow to live SynapseRouter | Demonstrates actual ISynapseWorker contract |
| `05-benchmark` | Output CSV + compare to `/metrics` baseline | Makes EU efficiency tangible |
| `06-business-scenarios` | Add `--dry-run` flag | Works without LLM key |
| `08-troubleshooting` | Convert to runnable repair scripts | Turns docs into tools |

**`demos/RUN_ALL.sh` upgrades:**
- Pre-flight check: verifies daemon running and `./bos doctor` clean
- Per-bundle pass/fail with EU consumed per demo
- Final summary: `14/14 passed | 342 EU consumed | 18s total`

---

## Part 3 — User Feedback Loops & Instrumentation

*(Full wiring spec in `p10-feedback-instrumentation.md`)*

### 3.1 Feedback Loop Architecture

B-OS is self-contained (no external SaaS). All feedback is captured on-node:

```
User Action (CLI / demo / daemon)
         │
         ▼
bos_daemon/metrics.py (Prometheus counters)
         │
         ├──► /metrics (port 8080) — scrape target
         │
         ├──► data/db/core/metrics.db — 30-day rolling SQLite log
         │         (written by bin/ops/bos_monitor.py every 30s)
         │
         └──► organs/D_Governance/organs/evolution_metrics.py
                    │
                    └──► ./bos committee — surfaces to governance loop
```

### 3.2 Core Feedback Signals (P10 Additions)

Six new metrics added to `bos_daemon/metrics.py`:

| Metric | Type | What It Measures |
|--------|------|-----------------|
| `bos_activation_step_total` | counter | Funnel: which activation steps complete (labels: step) |
| `bos_first_task_latency_seconds` | gauge | Time from daemon start to first task DONE |
| `bos_demo_run_total` | counter | Which demo bundles are actually executed (labels: bundle) |
| `bos_cli_command_total` | counter | Which CLI commands used (labels: command, outcome) |
| `bos_doc_feedback_score` | gauge | Manual doc quality score from `./bos feedback` command |
| `bos_wow_event_total` | counter | System-defined "wow" events (labels: type) — see Part 5 |

### 3.3 The Feedback Command (`./bos feedback`)

New CLI command (P10):

```bash
./bos feedback [--score 1-5] [--note "..."] [--context last-task]
```

- Writes to `data/feedback/YYYY-MM-DD.jsonl`
- Each entry: `{timestamp, command_history_last_5, eu_snapshot, score, note}`
- No PII, no external sends
- `./bos status` shows: `Feedback: 3 entries (avg 4.2/5 this week)`

### 3.4 The Evolution Metrics Heartbeat

`organs/D_Governance/organs/evolution_metrics.py` already exists. P10 wires it into
a weekly digest:

```bash
./bos committee evolution-report
```

Output:
```
B-OS Weekly Evolution Digest (Week 23)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Tasks completed:   47    EU consumed:  2,847    Nectar earned: +312
CLI commands run:  203   Demos run:    8        Feedback entries: 3
Domains online:   9/9   Warnings:      1        (D-Monitoring degraded)

Top 3 used commands: task submit (89), status (67), dashboard (32)
Least used: federation (2) — consider documentation gap?

Committee actions needed: 1 proposal pending > 7 days
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

This digest becomes the primary input to the weekly committee check-in (see Part 4).

### 3.5 Instrumentation Not Needed in P10

To stay lean:
- ❌ No external analytics (Mixpanel, PostHog, etc.)
- ❌ No user identity tracking
- ❌ No remote telemetry
- ❌ No Grafana / Prometheus server (single-node JSONL log is sufficient)

---

## Part 4 — Release / Cadence Model

*(Full schedule in `p10-release-cadence.md`)*

### 4.1 Iteration Rhythm

B-OS runs on a **4-week iteration cycle** (one "phase" per iteration, e.g., P10):

```
Week 1  Sprint: 4 focus tracks, team executes in parallel
Week 2  Sprint: continue + mid-point health check (./bos doctor)
Week 3  Stabilization: freeze features, fix + polish + document
Week 4  Release: ritual, committee reviews, tag + announce
```

### 4.2 Product Committee Cadence

**Weekly Product Pulse** (30 min, async-first):
- Input: `./bos committee evolution-report` output
- Format: Each committee member (@Prime/@Nyx/@Omega) posts a 3-line async note
- Decision gate: any item that needs real-time sync gets a 15-min call
- Output: `conductor/tracks/` entry with week number and decisions

**Monthly Product Review** (60 min, synchronous):
- Input: 4 weekly pulses + metrics trend from `data/db/core/metrics.db`
- Format: structured agenda (see template in `config/templates/monthly-review.md`)
- Output: iteration retrospective → new conductor track → ADR if needed

### 4.3 Execution Committee Cadence

**Daily**: CI green or blocked? `ruff check . | pytest tests/unit/ -q`
**Weekly**: OPS tracks progress, blockers, EU budget check
**End-of-iteration**: Retrospective → `./bos committee retrospective --phase P10`

### 4.4 Release Ritual (End of Each Phase)

```
Day 1 of Release Week
  1. Freeze: no new features merged
  2. Run: python3 -m pytest tests/ -q --timeout=60
  3. Run: ruff check . 2>&1 | grep -v E902
  4. Run: python3 bin/metadata_audit.py --strict
  5. Run: demos/RUN_ALL.sh
  Report: all 5 must pass

Day 2
  6. Update version.json (patch/minor/major by change scope)
  7. Write CHANGELOG.md entry (template below)
  8. Committee review: @Prime approves architecture, @Nyx approves UX, @Omega approves docs
  9. `git tag -s vX.Y.Z -m "Phase N: <theme>"`

Day 3
  10. Post evolution digest: ./bos committee evolution-report
  11. Update README.md version badge + epoch name
  12. Commit: "release: vX.Y.Z Phase N — <theme>"
      (with Co-authored-by trailer)
```

**CHANGELOG entry template:**
```markdown
## [vX.Y.Z] — Phase N: <Theme> — YYYY-MM-DD

### Highlights
- [1-line wow statement — what's the headline capability?]

### Activation
- [What changed in the first-run experience?]

### Domains
- D-Monitoring: [change]
- D-Governance: [change]
- ...

### Metrics
- Tasks completed this phase: N
- EU efficiency: N Nectar/EU
- Test count: N passed

### Breaking Changes
- [If any — else omit section]

### Tech Debt
- [What TD items were paid down]
```

---

## Part 5 — Measures for Wow and Usability Improvement

### 5.1 Usability Scorecard (P10 Baseline → Target)

| Dimension | Baseline (P9) | P10 Target | Measure |
|-----------|--------------|-----------|---------|
| Time to boot | ~8 min | ≤5 min | `bos_first_task_latency_seconds` |
| Time to first result | ~12 min | ≤7 min | time from `./bos boot` to first DONE task |
| CLI error clarity | 3/10 | 7/10 | 0 raw stack traces shown to user |
| Demo suite pass rate | ~60% | 100% | `demos/RUN_ALL.sh` exit code |
| Docs coverage | 70% of commands | 100% | Every `./bos <cmd>` has a guide entry |
| EU visibility | Hidden | Prominent | EU delta shown in 3+ CLI commands |
| Feedback signal | None | Weekly digest | `./bos committee evolution-report` works |

### 5.2 Wow Events Definition

A "wow event" is a moment where the system demonstrably behaves like a living digital
entity, not a software tool. B-OS has several latent wow events. P10 surfaces them.

| Wow Event | What Happens | How to Surface It |
|-----------|-------------|------------------|
| **Self-heal** | D-Immunity detects and repairs a violation automatically | Print: `⚕️ Auto-healed: [violation type] in [domain]` |
| **Energy earn** | Task generates more Nectar than it consumed | Print: `🍯 +N EU Nectar earned (efficiency: X%)` |
| **Memory recall** | NKS answers a query from prior session context | Print: `🧠 Recalled from memory: [fact]` |
| **Genesis trigger** | D-Genesis extracts a new archetype from task pattern | Print: `🧬 New archetype crystallized: [name]` |
| **Federation handshake** | P2P node discovers another B-OS node | Print: `🌐 Node discovered: [peer-id] at [address]` |
| **Committee decision** | A committee reaches consensus on a proposal | Print: `⚖️ ADR-NNN approved: [title]` |

These are printed by the relevant organs and aggregated as `bos_wow_event_total{type="..."}`.
`./bos status` shows: `Wow events (24h): 3 (self-heal: 1, energy-earn: 2)`

### 5.3 Usability Improvement Backlog (P10)

Ordered by user pain × implementation cost:

| Priority | Issue | Pain | Cost | Fix |
|----------|-------|------|------|-----|
| P0 | Daemon start fails silently if port in use | Critical | Low | Check port 7420/8080 in `./bos boot`, print clear error |
| P0 | `./bos task submit` returns raw JSON | High | Low | Format response as task card (ID, status, EU est.) |
| P1 | No `--help` example for `./bos possess` | Medium | Low | Add example to every `--help` output |
| P1 | `./bos status` output too long for quick check | Medium | Low | Add `--short` flag: single line verdict |
| P1 | Demo `06-business-scenarios` needs LLM key | Medium | Medium | Add `--dry-run` path with mock responses |
| P2 | No CHANGELOG visible from `./bos` | Low | Low | `./bos version` prints last 3 changelog entries |
| P2 | Committee commands undiscoverable | Low | Medium | Add `./bos committee --help` with examples |

### 5.4 The North Star Metric

> **Time to Wow (TTW)**: elapsed wall-clock seconds from `git clone` to first wow event.

**P10 target TTW**: ≤420 seconds (7 minutes)
- Activation steps: clone (30s) + install (90s) + boot (60s) + quickstart (120s) + wow (≤120s)
- Measured by: `bos_activation_step_total` + `bos_first_task_latency_seconds`
- Owned by: @Nyx (product) + @Prime (execution)

This is the single number the P10 committee aligns on. Every OPS track decision should
be evaluated against: "does this reduce TTW?"

---

## Appendix A — P10 OPS Track Summary

| Track | Owner | Week | Definition of Done |
|-------|-------|------|--------------------|
| OPS-1 Boot Polish | @Prime | W1 | `./bos boot` works, daemon PID in data/run/ |
| OPS-2 CLI Signal Quality | @Nyx | W1-W2 | No raw JSON, no raw stack traces to user |
| OPS-3 Documentation Completeness | @Nyx | W1-W3 | All 7 doc items delivered |
| OPS-4 Example Hardening | @Omega | W2-W3 | demos/RUN_ALL.sh passes, 3 new examples |
| OPS-5 D-Monitoring Activation | @Prime | W2 | /metrics feeds metrics.db feeds dashboard |
| OPS-6 Energy Visibility | @Prime | W2 | EU delta in status, task submit, dashboard |
| OPS-7 Constitutional Hygiene | All | W1-W4 | PR checklist enforced on every merge |

---

## Appendix B — File Change Map

Files that need to change for P10 ops (not counting new files):

| File | Change | Track |
|------|--------|-------|
| `bos_daemon/main.py` | Single banner, PID to data/run/ | OPS-1 |
| `bos_daemon/metrics.py` | Add 6 new metrics to `_METRIC_META` | OPS-3,5 |
| `bin/bos_cli/main.py` | Add `boot`, `quickstart`, `feedback` commands | OPS-1,2,3 |
| `bin/bos_cli/status.py` | Add `--short` flag, add EU delta, add wow events | OPS-2,6 |
| `bin/bos_cli/task.py` | Format submit response as task card | OPS-2 |
| `bin/bos_cli/doctor.py` | Add `--fix` auto-remediation flag | OPS-1 |
| `bin/ops/bos_monitor.py` | Write to `data/db/core/metrics.db` every 30s | OPS-5 |
| `demos/RUN_ALL.sh` | Pre-flight, per-bundle pass/fail, EU summary | OPS-4 |
| `version.json` | Bump to 5.5.0 at P10 release | Release |
| `CHANGELOG.md` | Create with P10 entry (new file) | Release |

---

*This document is the product operations companion to `Phase-10-Consolidation.md`.*
*Technical implementation details for each OPS track belong in their respective module AGENTS.md.*
*Review at P10 mid-point (Week 2) and update status in this document.*
