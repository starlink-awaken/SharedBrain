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
  Release ritual, iteration cadence, and committee schedule for B-OS P10+.
  Defines Product Committee and Execution Committee operating rhythms, release
  gate criteria, versioning policy, and CHANGELOG conventions.
Tags:
  - release
  - cadence
  - committee
  - governance
---

# B-OS P10 — Release & Cadence Model

> **Scope**: How we ship iterations, run committees, and maintain momentum
> without enterprise process overhead. Grounded in actual `./bos committee`,
> `conductor/`, and `D-Governance` tooling.

---

## 1. Iteration Shape

B-OS uses **4-week iterations** anchored to a phase theme.
Each phase has one technical theme (from `Phase-N-Consolidation.md`) and one
product ops theme (from `p10-product-ops-plan.md`).

```
Week 1  SPRINT-A  — 4 parallel OPS tracks begin; new code merged daily
Week 2  SPRINT-B  — continue tracks; mid-point health check; docs catch up
Week 3  POLISH    — feature freeze; fix, document, demo polish
Week 4  RELEASE   — release ritual, committee review, tag, CHANGELOG, announce
```

### Key Dates Per Iteration

| Day | Event | Who | Tool |
|-----|-------|-----|------|
| Mon W1 | Kick-off: tracks assigned, backlog locked | @Prime | `conductor/tracks/p<N>/kickoff.md` |
| Fri W1 | Weekly Pulse (async, 30 min) | All | `./bos committee evolution-report` |
| Mon W2 | Mid-point health check | All | `./bos doctor + pytest tests/unit/` |
| Fri W2 | Weekly Pulse | All | Same as W1 |
| Mon W3 | Feature freeze (no new features merged) | @Prime | git branch protection |
| Fri W3 | Weekly Pulse + Demo run | All | `demos/RUN_ALL.sh` |
| Mon W4 | Release gate checks (5 checks, see §4) | @Prime | CI + manual |
| Tue W4 | Committee review (all three members async) | @Nyx/@Prime/@Omega | async notes |
| Wed W4 | Tag, CHANGELOG, announce | @Prime | git tag, README update |
| Thu W4 | Phase retrospective | All | `./bos committee retrospective` |

---

## 2. Committee Structures

### 2.1 Product Committee

**Purpose**: Product vision, user value, activation quality, documentation completeness.

**Members**:
- **@Nyx** (CPO) — user experience, feature scope, acceptance criteria
- **@Omega** (CGO) — ecosystem integration, demo quality, external reach
- **@Prime** (CTO) — technical feasibility, architecture alignment

**Rhythm**: Async-first. Sync only when blocked.

```
Weekly Pulse (every Friday, ≤30 min)
  Input:  ./bos committee evolution-report  (output from p10-feedback-instrumentation.md §6)
  Format: Each member posts 3 async lines:
            → What I shipped
            → What I'm blocked on
            → One product signal from the week (metric or user note)
  Output: conductor/tracks/p<N>/week-<W>-pulse.md
  Tool:   ./bos conductor track-add --week W --type pulse

Monthly Product Review (last Friday of each month, 60 min synchronous)
  Input:  4 weekly pulses + metrics trend query (see §6 of feedback plan)
  Agenda:
    1. Activation funnel: TTW trend (10 min)
    2. Wow events this month: which fired, which didn't (10 min)
    3. Feedback entries: themes from ./bos feedback (10 min)
    4. Docs coverage delta (5 min)
    5. Next iteration scope vote: In/Out decisions (15 min)
    6. ADR if needed (10 min)
  Output: conductor/tracks/p<N>/monthly-review.md
          ADR in docs/90-internal/governance/adr/ if decision reached
```

**Decision rules**:
- Feature scope: majority (2/3)
- Architecture changes: @Prime sole decision (CTO veto)
- SOUL.md amendments: unanimous + RFC
- Hotfixes during POLISH/RELEASE week: @Prime unilateral (time-critical)

### 2.2 Execution Committee

**Purpose**: Daily execution health — CI, blockers, EU budget, test coverage.

**Members**: Same (@Prime, @Nyx, @Omega) but lightweight. No formal chair.

