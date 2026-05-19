from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Extension Registry Store ≡ Test
# 内涵 ≝ {Test, Extension, Registry, Store}
# 外延 ≝ {e | e ∈ D-Extension ∧ implements(e, TestExtensionRegistryStore)}
# 功能 ⊢ {Test_Extension, Extension_Registry, Registry_Init}
# =============================================================================

# ---
# domain: D-Extension
# layer: test
# status: active
# ---

import json
from pathlib import Path

from organs.D_Execution.organs.extension_manager import (
    ExtensionSource,
    ExtensionState,
    InstalledExtension,
)
from organs.D_Extension.organs.core.extension_registry_store import ExtensionRegistryStore


def test_extension_registry_store_roundtrip_preserves_installed_extension(tmp_path: Path) -> None:
    registry_file = tmp_path / "registry.json"
    store = ExtensionRegistryStore(registry_file)
    expected = InstalledExtension(
        id="demo-extension",
        name="Demo Extension",
        version="1.2.3",
        source=ExtensionSource.LOCAL,
        source_ref="local:/tmp/demo-extension",
        state=ExtensionState.ACTIVE,
        install_path=Path("config/extensions/demo-extension"),
        author="@Prime",
        description="demo",
        capabilities=["demo.run"],
        tags=["demo"],
        eu_cost=1.5,
        owner_id="@Prime",
        parent_node_id="cockpit-root",
        run_mode="collective",
        risk_tier="standard",
        governance_scope="demo",
        tool_permissions=["read"],
        memory_mounts=["shared:demo"],
    )

    store.save({expected.id: expected})
    loaded = store.load()

    assert list(loaded) == [expected.id]
    restored = loaded[expected.id]
    assert restored.id == expected.id
    assert restored.source is ExtensionSource.LOCAL
    assert restored.state is ExtensionState.ACTIVE
    assert restored.install_path == expected.install_path
    assert restored.tool_permissions == ["read"]
    assert restored.memory_mounts == ["shared:demo"]


def test_extension_registry_store_normalizes_invalid_governance_fields(tmp_path: Path) -> None:
    registry_file = tmp_path / "registry.json"
    registry_file.write_text(
        json.dumps(
            {
                "extensions": [
                    {
                        "id": "demo-extension",
                        "name": "Demo Extension",
                        "version": "1.2.3",
                        "source": "local",
                        "source_ref": "local:/tmp/demo-extension",
                        "state": "installed",
                        "install_path": "config/extensions/demo-extension",
                        "run_mode": {"bad": "shape"},
                        "risk_tier": "UNKNOWN-TIER",
                        "governance_scope": ["invalid"],
                        "tool_permissions": "read",
                        "memory_mounts": {"mount": "shared:demo"},
                    }
                ]
            }
        ),
        encoding="utf-8",
    )
    store = ExtensionRegistryStore(registry_file)

    loaded = store.load()

    restored = loaded["demo-extension"]
    assert restored.run_mode == "collective"
    assert restored.risk_tier == "standard"
    assert restored.governance_scope == ""
    assert restored.tool_permissions == []
    assert restored.memory_mounts == []


def test_extension_registry_store_skips_malformed_entries_and_keeps_valid_ones(tmp_path: Path) -> None:
    registry_file = tmp_path / "registry.json"
    registry_file.write_text(
        json.dumps(
            {
                "extensions": [
                    "invalid-entry",
                    {
                        "id": "bad-ext",
                        "name": "Bad",
                        "version": "1.0.0",
                        "source": "local",
                        "source_ref": "local:/tmp/bad",
                        "state": "installed",
                    },
                    {
                        "id": "good-ext",
                        "name": "Good Extension",
                        "version": "1.2.3",
                        "source": "local",
                        "source_ref": "local:/tmp/good",
                        "state": "installed",
                        "install_path": "config/extensions/good-ext",
                    },
                ]
            }
        ),
        encoding="utf-8",
    )
    store = ExtensionRegistryStore(registry_file)

    loaded = store.load()

    assert list(loaded) == ["good-ext"]


def test_extension_registry_store_normalizes_schema_boundaries_for_lists_and_numbers(tmp_path: Path) -> None:
    registry_file = tmp_path / "registry.json"
    registry_file.write_text(
        json.dumps(
            {
                "extensions": [
                    {
                        "id": "demo-extension",
                        "name": "Demo Extension",
                        "version": "1.2.3",
                        "source": "local",
                        "source_ref": "local:/tmp/demo-extension",
                        "state": "installed",
                        "install_path": "config/extensions/demo-extension",
                        "capabilities": "not-a-list",
                        "tags": {"bad": "shape"},
                        "eu_cost": "12.5",
                        "current_eu_spent": "4.2",
                        "total_invocations": "7",
                        "updated_at": "bad-timestamp",
                    }
                ]
            }
        ),
        encoding="utf-8",
    )
    store = ExtensionRegistryStore(registry_file)

    loaded = store.load()

    restored = loaded["demo-extension"]
    assert restored.capabilities == []
    assert restored.tags == []
    assert restored.eu_cost == 12.5
    assert restored.current_eu_spent == 4.2
    assert restored.total_invocations == 7
    assert restored.updated_at is None
