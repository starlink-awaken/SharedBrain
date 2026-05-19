from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Validate the role/ecosystem packaging truth artifact and governance registry hook-up.
Authority: docs/AGENTS.md
---
"""

import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ARTIFACT_PATH = PROJECT_ROOT / "docs/04-releases/_truth/role-ecosystem-packaging.json"
REGISTRY_PATH = PROJECT_ROOT / "docs/04-releases/_maturity/registry.json"
ALLOWED_MATURITY = {"core", "mature", "usable-but-narrow", "emerging", "experimental"}


def test_role_ecosystem_packaging_truth_artifact_has_expected_shape() -> None:
    payload = json.loads(ARTIFACT_PATH.read_text(encoding="utf-8"))

    assert payload["artifact"] == "role-ecosystem-packaging"
    assert payload["version"] == 1

    roles = payload["roles"]
    assert set(roles.keys()) == {"operator", "builder", "governance", "knowledge"}

    for role_name, role_payload in roles.items():
        assert role_payload["capabilities"], role_name
        assert role_payload["command_surfaces"], role_name

    ecosystems = payload["ecosystem_surfaces"]
    assert set(ecosystems.keys()) == {"plugin", "mcp"}
    for surface_name, surface_payload in ecosystems.items():
        assert surface_payload["maturity"] in ALLOWED_MATURITY, surface_name
        assert surface_payload["rollout_policy"], surface_name
        assert surface_payload["command_surfaces"], surface_name


def test_role_ecosystem_packaging_truth_artifact_is_registered_in_maturity_registry() -> None:
    registry = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))

    assert any(
        entry["surface"] == "release-role-ecosystem-packaging-truth"
        and entry["truth_source"] == "docs/04-releases/_truth/role-ecosystem-packaging.json"
        and entry["maturity"] == "core"
        for entry in registry["entries"]
    )