**Rhythm**:

```
Daily Stand-up (async, ≤5 min each, no meeting)
  Format: Post to conductor/tracks/p<N>/standup.md:
    → Done yesterday
    → Doing today
    → Blocked? (if yes, tag the blocker owner)
  Tool: ./bos conductor standup-add

Weekly Execution Check (Friday before Pulse, ≤20 min)
  1. Run: pytest tests/unit/ -q --timeout=60 | tail -3
  2. Run: ruff check . 2>&1 | grep -v E902 | wc -l  (should be 0)
  3. Run: python3 bin/metadata_audit.py --strict
  4. Check: OPS tracks completion % (from todos)
  5. Check: EU budget remaining
  Output: Status line added to weekly pulse
```

**Escalation rule**: If any CI check is red for >24h, it is the single top priority.
No new features merged until green.

---

## 3. Versioning Policy

B-OS uses **Semantic Versioning** anchored to phase epochs:

```
MAJOR.MINOR.PATCH

MAJOR  — Epoch change (Alpha → Beta → Gamma → Delta)
MINOR  — Phase complete (P10 → P11 → ...)
PATCH  — Hotfix / polish during a phase
```

**Current**: `5.4.1` = Epoch Beta (5), Phase 4 complete (4), patch 1 (1)
**P10 release**: `5.5.0` = Epoch Beta (5), Phase 5/10 = minor bump (5→ wait...)

> Clarification: The version scheme is `<epoch>.<phase_group>.<patch>`. Since phases
> run P1-P16, the MINOR is the phase group (every 4 phases = one MINOR bump).
> P10 completion → 5.5.0 (P9-P12 group). Hotfixes within P10 → 5.4.2, 5.4.3.

**Version bump decision** (at Tue W4 committee review):

| Change type | Version bump | Example |
|-------------|-------------|---------|
| P10 release (normal) | MINOR: 5.4.x → 5.5.0 | Phase complete |
| Hotfix during phase | PATCH: 5.4.1 → 5.4.2 | Critical bug fix |
| Epoch transition | MAJOR: 5.x.x → 6.0.0 | Epoch Beta → Gamma |
| Breaking CLI change | MINOR at minimum | Command signature changes |

---

## 4. Release Gate Criteria (5 Gates)

All 5 must pass before tagging. Run on Mon W4:

```bash
# Gate 1 — Tests
python3 -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" \
  --continue-on-collection-errors --tb=no 2>&1 | tail -1
# Expected: "N passed, M warnings"

# Gate 2 — Linting
ruff check . 2>&1 | grep -v E902 | grep -c "error" | xargs -I{} test {} -eq 0
# Expected: exit 0 (zero errors)

# Gate 3 — Metadata
python3 bin/metadata_audit.py --strict
# Expected: "All files pass"

# Gate 4 — Demo Suite
bash demos/RUN_ALL.sh 2>&1 | tail -3
# Expected: "14/14 passed"

# Gate 5 — Health Check
python3 -m bin.bos_daemon.main &
sleep 5
curl -sf http://localhost:8080/health | python3 -c "import sys,json; d=json.load(sys.stdin); sys.exit(0 if d.get('status')=='ok' else 1)"
kill %1
# Expected: exit 0
```

**Gate failure policy**:
- Gates 1-3 fail → block release, fix immediately (Execution Committee owns)
- Gate 4 fails → block release, @Omega owns demo fix within 48h
- Gate 5 fails → block release, @Prime owns daemon fix within 24h

---

## 5. Release Ritual (Day-by-Day W4)

### Monday — Gate Checks

```bash
# Run all 5 gates and record results
# If all pass: proceed
# If any fail: triage immediately, fix, re-run
```

Record in `conductor/tracks/p<N>/release-gates.md`:
```markdown
# P10 Release Gates — 2026-MM-DD

| Gate | Status | Notes |
|------|--------|-------|
| Tests | ✅ 5258 passed | |
| Linting | ✅ 0 errors | |
| Metadata | ✅ all pass | |
| Demo Suite | ✅ 14/14 | |
| Health Check | ✅ ok | |
```

### Tuesday — Committee Review (Async)

