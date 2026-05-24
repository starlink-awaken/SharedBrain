# SharedBrain Ecosystem Control Plane Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Reposition SharedBrain as the Workspace ecosystem control plane, align its public/runtime architecture language, and define the next phase around Agent OS Runtime Console productization.

**Architecture:** Treat SharedBrain as the authoritative runtime kernel and control plane, while sibling projects remain external substrates, services, registries, and method engines. Implement the repositioning through docs-first truth alignment, explicit guard tests, and governance-surface updates so product language, architecture language, and next-phase program language converge before runtime feature work starts.

**Tech Stack:** Markdown navigators, Python unit tests (`pytest`), GitHub Actions YAML, `context_compiler`, existing docs quality gates

---

### Task 1: Add a failing positioning-alignment guard

**Files:**
- Create: `tests/unit/test_ecosystem_control_plane_positioning.py`
- Read: `README.md`
- Read: `PRODUCT_ARCHITECTURE.md`
- Read: `docs/superpowers/specs/2026-05-24-sharedbrain-ecosystem-control-plane-design.md`

- [ ] **Step 1: Write the failing test**

```python
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def test_sharedbrain_entry_docs_adopt_ecosystem_control_plane_positioning() -> None:
    readme = (PROJECT_ROOT / "README.md").read_text(encoding="utf-8")
    product_arch = (PROJECT_ROOT / "PRODUCT_ARCHITECTURE.md").read_text(encoding="utf-8")

    assert "Workspace ecosystem control plane" in readme
    assert "Agent OS Runtime Console" in readme
    assert "DigitalBrainOS" in product_arch
    assert "KOS" in product_arch
    assert "Agora" in product_arch
    assert "agentmesh" in product_arch
    assert "MetaOS" in product_arch
    assert "eCOS" in product_arch
    assert "Forge" in product_arch
    assert "bos-skill-cli" in product_arch
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/unit/test_ecosystem_control_plane_positioning.py -q --override-ini="addopts="`

Expected: FAIL because `README.md` / `PRODUCT_ARCHITECTURE.md` do not yet contain the approved positioning vocabulary and sibling-project role map.

- [ ] **Step 3: Write minimal documentation updates**

```md
# README.md
- Add one short positioning paragraph near the overview/docs section:
  "SharedBrain is the Workspace ecosystem control plane: the runtime kernel,
  governance layer, and operator-facing console that coordinates external
  substrates such as KOS, Agora, gateway, agentmesh, MetaOS, eCOS, Forge,
  and bos-skill-cli."
- Add one line naming `Agent OS Runtime Console` as the primary flagship surface.

# PRODUCT_ARCHITECTURE.md
- Replace the current generic product framing with a role-map section:
  - DigitalBrainOS = strategic umbrella
  - SharedBrain = runtime kernel + control plane
  - KOS = knowledge substrate
  - Agora / gateway = service convergence and ingress
  - agentmesh = scheduling substrate
  - MetaOS / eCOS = cognitive-method systems
  - Forge / bos-skill-cli = tool / skill asset systems
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m pytest tests/unit/test_ecosystem_control_plane_positioning.py -q --override-ini="addopts="`

Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add tests/unit/test_ecosystem_control_plane_positioning.py README.md PRODUCT_ARCHITECTURE.md
git commit -m "docs(product): position sharedbrain as ecosystem control plane"
```

### Task 2: Materialize the architecture-layer companion doc

**Files:**
- Create: `docs/20-architecture/43-ecosystem-control-plane-model.md`
- Modify: `docs/20-architecture/README.md`
- Modify: `tests/unit/test_ecosystem_control_plane_positioning.py`

- [ ] **Step 1: Extend the failing test for the architecture companion**

```python
def test_ecosystem_control_plane_architecture_doc_exists_and_routes_correctly() -> None:
    architecture_doc = (
        PROJECT_ROOT / "docs/20-architecture/43-ecosystem-control-plane-model.md"
    ).read_text(encoding="utf-8")
    architecture_index = (PROJECT_ROOT / "docs/20-architecture/README.md").read_text(
        encoding="utf-8"
    )

    assert "SharedBrain Ecosystem Control Plane Model" in architecture_doc
    assert "External capability substrates" in architecture_doc
    assert "SharedBrain runtime kernel" in architecture_doc
    assert "Agent OS Runtime Console" in architecture_doc
    assert "43-ecosystem-control-plane-model.md" in architecture_index
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/unit/test_ecosystem_control_plane_positioning.py -q --override-ini="addopts="`

Expected: FAIL because the new architecture companion doc and index route do not yet exist.

- [ ] **Step 3: Write the minimal architecture doc and index link**

```md
# docs/20-architecture/43-ecosystem-control-plane-model.md
- Use standard navigator frontmatter + required sections
- Explain the four-layer product model:
  - External capability substrates
  - SharedBrain runtime kernel
  - SharedBrain control plane
  - Product surfaces
