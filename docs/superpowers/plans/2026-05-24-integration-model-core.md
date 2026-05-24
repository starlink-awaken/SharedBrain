# Integration Model Core Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a dedicated Integration Model Core SSOT that defines how ecosystem capabilities are integrated into the SharedBrain control plane.

**Architecture:** Keep integration truth separate from capability identity, verb semantics, and operator journey by introducing a dedicated machine-readable registry plus a focused architecture companion. Wire those assets into the active packet and architecture routers, then protect them with focused regression tests so later discovery/help/guided-flow work consumes one integration truth instead of inventing another.

**Tech Stack:** Markdown navigators, YAML SSOT registry, Python unit tests (`pytest`), `context_compiler`

---

### Task 1: Add the failing integration-model guard

**Files:**
- Create: `tests/unit/test_ecosystem_integration_model.py`
- Read: `docs/99-internal/05-wip/active/20260524-ecosystem-capability-map.yaml`
- Read: `docs/99-internal/05-wip/active/README.md`
- Read: `docs/20-architecture/README.md`

- [ ] **Step 1: Write the failing test**

```python
from pathlib import Path

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[2]
INTEGRATION_MODEL = (
    PROJECT_ROOT / "docs/99-internal/05-wip/active/20260524-ecosystem-integration-model.yaml"
)
ARCHITECTURE_DOC = PROJECT_ROOT / "docs/20-architecture/47-ecosystem-integration-model.md"

ALLOWED_INTEGRATION_MODES = {
    "native",
    "service_adapter",
    "mcp_surface",
    "cli_tool",
    "manual_handoff",
    "planned",
}
ALLOWED_TRUST_BOUNDARIES = {
    "sharedbrain_owned",
    "governed_external",
    "external_visible_only",
}
ALLOWED_FALLBACK_POSTURES = {"fail_closed", "bounded_degrade", "read_only", "planned"}
ALLOWED_APPROVAL_REQUIREMENTS = {"none", "conditional", "required", "planned"}
ALLOWED_EVIDENCE_REQUIREMENTS = {
    "none",
    "health_check",
    "approval_receipt",
    "audit_log",
    "planned",
}
ALLOWED_STATUS = {"active", "partial", "planned", "historical"}


def test_integration_model_registry_contains_required_entries_and_allowed_values() -> None:
    entries = yaml.safe_load(INTEGRATION_MODEL.read_text(encoding="utf-8"))
    assert isinstance(entries, list)
    assert {entry["capability_id"] for entry in entries} >= {
        "sharedbrain.runtime_kernel",
        "kos.semantic_retrieval",
        "gateway.ingress_routing",
        "bos-skill-cli.skill_packaging",
    }

    for entry in entries:
        assert entry["integration_mode"] in ALLOWED_INTEGRATION_MODES
        assert entry["trust_boundary"] in ALLOWED_TRUST_BOUNDARIES
        assert entry["fallback_posture"] in ALLOWED_FALLBACK_POSTURES
        assert entry["approval_requirement"] in ALLOWED_APPROVAL_REQUIREMENTS
        assert entry["evidence_requirement"] in ALLOWED_EVIDENCE_REQUIREMENTS
        assert entry["status"] in ALLOWED_STATUS


def test_integration_model_companion_and_routers_expose_the_new_ssot() -> None:
    content = ARCHITECTURE_DOC.read_text(encoding="utf-8")
    active_router = (PROJECT_ROOT / "docs/99-internal/05-wip/active/README.md").read_text(
        encoding="utf-8"
    )
    architecture_router = (PROJECT_ROOT / "docs/20-architecture/README.md").read_text(
        encoding="utf-8"
    )

    assert "# SharedBrain Ecosystem Integration Model" in content
    assert "20260524-ecosystem-integration-model.yaml" in content
    assert "20260524-ecosystem-capability-map.yaml" in content
    assert "20260524-ecosystem-control-plane-verbs.yaml" in content
    assert "20260524-ecosystem-operator-journey.yaml" in content
    assert "20260524-ecosystem-integration-model.yaml" in active_router
    assert "47-ecosystem-integration-model.md" in architecture_router
```

- [ ] **Step 2: Run test to verify it fails**

Run: `.venv/bin/python -m pytest tests/unit/test_ecosystem_integration_model.py -q --override-ini="addopts=" --timeout=60`

Expected: FAIL because the integration model registry and companion doc do not exist yet.

- [ ] **Step 3: Commit the red test**

```bash
git add tests/unit/test_ecosystem_integration_model.py
git commit -m "test(docs): add integration model core guards"
```

### Task 2: Add the machine-readable integration model registry

**Files:**
- Create: `docs/99-internal/05-wip/active/20260524-ecosystem-integration-model.yaml`
- Modify: `tests/unit/test_ecosystem_integration_model.py`

- [ ] **Step 1: Write the minimal registry**