Each member posts to `conductor/tracks/p<N>/committee-review-p<N>.md`:

```markdown
## @Nyx — Product Acceptance

**Feature completeness**: [Y/N — are all P10 user stories done?]
**Activation quality**: [TTW measured: N seconds]
**Docs coverage**: [Y/N — all new commands documented?]
**Verdict**: APPROVED / NEEDS-WORK (with specific items)

## @Prime — Architecture Acceptance

**No regressions**: [Y/N]
**Layer discipline**: [Y/N — no reverse imports introduced?]
**Tech debt delta**: [Net: +N items / -N items]
**Verdict**: APPROVED / NEEDS-WORK

## @Omega — Ecosystem Acceptance

**Demo suite quality**: [pass rate]
**New examples added**: [Y/N]
**Integration health**: [MCP / Federation / CLI status]
**Verdict**: APPROVED / NEEDS-WORK
```

Release proceeds when all three verdicts are APPROVED.

### Wednesday — Tag & Announce

```bash
# 1. Bump version.json
python3 -c "
import json, pathlib
v = json.loads(pathlib.Path('version.json').read_text())
# bump MINOR for phase release
parts = v['version'].split('.')
parts[1] = str(int(parts[1]) + 1)
parts[2] = '0'
v['version'] = '.'.join(parts)
v['phase'] = 'P10 Complete · Synaptic Consolidation'
v['last_sync'] = '$(date -u +%Y-%m-%dT%H:%M:%SZ)'
pathlib.Path('version.json').write_text(json.dumps(v, indent=2))
"

# 2. Write CHANGELOG entry (see §6 for template)
# ... edit CHANGELOG.md manually ...

# 3. Commit
git add version.json CHANGELOG.md
git -c core.hooksPath=/dev/null commit -m "release: v5.5.0 Phase 10 — Synaptic Consolidation

- Activation: TTW reduced from 12min to <7min
- D-Monitoring: metrics.db + weekly evolution digest
- D-Governance: ./bos committee evolution-report live
- 6 new Prometheus metrics for product telemetry
- ./bos feedback command + JSONL storage
- demos/RUN_ALL.sh pre-flight + EU summary

Co-authored-by: Copilot <223556219+Copilot@users.noreply.github.com>"

# 4. Tag
git tag -a "v5.5.0" -m "Phase 10: Synaptic Consolidation — $(date +%Y-%m-%d)"
git push origin main --tags
```

### Thursday — Retrospective

```bash
./bos committee retrospective --phase P10
```

This invokes `organs/D_Governance/organs/retrospective.py` and writes:
`conductor/tracks/p10/retrospective.md`

Retrospective template (enforced by the command):
```markdown
# P10 Retrospective — [date]

## What We Shipped
- [List of completed OPS tracks]

## North Star Metric: Time to Wow
- Baseline (P9): N seconds
- P10 achieved: N seconds
- Delta: N seconds faster

## Top 3 Wins
1. ...
2. ...
3. ...

## Top 3 Learnings
1. ...
2. ...
3. ...

## What Didn't Ship (and why)
- [honest accounting]

## P11 Input
- Top 3 items promoted to P11 backlog
```

---

## 6. CHANGELOG Convention

`CHANGELOG.md` lives at repo root (new file, created in P10 release).

```markdown
# CHANGELOG

All notable changes to SharedBrain B-OS.
Format: [vX.Y.Z] — Phase N: Theme — YYYY-MM-DD

---

## [v5.5.0] — Phase 10: Synaptic Consolidation — 2026-MM-DD

### Headline
B-OS now has a closed product feedback loop: metrics → SQLite → weekly digest → committee.

### Activation
- `./bos boot`: single command from clone to running daemon
- `./bos quickstart`: first task result in <2 min
- Time to Wow: <7 min (from ~12 min in P9)

### New CLI Commands
- `./bos boot` — start daemon + doctor in one command
- `./bos quickstart` — guided first-run experience
- `./bos feedback` — capture satisfaction score + note
- `./bos committee evolution-report` — weekly metrics digest

### Domains
- D-Monitoring: metrics.db persistence, weekly summary generation
- D-Governance: evolution-report, retrospective command wired
- D-Immunity: wow events emitted on auto-heal
- D-Economy: wow events emitted on Nectar earn

### Metrics
- Tasks completed this phase: N
- EU efficiency: N Nectar/EU
- Test count: N passed, 0 failed
- TTW: N seconds

### Tech Debt Paid
- TD-011: data/db/core/ auto-creation (resolved P9, confirmed P10)
- TD-013: D-Monitoring stub → minimum viable monitoring stack

---

## [v5.4.1] — Phase 9: Governance Pulse — 2026-03-07

[existing content from committee resolution]
```