- Include the approved ecosystem role map and the "integration-first over merger-first" rule

# docs/20-architecture/README.md
- Add a route entry for `43-ecosystem-control-plane-model.md`
- Describe it as the product/ecosystem control-plane companion to the current runtime architecture packet
```

- [ ] **Step 4: Run test and doc validation**

Run:

```bash
python3 -m pytest tests/unit/test_ecosystem_control_plane_positioning.py -q --override-ini="addopts="
python3 organs/D-Logos/organs/context_compiler.py --validate docs/20-architecture/43-ecosystem-control-plane-model.md
```

Expected: PASS + valid navigator

- [ ] **Step 5: Commit**

```bash
git add docs/20-architecture/43-ecosystem-control-plane-model.md docs/20-architecture/README.md tests/unit/test_ecosystem_control_plane_positioning.py
git commit -m "docs(architecture): add ecosystem control plane model"
```

### Task 3: Define the next-phase active program around runtime console productization

**Files:**
- Create: `docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`
- Modify: `README.md`
- Modify: `tests/unit/test_ecosystem_control_plane_positioning.py`

- [ ] **Step 1: Extend the failing test for the active program pointer**

```python
def test_runtime_console_productization_program_is_the_active_next_phase() -> None:
    readme = (PROJECT_ROOT / "README.md").read_text(encoding="utf-8")
    active_program = (
        PROJECT_ROOT / "docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md"
    ).read_text(encoding="utf-8")

    assert "20260524-ecosystem-control-plane-program.md" in readme
    assert "Runtime Console Productization for Ecosystem Control Plane" in active_program
    assert "Unified capability map" in active_program
    assert "Unified control-plane verbs" in active_program
    assert "Unified operator journey" in active_program
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/unit/test_ecosystem_control_plane_positioning.py -q --override-ini="addopts="`

Expected: FAIL because the new active program doc and README pointer do not yet exist.

- [ ] **Step 3: Write the active program doc**

```md
# docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md
- Use navigator frontmatter + required sections
- Define the phase title exactly as:
  "Runtime Console Productization for Ecosystem Control Plane"
- Include the 5 approved goals:
  - Unified capability map
  - Unified control-plane verbs
  - Unified integration model
  - Unified operator journey
  - Unified architecture vocabulary
- Add a short out-of-scope section:
  - no everything-app expansion
  - no forced repo merger
  - no multiple flagship surfaces in this phase

# README.md
- Update the "当前主线实施项目" link to point at the new active program doc
```

- [ ] **Step 4: Run test and active-doc validation**

Run:

```bash
python3 -m pytest tests/unit/test_ecosystem_control_plane_positioning.py -q --override-ini="addopts="
python3 organs/D-Logos/organs/context_compiler.py --validate docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md
```

Expected: PASS + valid navigator

- [ ] **Step 5: Commit**

```bash
git add README.md docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md tests/unit/test_ecosystem_control_plane_positioning.py
git commit -m "docs(plan): define ecosystem control plane phase"
```

### Task 4: Align governance artifacts with the new control-plane vocabulary

**Files:**
- Modify: `.github/PULL_REQUEST_TEMPLATE.md`
- Modify: `.github/workflows/architecture-governance.yml`
- Modify: `tests/unit/test_ci_config_gates.py`
- Modify: `tests/unit/test_ecosystem_control_plane_positioning.py`

- [ ] **Step 1: Add failing governance assertions**

```python
def test_architecture_governance_artifacts_reference_ecosystem_control_plane_program() -> None:
    pr_template = (PROJECT_ROOT / ".github/PULL_REQUEST_TEMPLATE.md").read_text(encoding="utf-8")
    workflow = (
        PROJECT_ROOT / ".github/workflows/architecture-governance.yml"
    ).read_text(encoding="utf-8")

    assert "ecosystem control plane" in pr_template.lower()
    assert "Agent OS Runtime Console" in pr_template
    assert "20260524-ecosystem-control-plane-program.md" in workflow
