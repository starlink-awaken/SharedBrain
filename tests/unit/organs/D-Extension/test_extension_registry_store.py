# ---
# domain: D-Extension
# layer: test
# status: active
# ---
from __future__ import annotations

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