---

## 7. Cadence Calendar (P10 Example, 4 Weeks)

```
Week 1 (Jun 10-14)
  Mon  Kick-off: tracks assigned (OPS-1 through OPS-7)
  Tue  OPS-1: ./bos boot + daemon PID fix
  Wed  OPS-2: CLI signal quality improvements begin
  Thu  OPS-3: docs/00-overview/02-quick-start.md rewrite
  Fri  Weekly Pulse (async) + feedback plan .gitignore update

Week 2 (Jun 17-21)
  Mon  Mid-point: pytest tests/unit/ + ruff check
  Tue  OPS-4: demo bundle upgrades begin
  Wed  OPS-5: bos_monitor.py SQLite persist
  Thu  OPS-6: EU visibility in CLI outputs
       ./bos feedback command implementation
  Fri  Weekly Pulse + demos/RUN_ALL.sh smoke run

Week 3 (Jun 24-28) — FEATURE FREEZE
  Mon  Feature freeze: no new features
  Tue  OPS-3 completion: all 7 doc items done
  Wed  OPS-4: 3 new example files + RUN_ALL.sh upgrades
  Thu  OPS-7: PR checklist enforcement review
       Full test suite run: all 5258+ must pass
  Fri  Weekly Pulse + full demos/RUN_ALL.sh run (Gate 4 preview)

Week 4 (Jul 1-5) — RELEASE WEEK
  Mon  All 5 release gates run; record in release-gates.md
  Tue  Committee review (async): @Nyx + @Prime + @Omega verdicts
  Wed  All APPROVED → version bump → CHANGELOG → tag → push
  Thu  ./bos committee retrospective --phase P10
       P11 backlog seeded from retrospective learnings
  Fri  Weekly Pulse = P10 close-out pulse
```

---

## 8. Hotfix Process (Between Releases)

When a critical bug is found during a phase:

```
1. Triage: Is it a blocker (user-visible breakage)? 
   Yes → hotfix branch
   No  → normal backlog, next iteration

2. Fix on branch: git checkout -b hotfix/short-description
3. Fix, test, PR (abbreviated: only affected tests required)
4. @Prime reviews and merges (no full committee needed for hotfixes)
5. Patch version bump: 5.5.0 → 5.5.1
6. Short CHANGELOG entry:
   ## [v5.5.1] — Hotfix — YYYY-MM-DD
   - Fix: [one line description]
7. Tag and push
```

---

## 9. Conductor Track Conventions

Each iteration maintains a `conductor/tracks/p<N>/` directory:

```
conductor/tracks/p10/
├── kickoff.md              # W1 Mon: goals, tracks, owners
├── week-1-pulse.md         # W1 Fri: async pulse
├── week-2-pulse.md         # W2 Fri: async pulse
├── week-3-pulse.md         # W3 Fri: async pulse + demo run results
├── release-gates.md        # W4 Mon: gate check results
├── committee-review-p10.md # W4 Tue: three-member async review
├── retrospective.md        # W4 Thu: generated by ./bos committee retrospective
└── week-4-pulse.md         # W4 Fri: close-out pulse
```

Directory is created at kick-off by:
```bash
mkdir -p conductor/tracks/p10
./bos conductor track-add --phase 10 --type kickoff
```

---

*Cross-reference: `p10-product-ops-plan.md` for OPS tracks definition.*
*Cross-reference: `p10-feedback-instrumentation.md` for metric wiring details.*
*Cross-reference: `Phase-10-Consolidation.md` for technical implementation plan.*