```
```python
def test_architecture_governance_workflow_validates_current_active_program() -> None:
    workflow = (
        PROJECT_ROOT / ".github/workflows/architecture-governance.yml"
    ).read_text(encoding="utf-8")

    assert "python organs/D-Logos/organs/context_compiler.py --validate docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md" in workflow
```

- [ ] **Step 2: Run tests to verify they fail**

Run:

```bash
python3 -m pytest tests/unit/test_ecosystem_control_plane_positioning.py tests/unit/test_ci_config_gates.py -q --override-ini="addopts="
```

Expected: FAIL because the governance artifacts still point to the older runtime vocabulary only.

- [ ] **Step 3: Write the minimal governance updates**

```md
# .github/PULL_REQUEST_TEMPLATE.md
- Add a short note under Architecture Impact that asks whether the change affects:
  - SharedBrain as ecosystem control plane
  - Agent OS Runtime Console
  - external substrate / service / registry classification

# .github/workflows/architecture-governance.yml
- Add validation for:
  docs/20-architecture/43-ecosystem-control-plane-model.md
  docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md
- Keep existing HIVE-CONTINUUM validation, but add the new control-plane companion docs to the same gate
```

- [ ] **Step 4: Run focused gates**

Run:

```bash
python3 -m pytest tests/unit/test_ecosystem_control_plane_positioning.py tests/unit/test_ci_config_gates.py -q --override-ini="addopts="
python3 organs/D-Logos/organs/context_compiler.py --validate docs/20-architecture/43-ecosystem-control-plane-model.md
python3 organs/D-Logos/organs/context_compiler.py --validate docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md
```

Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add .github/PULL_REQUEST_TEMPLATE.md .github/workflows/architecture-governance.yml tests/unit/test_ci_config_gates.py tests/unit/test_ecosystem_control_plane_positioning.py
git commit -m "chore(governance): wire ecosystem control plane vocabulary"
```

### Task 5: Run end-to-end documentation and governance verification

**Files:**
- Modify: none expected
- Verify: `README.md`
- Verify: `PRODUCT_ARCHITECTURE.md`
- Verify: `docs/20-architecture/43-ecosystem-control-plane-model.md`
- Verify: `docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`
- Verify: `.github/PULL_REQUEST_TEMPLATE.md`
- Verify: `.github/workflows/architecture-governance.yml`
- Verify: `tests/unit/test_ecosystem_control_plane_positioning.py`
- Verify: `tests/unit/test_public_docs_quality.py`
- Verify: `tests/unit/test_ci_config_gates.py`

- [ ] **Step 1: Run the positioning and public-doc focused suite**

Run:

```bash
python3 -m pytest \
  tests/unit/test_ecosystem_control_plane_positioning.py \
  tests/unit/test_public_docs_quality.py \
  tests/unit/test_ci_config_gates.py \
  -q --override-ini="addopts=" --timeout=60
```

Expected: PASS

- [ ] **Step 2: Run document validation**

Run:

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/20-architecture/43-ecosystem-control-plane-model.md
python3 organs/D-Logos/organs/context_compiler.py --validate docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md
```

Expected: both valid

- [ ] **Step 3: Run the repository governance gate slice**

Run:

```bash
bash -o pipefail -c 'ruff check . 2>&1 | grep -v E902'
python3 bin/metadata_audit.py --strict
python3 -m pytest tests/unit/test_ci_config_gates.py -q --override-ini="addopts=" --timeout=60
```

Expected: all green

- [ ] **Step 4: Review spec coverage against implementation output**

```md
Checklist:
- README and PRODUCT_ARCHITECTURE now identify SharedBrain as ecosystem control plane
- New architecture companion doc exists and is linked
- New active program doc exists and is linked
- PR template and governance workflow mention the new control-plane vocabulary
- The next phase is explicitly Agent OS Runtime Console productization
```

- [ ] **Step 5: Commit**

```bash
git status --short
# If verification only, no commit is needed here.
# If a final cleanup edit was required, commit it with:
git add <touched-files>
git commit -m "chore(docs): finalize ecosystem control plane alignment"
```
