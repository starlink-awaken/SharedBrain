---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L1
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for BOS-URI_Contract_Protocol.md'
Tags:
- auto-metadata
Authority: docs/AGENTS.md
---

# BOS-URI Contract Protocol (v1.0)

## 1. Formal Definition ≝
```logic
BOS_URI ≝ "bos://" domain "/" resource "/" action [ "?" query ]
Holographic_Resolution(URI) → Callable(Context, Params)
Contract_Validation(URI, Params) ⊢ { Schema_Match, Permission_Match }
```

## 2. Structure Specification

### 2.1 URI Components
- **Scheme**: `bos://` (Fixed)
- **Domain**: The functional domain (e.g., `economy`, `execution`, `memory`, `immunity`).
- **Resource**: The specific organ or entity within the domain (e.g., `ledger`, `orchestrator`).
- **Action**: The semantic operation to perform (e.g., `consume`, `resolve`, `store`).
- **Query**: Optional key-value pairs for metadata or filtering (e.g., `priority=high&async=true`).

### 2.2 Canonical Examples
- `bos://economy/ledger/consume?ref_id=T101`
- `bos://execution/coordinator/run_task`
- `bos://immunity/guard/check_permission`

## 3. The "Holographic" Contract

### 3.1 Schema Enforcement (Redefining L2 Law)
Every organ must register its BOS-URI interface with a formal schema (using Pydantic or TypedDict).
- **Rule**: A `bos_call` with a mismatching schema must be blocked at the `URIRouter` level before hitting the organ membrane.

### 3.2 Standardized Response Model
All `bos://` calls must return a consistent payload:
```json
{
  "status": "success | error | pending",
  "trace_id": "uuid-v4",
  "data": { ... },
  "error": {
    "code": "E_DOMAIN_RESOURCE_ACTION",
    "message": "Human readable description",
    "retry": boolean
  }
}
```

## 4. Context Propagation (The "Nervous System")
The `URIRouter` must inject a `BOSContext` object into every call, containing:
- **Principal**: The `BOS_AGENT_ID` initiating the call.
- **TraceID**: For cross-domain log correlation.
- **Budget**: Remaining EU for this call chain.

## 5. Implementation Roadmap
1. **P0**: Implement the `BOSUri` object to replace raw string splitting.
2. **P1**: Integrate Pydantic validation into `URIRouter.register`.
3. **P2**: Implement global TraceID propagation in `BaseMembrane.call`.
