---
Type: Standard
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-05-15'
Authority: docs/AGENTS.md
Layer: L3
Summary: Convergence rules for historical docs classification, migration, and canonical-route de-duplication.
Tags:
- governance
- documentation
- ssot
- historical
---

# Historical Docs Convergence Rules

This standard defines how docs are classified and converged to avoid duplicate SSOT paths.

## 1) Classification rules

| Class | Meaning | Typical paths | Usage rule |
|---|---|---|---|
| Active docs | Maintained and authoritative for current use | `00-overview/`, `01-users/`, `02-developers/`, `03-operations/`, `04-releases/`, `20-architecture/`, `50-reference/`, `60-api/`, `70-community/`, `90-internal/` | Default citation targets in human docs and operational guidance |
| Process docs | In-flight planning/execution context | `25-implementation/`, `99-internal/`, `plans/`, `reports/`, `research/`, `superpowers/`, `knowledge/`, `CODEMAPS/`, `adr/` | Not SSOT unless explicitly promoted to an active route |
| Archive docs | Historical snapshots and compatibility residue | `archive/`, `beta/`, legacy compatibility entries | Traceability only; never treated as canonical by default |

### Classification constraints

- Classification is based on lifecycle state, not audience.
- Historical/compatibility docs may preserve old links, but must not carry live command or policy duplication.
- A topic can have only one canonical active route at a time.

## 2) Migration rules

### A. Process → Active (promotion)

Promote only when all are true:

1. Content is stable and accepted as outcome.
2. Target active path is explicit and linked from a relevant index.
3. Source process artifact is retained as context (or archived) and marked non-SSOT.

### B. Active/Process → Archive (historical)

Move to historical when content is superseded but must remain traceable.

Required actions:

1. Keep or add a compatibility entrypoint if external links are expected.
2. Point compatibility entrypoint to the maintained canonical page.
3. Remove duplicated executable instructions from historical pages.

### C. Route replacement for canonical topics

When canonical path changes:

1. Declare the new canonical route in the target doc and relevant index (`docs/README.md` or section README).
2. Convert old route into a compatibility redirect-style page (no duplicated command blocks).
3. Update cross-references to prefer the canonical route.

## 3) De-duplication policy for canonical routes

### Canonical route policy

- Exactly one route is canonical per topic.
- Canonical routes live in active docs unless an explicit exception is approved.
- Compatibility routes are allowed only as lightweight redirects.

### What is prohibited

- Two or more active pages presenting the same command workflow as parallel SSOT.
- Copying full operational command chains into compatibility/historical docs.
- Leaving ambiguous “use either page” guidance for the same topic.

### Required convergence behavior

- Keep command/procedure truth in one canonical page.
- Keep compatibility pages short, link-only, and non-executable when possible.
- If ambiguity is found, converge by selecting one canonical route and demoting others to compatibility/historical status.

## 4) Minimum review checklist

- [ ] Document class (active/process/archive) is explicit and correct.
- [ ] Canonical route for the topic is named once.
- [ ] Historical/compatibility pages do not duplicate executable command chains.
- [ ] Index pages point to canonical routes first.
