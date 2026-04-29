---
Type: Document
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Layer: L1
Authority: nucleus/Z-Core/L1-Intent/
Created: 2026-06-10
Phase: 10
Summary: 'Release ritual, iteration cadence, and committee schedule for B-OS P10+.
  Defines Product Committee and Execution Committee operating rhythms, release gate
  criteria, versioning policy, and CHANGELOG conventions.

  '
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
- docs/archive/root_cleanup_20260428/SOUL.md amendments: unanimous + RFC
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
bash docs/archive/legacy_20260428/demos/RUN_ALL.sh 2>&1 | tail -3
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
## 6. CHANGELOG Convention

`CHANGELOG.md` lives at repo root (new file, created in P10 release).

```markdown
# CHANGELOG

All notable changes to SharedBrain B-OS.
Format: [vX.Y.Z] — Phase N: Theme — YYYY-MM-DD
## [v5.4.1] — Phase 9: Governance Pulse — 2026-03-07

[existing content from committee resolution]
```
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
*Cross-reference: `p10-product-ops-plan.md` for OPS tracks definition.*
*Cross-reference: `p10-feedback-instrumentation.md` for metric wiring details.*
*Cross-reference: `Phase-10-Consolidation.md` for technical implementation plan.*
