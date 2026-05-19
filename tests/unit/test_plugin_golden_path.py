from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Prime"
Layer: tests/unit
Summary: >
  Docs-quality test that freezes the canonical plugin golden path so a builder
  can identify the entrypoint, starter/sample shape, smoke-validation command(s),
  rollback route, readiness cues, and proof artifacts in one bounded packet.
  Also validates that plugin is clearly labelled as ecosystem growth, not runtime core.
Authority: docs/AGENTS.md
---
"""

# =============================================================================
# Plugin Golden Path — docs-quality gate
#
# All six golden-path elements must be resolvable from the two primary truth
# artifacts.  This test is intentionally strict so that any future edits that
# drop a required key will be caught immediately.
# =============================================================================

import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

_LIFECYCLE_JSON = (
    PROJECT_ROOT / "docs/04-releases/_truth/plugin-lifecycle-productization.json"
)
_JOURNEYS_JSON = (
    PROJECT_ROOT / "docs/04-releases/_truth/ecosystem-supported-journeys.json"
)
_OPERATOR_READINESS_JSON = (
    PROJECT_ROOT / "docs/04-releases/_truth/ecosystem-operator-readiness.json"
)
_PLUGIN_MIGRATION_MD = (
    PROJECT_ROOT / "docs/02-developers/04-plugin-dev/plugin-migration.md"
)

# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------


def _lifecycle() -> dict:
    return json.loads(_LIFECYCLE_JSON.read_text(encoding="utf-8"))


def _journeys() -> dict:
    return json.loads(_JOURNEYS_JSON.read_text(encoding="utf-8"))


def _plugin_journey() -> dict:
    journeys = _journeys()
    matches = [j for j in journeys["journeys"] if j["surface"] == "plugin"]
    assert matches, "No plugin journey found in ecosystem-supported-journeys.json"
    return matches[0]


def _migration_text() -> str:
    return _PLUGIN_MIGRATION_MD.read_text(encoding="utf-8")


# ---------------------------------------------------------------------------
# 1. Canonical entrypoint
# ---------------------------------------------------------------------------


def test_lifecycle_golden_path_has_canonical_entrypoint() -> None:
    """plugin-lifecycle-productization.json must name the builder entrypoint."""
    gp = _lifecycle()["golden_path"]
    ep = gp["canonical_entrypoint"]
    assert ep, "canonical_entrypoint must be non-empty"
    assert ep.endswith(".md"), f"canonical_entrypoint should be a markdown file, got: {ep}"
    # The file must actually exist
    assert (PROJECT_ROOT / ep).is_file(), f"canonical_entrypoint {ep!r} does not exist"


def test_journey_entrypoint_matches_golden_path_entrypoint() -> None:
    """The journey entrypoint must agree with the lifecycle golden_path entrypoint."""
    journey_ep = _plugin_journey()["entrypoint"]
    lifecycle_ep = _lifecycle()["golden_path"]["canonical_entrypoint"]
    assert journey_ep == lifecycle_ep, (
        f"Journey entrypoint {journey_ep!r} differs from "
        f"lifecycle golden_path entrypoint {lifecycle_ep!r}"
    )


# ---------------------------------------------------------------------------
# 2. Starter / sample reference
# ---------------------------------------------------------------------------


def test_lifecycle_golden_path_has_starter_sample_ref() -> None:
    """A concrete starter/sample location must be declared in the golden_path."""
    gp = _lifecycle()["golden_path"]
    ref = gp["starter_sample_ref"]
    assert ref, "starter_sample_ref must be non-empty"
    assert (PROJECT_ROOT / ref).exists(), (
        f"starter_sample_ref {ref!r} does not exist in the repository"
    )


def test_journey_has_starter_sample_ref() -> None:
    """Plugin journey in ecosystem-supported-journeys.json must carry starter_sample_ref."""
    pj = _plugin_journey()
    assert "starter_sample_ref" in pj, (
        "Plugin journey is missing 'starter_sample_ref' field"
    )
    assert pj["starter_sample_ref"], "starter_sample_ref must be non-empty"


# ---------------------------------------------------------------------------
# 3. Smoke validation command(s)
# ---------------------------------------------------------------------------


def test_lifecycle_golden_path_has_smoke_commands() -> None:
    """At least one smoke command must be listed in the golden_path."""
    gp = _lifecycle()["golden_path"]
    cmds = gp["smoke_commands"]
    assert isinstance(cmds, list) and len(cmds) >= 1, (
        "smoke_commands must be a non-empty list"
    )
    for cmd in cmds:
        assert isinstance(cmd, str) and cmd.strip(), (
            f"Every smoke command must be a non-empty string, got: {cmd!r}"
        )


def test_journey_has_smoke_commands() -> None:
    """Plugin journey must carry at least one smoke command."""
    pj = _plugin_journey()
    assert "smoke_commands" in pj, "Plugin journey is missing 'smoke_commands' field"
    cmds = pj["smoke_commands"]
    assert isinstance(cmds, list) and len(cmds) >= 1, (
        "smoke_commands must be a non-empty list"
    )


def test_migration_doc_smoke_commands_section_present() -> None:
    """plugin-migration.md must contain a ## Plugin Golden Path section with smoke cmds."""
    text = _migration_text()
    assert "## Plugin Golden Path" in text, (
        "plugin-migration.md is missing a '## Plugin Golden Path' section"
    )