```yaml
- capability_id: sharedbrain.runtime_kernel
  integration_mode: native
  trust_boundary: sharedbrain_owned
  read_path: runtime_console -> sharedbrain runtime state
  write_path: runtime console actions -> bos://execution/*
  fallback_posture: fail_closed
  approval_requirement: conditional
  evidence_requirement: audit_log
  status: active

- capability_id: kos.semantic_retrieval
  integration_mode: service_adapter
  trust_boundary: governed_external
  read_path: runtime_console.discovery -> retrieval adapter -> KOS query surface
  write_path: none
  fallback_posture: read_only
  approval_requirement: none
  evidence_requirement: health_check
  status: planned

- capability_id: gateway.ingress_routing
  integration_mode: mcp_surface
  trust_boundary: governed_external
  read_path: gateway ingress -> sharedbrain control-plane inspection
  write_path: explicit routed call boundary
  fallback_posture: bounded_degrade
  approval_requirement: conditional
  evidence_requirement: audit_log
  status: partial

- capability_id: bos-skill-cli.skill_packaging
  integration_mode: cli_tool
  trust_boundary: external_visible_only
  read_path: cli packaging metadata -> operator review
  write_path: explicit packaging and publish commands
  fallback_posture: planned
  approval_requirement: conditional
  evidence_requirement: health_check
  status: partial
```

- [ ] **Step 2: Run the focused test**

Run: `.venv/bin/python -m pytest tests/unit/test_ecosystem_integration_model.py::test_integration_model_registry_contains_required_entries_and_allowed_values -q --override-ini="addopts=" --timeout=60`

Expected: PASS

- [ ] **Step 3: Commit the registry**

```bash
git add docs/99-internal/05-wip/active/20260524-ecosystem-integration-model.yaml tests/unit/test_ecosystem_integration_model.py
git commit -m "docs(model): add ecosystem integration registry"
```

### Task 3: Add the integration-model companion and route it from active/architecture indexes

**Files:**
- Create: `docs/20-architecture/47-ecosystem-integration-model.md`
- Modify: `docs/99-internal/05-wip/active/README.md`
- Modify: `docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`
- Modify: `docs/20-architecture/README.md`
- Test: `tests/unit/test_ecosystem_integration_model.py`

- [ ] **Step 1: Write the companion doc**

```md
---
Type: LeafNavigator
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Updated: '2026-05-24'
Authority: docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md
Layer: L3
Domain: docs
Summary: Architecture companion for the ecosystem integration model SSOT used by Runtime Console productization.
---

# SharedBrain Ecosystem Integration Model

This document explains how the control plane integrates each capability without collapsing
capability identity, verb semantics, and journey order into one file.
```
```md
Required links inside the doc:
- `20260524-ecosystem-integration-model.yaml`
- `20260524-ecosystem-capability-map.yaml`
- `20260524-ecosystem-control-plane-verbs.yaml`
- `20260524-ecosystem-operator-journey.yaml`
```

- [ ] **Step 2: Wire routers**

```md
# docs/99-internal/05-wip/active/README.md
- Add `20260524-ecosystem-integration-model.yaml` to the active packet routing table and docs list
- Mention integration model in the summary/keywords

# docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md
- Add `20260524-ecosystem-integration-model.yaml` to the route table
- Under `Unified integration model`, point to the new SSOT file

# docs/20-architecture/README.md
- Add `47-ecosystem-integration-model.md` to the route table
- Add it to the validation block and document list
```

- [ ] **Step 3: Run tests and doc validation**

Run:

```bash
.venv/bin/python -m pytest tests/unit/test_ecosystem_integration_model.py -q --override-ini="addopts=" --timeout=60
.venv/bin/python organs/D-Logos/organs/context_compiler.py --validate docs/20-architecture/47-ecosystem-integration-model.md
.venv/bin/python organs/D-Logos/organs/context_compiler.py --validate docs/99-internal/05-wip/active/README.md
.venv/bin/python organs/D-Logos/organs/context_compiler.py --validate docs/20-architecture/README.md
```

Expected: PASS + valid navigators

- [ ] **Step 4: Commit**

```bash
git add docs/20-architecture/47-ecosystem-integration-model.md docs/99-internal/05-wip/active/README.md docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md docs/20-architecture/README.md tests/unit/test_ecosystem_integration_model.py
git commit -m "docs(architecture): add integration model core"
```

### Task 4: Run the focused integration-model verification slice

**Files:**
- Verify: `docs/99-internal/05-wip/active/20260524-ecosystem-integration-model.yaml`
- Verify: `docs/20-architecture/47-ecosystem-integration-model.md`
- Verify: `docs/99-internal/05-wip/active/README.md`
- Verify: `docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`
- Verify: `docs/20-architecture/README.md`
- Verify: `tests/unit/test_ecosystem_integration_model.py`

- [ ] **Step 1: Run the integration-model and existing SSOT guard suite**

Run:

```bash
.venv/bin/python -m pytest \
  tests/unit/test_ecosystem_integration_model.py \
  tests/unit/test_ecosystem_capability_map.py \
  tests/unit/test_control_plane_verbs_taxonomy.py \
  tests/unit/test_operator_journey_model.py \
  tests/unit/test_ecosystem_control_plane_positioning.py \
  -q --override-ini="addopts=" --timeout=60
```

Expected: PASS

- [ ] **Step 2: Run doc and repo gates**

Run:

```bash
.venv/bin/python organs/D-Logos/organs/context_compiler.py --validate docs/20-architecture/47-ecosystem-integration-model.md
bash -o pipefail -c 'ruff check . 2>&1 | grep -v E902'
.venv/bin/python bin/metadata_audit.py --strict
```

Expected: all green

- [ ] **Step 3: Commit if verification required a cleanup edit**

```bash
git status --short
# If no files changed during verification, do not create another commit.
# If one cleanup edit was needed:
git add <touched-files>
git commit -m "chore(docs): finalize integration model core"
```
