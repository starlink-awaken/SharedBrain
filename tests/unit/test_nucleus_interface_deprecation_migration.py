from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Copilot"
Layer: tests/unit
Summary: Regression coverage for external imports migrated off nucleus.interfaces.
Authority: tests/unit/AGENTS.md
---
"""

import sys
import warnings
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[2]
_LIVE_REFERENCE_SCAN_ROOTS = (
    Path("bin"),
    Path("organs"),
    Path("scripts"),
    Path("workflows"),
    Path("conductor"),
    Path("plugins"),
    Path("sdk"),
    Path("ui"),
    Path("docs/01-users"),
    Path("docs/02-developers"),
    Path("docs/50-reference"),
    Path("docs/60-api"),
    Path("tests/integration"),
    Path("tests/unit"),
)
_LIVE_REFERENCE_SCAN_SUFFIXES = (".py", ".md", ".yaml", ".yml")
_ALLOWED_LIVE_SURFACE_LEGACY_REFERENCE_FILES = {
    Path("bin/devtools/cleanup/cleanup_config.yaml"),
    Path("bin/devtools/hooks/check_import_layer_isolation.py"),
    Path("bin/validate_layer_isolation.py"),
    Path("docs/02-developers/04-plugin-dev/plugin-migration.md"),
    Path("tests/integration/conftest_wave3.py"),
    Path("tests/integration/test_error_serialization.py"),
    Path("tests/integration/test_plugin_e2e.py"),
    Path("tests/unit/bin/test_cli_import_hygiene.py"),
    Path("tests/unit/bin/test_validate_layer_isolation_contract.py"),
    Path("tests/unit/organs/D-Economy/test_economy_integration.py"),
    Path("tests/unit/organs/D-Execution/conftest.py"),
    Path("tests/unit/organs/D-Execution/test_conftest_exception_governance.py"),
    Path("tests/unit/organs/D-Monitoring/test_prometheus_bridge.py"),
    Path("tests/unit/test_architecture_guardrail_waivers.py"),
    Path("tests/unit/test_ci_config_gates.py"),
    Path("tests/unit/test_execution_unit_bootstrap_hygiene.py"),
    Path("tests/unit/test_m10_structured_error.py"),
    Path("tests/unit/test_m5_plugin_system.py"),
    Path("tests/unit/test_m9_conventions.py"),
    Path("tests/unit/test_nucleus_interface_deprecation_migration.py"),
}
_MIGRATE_NOW_LEGACY_SNIPPETS = {
    "tests/integration/test_e2e_mode_scenarios.py": (
        '_import("nucleus.interfaces.possession")',
        '_import("nucleus.interfaces.swarm")',
    ),
    "tests/unit/nucleus/interfaces/test_control_plane_contract_typing_slice_c.py": (
        "from nucleus.interfaces.contracts.control_plane_events import EventEnvelopeRequired",
        "from nucleus.interfaces.contracts.control_plane_messaging import (",
        "from nucleus.interfaces.contracts.control_plane_work_items import (",
    ),
    "tests/unit/test_role_registry.py": (
        "import nucleus.interfaces.role_registry as mod",
    ),
    "docs/01-users/03-guides/extension-dev.md": (
        "from nucleus.interfaces.synapse import MessageEnvelope",
    ),
    "docs/02-developers/04-plugin-dev/extension-dev.md": (
        "from nucleus.interfaces.synapse import MessageEnvelope",
    ),
    "docs/02-developers/04-plugin-dev/plugin-migration.md": (
        "from nucleus.interfaces.plugin import BosPlugin",
        "from nucleus.interfaces.worker import ISynapseWorker, MessageEnvelope, Receipt",
    ),
    "docs/02-developers/03-api/67-memory-api-reference.md": (
        "from nucleus.interfaces.uri_router import get_uri_router",
    ),
    "docs/02-developers/05-reference/51-developer-guide.md": (
        "from nucleus.interfaces.synapse import MessageEnvelope",
        "from nucleus.interfaces.synapse import VALID_TYPES",
    ),
    "docs/50-reference/51-developer-guide.md": (
        "from nucleus.interfaces.synapse import MessageEnvelope",
        "from nucleus.interfaces.synapse import VALID_TYPES",
    ),
    "docs/60-api/67-memory-api-reference.md": (
        "from nucleus.interfaces.uri_router import get_uri_router",
    ),
}


def test_verify_eu_preallocation_main_avoids_nucleus_interfaces_deprecation_warning() -> None:
    sys.modules.pop("nucleus.interfaces.synapse", None)
    sys.modules.pop("nucleus.interfaces", None)

    import scripts.verify_eu_preallocation as mod

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", DeprecationWarning)
        mod.main()

    messages = [
        str(warning.message)
        for warning in caught
        if issubclass(warning.category, DeprecationWarning)
    ]
    assert all("nucleus.interfaces is deprecated" not in message for message in messages), messages


def test_live_surfaces_only_reference_legacy_nucleus_interfaces_in_allowlisted_files() -> None:
    actual = set()

    for relative_root in _LIVE_REFERENCE_SCAN_ROOTS:
        root = _PROJECT_ROOT / relative_root
        if not root.exists():
            continue

        for path in root.rglob("*"):
            if not path.is_file() or path.suffix not in _LIVE_REFERENCE_SCAN_SUFFIXES:
                continue
            relative_path = path.relative_to(_PROJECT_ROOT)
            if relative_path.parts[:2] == ("tests", "unit") and relative_path.parts[2:4] == (
                "nucleus",
                "interfaces",
            ):
                continue
            if "nucleus.interfaces" in path.read_text(encoding="utf-8"):
                actual.add(relative_path)

    assert actual == _ALLOWED_LIVE_SURFACE_LEGACY_REFERENCE_FILES


def test_migrate_now_inventory_targets_no_longer_reference_legacy_nucleus_interfaces() -> None:
    violations: list[str] = []

    for relative_path, legacy_snippets in _MIGRATE_NOW_LEGACY_SNIPPETS.items():
        content = (_PROJECT_ROOT / relative_path).read_text(encoding="utf-8")
        for legacy_snippet in legacy_snippets:
            if legacy_snippet in content:
                violations.append(f"{relative_path}: {legacy_snippet}")

    assert violations == []