# ---------------------------------------------------------------------------
# 4. Rollback / fail-close path
# ---------------------------------------------------------------------------


def test_lifecycle_golden_path_has_rollback_ref() -> None:
    """The golden_path must reference the rollback runbook."""
    gp = _lifecycle()["golden_path"]
    rollback_ref = gp["rollback_ref"]
    assert rollback_ref, "rollback_ref must be non-empty"
    # Strip anchor (#...) to check file existence
    ref_file = rollback_ref.split("#")[0]
    assert (PROJECT_ROOT / ref_file).is_file(), (
        f"rollback_ref file {ref_file!r} does not exist"
    )


def test_journey_has_fallback_target() -> None:
    """Plugin journey must declare a fallback_target (already required; this freezes it)."""
    pj = _plugin_journey()
    assert pj.get("fallback_target"), "Plugin journey must have a non-empty fallback_target"
    assert "core" in pj["fallback_target"].lower() or "task" in pj["fallback_target"].lower(), (
        "fallback_target must reference the core task/call route"
    )


# ---------------------------------------------------------------------------
# 5. Readiness / proof references
# ---------------------------------------------------------------------------


def test_lifecycle_golden_path_has_readiness_ref() -> None:
    """The golden_path must reference a governance/readiness doc."""
    gp = _lifecycle()["golden_path"]
    readiness_ref = gp["readiness_ref"]
    assert readiness_ref, "readiness_ref must be non-empty"
    ref_file = readiness_ref.split("#")[0]
    assert (PROJECT_ROOT / ref_file).is_file(), (
        f"readiness_ref file {ref_file!r} does not exist"
    )


def test_lifecycle_golden_path_has_proof_artifacts() -> None:
    """The golden_path must list at least one proof artifact that exists."""
    gp = _lifecycle()["golden_path"]
    artifacts = gp["proof_artifacts"]
    assert isinstance(artifacts, list) and len(artifacts) >= 1, (
        "proof_artifacts must be a non-empty list"
    )
    for artifact in artifacts:
        assert (PROJECT_ROOT / artifact).exists(), (
            f"proof_artifact {artifact!r} does not exist"
        )


def test_journey_has_proof_artifacts() -> None:
    """Plugin journey in ecosystem-supported-journeys.json must list proof_artifacts."""
    pj = _plugin_journey()
    assert pj.get("proof_artifacts"), "Plugin journey must have non-empty proof_artifacts"


def test_operator_readiness_has_plugin_surface_record() -> None:
    readiness = json.loads(_OPERATOR_READINESS_JSON.read_text(encoding="utf-8"))
    plugin = readiness.get("surfaces", {}).get("plugin")

    assert plugin is not None, "ecosystem-operator-readiness.json must define surfaces.plugin"
    assert plugin["journey_id"] == "plugin-min-supported-journey"
    assert plugin["operator_runbook"]


# ---------------------------------------------------------------------------
# 6. Plugin is ecosystem growth, not runtime core
# ---------------------------------------------------------------------------


def test_lifecycle_golden_path_has_ecosystem_boundary_note() -> None:
    """golden_path must carry an ecosystem_boundary field distinguishing plugin from core."""
    gp = _lifecycle()["golden_path"]
    note = gp["ecosystem_boundary"]
    assert note, "ecosystem_boundary must be non-empty"
    assert "core" in note.lower(), (
        "ecosystem_boundary should reference the runtime core path"
    )
    assert "plugin" in note.lower() or "ecosystem" in note.lower(), (
        "ecosystem_boundary should reference plugin/ecosystem growth"
    )


def test_migration_doc_has_ecosystem_boundary_notice() -> None:
    """plugin-migration.md must contain the ecosystem boundary notice."""
    text = _migration_text()
    assert "ecosystem growth" in text.lower() or "ecosystem boundary" in text.lower(), (
        "plugin-migration.md must state plugin is ecosystem growth, not baseline core"
    )
    assert "runtime core" in text.lower(), (
        "plugin-migration.md must reference the runtime core default path"
    )


def test_migration_doc_core_path_not_described_as_plugin() -> None:
    """The runtime core default path must not be conflated with plugin in the doc."""
    text = _migration_text()
    # The boundary notice paragraph must exist
    assert (
        "CLI -> daemon" in text or "CLI->daemon" in text
    ), "plugin-migration.md must state the runtime core path explicitly"
    # Must not say 'plugin is core' or 'plugin is the default path'
    lower = text.lower()
    assert "plugin is the default" not in lower, (
        "plugin-migration.md must not describe plugin as 'the default path'"
    )
    assert "plugin is runtime core" not in lower, (
        "plugin-migration.md must not describe plugin as 'runtime core'"
    )


# ---------------------------------------------------------------------------
# Cross-reference: lifecycle machine_contracts still intact
# ---------------------------------------------------------------------------


def test_lifecycle_machine_contracts_developer_guide_still_present() -> None:
    """The existing machine_contracts block must still reference the developer guide."""
    mc = _lifecycle().get("machine_contracts", {})
    dg = mc.get("developer_guide", "")
    assert dg.endswith(".md"), (
        "machine_contracts.developer_guide must reference a markdown file"
    )
    assert (PROJECT_ROOT / dg).is_file(), (
        f"machine_contracts.developer_guide {dg!r} does not exist"
    )
