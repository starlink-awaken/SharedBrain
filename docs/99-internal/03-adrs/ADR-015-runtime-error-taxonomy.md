---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# ADR-015: Runtime Error Taxonomy for Control-Plane, Approval, and Dashboard Surfaces

**Status:** Accepted

**Date:** 2026-03-30

**Deciders:** Governance / runtime kernel workstream

---

## Context

The current runtime surfaces already expose several useful error shapes, but they do not line up cleanly:

- `nucleus/Z-Microkernel/infrastructure/bos_daemon/api.py` returns nested daemon error frames.
- `control_plane.py` and `rpc_dispatcher.py` mix approval states (`approval_required`) with normal error frames.
- `organs/D-Governance/organs/*` largely raise built-in exceptions (`ValueError`, `KeyError`, `PermissionError`, `RuntimeError`) without a shared runtime-facing mapping.
- dashboard-facing code reads multiple surfaces and needs a predictable way to render “blocked”, “action required”, and “system degraded” states.

This makes approval flows and dashboard rendering harder than necessary: the same failure may be represented as a plain exception, a nested daemon error object, or a partially swallowed dashboard failure.

The repo already contains two important foundations:

- worker-facing structured errors (`nucleus/Z-Spore/interfaces/structured_errors.py`)
- kernel-facing categorized exceptions (`nucleus/Z-Microkernel/organs/exceptions/exceptions.py`)

What is missing is a frozen runtime contract for the approval / dashboard / governance kernel slice.

---

## Decision

### 1. Freeze three runtime outcomes at the transport boundary

Runtime callers on the control-plane and dashboard paths must treat responses as one of three states:

1. **success** — the operation completed
2. **approval_required** — the operation is paused pending governance approval
3. **error** — the operation failed and should be rendered or retried according to the error taxonomy

This is the canonical state split for approval/dashboard/governance work.

### 2. Freeze the control-plane error envelope

For daemon-controlled HTTP responses, the canonical runtime error envelope is:

```json
{
  "status": "error",
  "code": "rpc_dispatch_error",
  "message": "Human-readable summary",
  "component": "bos_daemon.rpc",
  "detail": {
    "uri": "bos://example/action"
  },
  "hint": "Optional operator hint",
  "retryable": false,
  "severity": "error",
  "error": {
    "code": "rpc_dispatch_error",
    "component": "bos_daemon.rpc",
    "message": "Human-readable summary",
    "hint": "Optional operator hint",
    "retryable": false,
    "detail": {
      "uri": "bos://example/action"
    }
  }
}
```

Rules:

- **Top-level fields are canonical** for new dashboard/governance consumers.
- The nested `error` object is retained as a **compatibility envelope** for older callers.
- `detail` is always an object.
- `severity` uses the existing runtime vocabulary: `info`, `warning`, `error`, `critical`, `fatal`.
- Stack traces and raw Python exception chains stay in logs, not API payloads.

### 3. Freeze the approval-required envelope

Approval gating is not an error. It is a separate runtime state:

```json
{
  "status": "approval_required",
  "proposal_id": "uuid-or-stable-id",
  "approval_type": "operations",
  "governance_scope": "cluster",
  "required_fields": ["approval_receipt"]
}
```

Rules:

- HTTP status remains **202 Accepted**
- `proposal_id` is mandatory
- `approval_type` is mandatory
- `governance_scope` and `required_fields` are optional, but should be preserved when known
- dashboards must render this as **action required / pending decision**, not as a crash

### 4. Freeze taxonomy families for current runtime work

For approval/dashboard/governance kernel work, every surfaced runtime failure belongs to one of these families:

| Family | Meaning | Typical source |
|---|---|---|
| `approval` | proposal state, approval persistence, execution after approval | `approval/submit`, router-staged proposals |
| `auth` | role policy, RBAC, permission denial | control-plane gate, governance access checks |
| `validation` | malformed request, invalid URI, missing or bad payload fields | request parsing, governance input validation |
| `governance` | proposal/rule/policy state conflicts | approval router, committee/policy workflows |
| `runtime` | session/router/dispatcher/runtime subsystem failures | daemon runtime, session manager, router lookup |
| `dependency` | bridge/database/service unavailable | message bridge, sqlite, downstream services |

### 5. Freeze the mapping for currently observed daemon codes

Existing codes are kept as-is for compatibility, but they map to the taxonomy below:

| Current code | Family | HTTP status | Meaning |
|---|---|---:|---|
| `role_policy_denied` | `auth` | 403 | Role/policy gate blocked the action |
| `control_plane_invalid` | `validation` | 400 | Control-plane envelope or request shape is invalid |
| `proposal_already_decided` | `governance` | 409 | Proposal cannot be resolved twice |
| `proposal_not_found` | `governance` | 404 | Approval target is missing |
| `approval_persistence_error` | `approval` | 503 | Approval decision could not be durably recorded |
| `approval_execution_error` | `approval` | 500 | Post-approval execution failed |
| `session_manager_unavailable` | `runtime` | 500 | Session subsystem could not be loaded |
| `session_create_error` | `runtime` | 500 | Session creation failed |
| `session_not_found` | `runtime` | 404 | Requested session does not exist |
| `router_unavailable` | `runtime` | 503 | URI router or runtime bridge is unavailable |
| `rpc_dispatch_error` | `runtime` | 500/200 compat | Dispatcher or wrapped handler error |

### 6. Freeze governance exception-to-family mapping

When governance modules currently raise built-in exceptions and the error must cross a daemon/dashboard boundary, map them as follows:

| Python exception | Runtime family | Notes |
|---|---|---|
| `ValueError` | `validation` | malformed or missing input |
| `TypeError` | `validation` | wrong payload shape |
| `KeyError` | `governance` | referenced work/proposal/path missing |
| `PermissionError` | `auth` | explicit refusal or access denial |
| `RuntimeError` | `runtime` | subsystem unavailable or invalid lifecycle state |

This keeps governance internals free to use normal Python exceptions while still producing intelligible runtime behavior at the boundary.

### 7. Freeze dashboard rendering semantics

Dashboard and approval UIs should render the taxonomy this way:

| Runtime state | UI treatment |
|---|---|
| `status == "approval_required"` | pending / action-required badge with `proposal_id` |
| `family == auth` or HTTP 403 | blocked / denied badge, show reason |
| `family == governance` and HTTP 404/409 | operator-correctable workflow state |
| `family == validation` and HTTP 400/422 | inline form/request correction |
| `family == runtime` or `dependency` and HTTP 5xx/503 | degraded system banner, optional retry using `retryable` |

### 8. Freeze stable detail keys

`detail` should prefer identifiers and operator context over raw internals:

- `uri`
- `proposal_id`
- `session_id`
- `action`
- `effect`
- `role_id`
- `required_fields`
- `raw_result` (compatibility wrapper only when normalizing legacy error dicts)

Do **not** put raw stack traces, secrets, or arbitrary exception objects in `detail`.

---

## Consequences

### Positive

- approval, dashboard, and governance surfaces now share one practical runtime vocabulary
- daemon responses are easier to consume because top-level fields are stable
- older clients continue to work because nested `error` remains available
- governance modules can keep using built-in exceptions internally while mapping cleanly at boundaries

### Negative

- some legacy codes remain grandfathered instead of being renamed immediately
- dashboard surfaces that currently swallow read errors still need follow-up work to emit this contract consistently
- `rpc_dispatch_error` still appears in a compatibility path with HTTP 200 in some flows and must be normalized gradually

### Follow-up constraints

- New daemon / approval / dashboard work should emit top-level `code`, `component`, `detail`, `severity`
- New runtime-facing codes should use the frozen family vocabulary above
- Any future migration away from the nested `error` object must remain backwards-compatible until callers are updated

---

## See Also

- `nucleus/Z-Microkernel/infrastructure/bos_daemon/api.py`
- `nucleus/Z-Microkernel/infrastructure/bos_daemon/control_plane.py`
- `nucleus/Z-Microkernel/infrastructure/bos_daemon/rpc_dispatcher.py`
- `nucleus/Z-Microkernel/organs/exceptions/exceptions.py`
- `nucleus/Z-Spore/interfaces/structured_errors.py`
- `docs/02-developers/03-api/dashboard-v2-api.md`
