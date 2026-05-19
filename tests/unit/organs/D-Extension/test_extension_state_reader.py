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
# Test Extension State Reader ≡ Test
# 内涵 ≝ {Test, Extension, State, Reader}
# 外延 ≝ {e | e ∈ D-Extension ∧ implements(e, TestExtensionStateReader)}
# 功能 ⊢ {Test_Extension, Extension_State, State_Init}
# =============================================================================

# ---
# domain: D-Extension
# layer: test
# status: active
# ---

from pathlib import Path
from unittest.mock import MagicMock

from organs.D_Extension.organs.core.extension_manager import (
    ExtensionSource,
    ExtensionState,
    InstalledExtension,
)
from organs.D_Extension.organs.core.extension_state_reader import ExtensionStateReader


def _make_extension(
    extension_id: str,
    *,
    capabilities: list[str] | None = None,
    tags: list[str] | None = None,
    current_eu_spent: float = 0.0,
    total_invocations: int = 0,
) -> InstalledExtension:
    return InstalledExtension(
        id=extension_id,
        name=extension_id,
        version="1.0.0",
        source=ExtensionSource.LOCAL,
        source_ref=f"/tmp/{extension_id}",
        state=ExtensionState.INSTALLED,
        install_path=Path(f"/tmp/{extension_id}"),
        capabilities=capabilities or [],
        tags=tags or [],
        current_eu_spent=current_eu_spent,
        total_invocations=total_invocations,
    )


def test_list_installed_returns_all_extensions() -> None:
    save_registry = MagicMock()
    extensions = {
        "ext-a": _make_extension("ext-a"),
        "ext-b": _make_extension("ext-b"),
        "ext-c": _make_extension("ext-c"),
    }
    reader = ExtensionStateReader(extensions, save_registry)

    installed = reader.list_installed()

    assert [ext.id for ext in installed] == ["ext-a", "ext-b", "ext-c"]


def test_get_returns_extension_by_id_and_none_for_missing() -> None:
    save_registry = MagicMock()
    extension = _make_extension("ext-a")
    reader = ExtensionStateReader({"ext-a": extension}, save_registry)

    assert reader.get("ext-a") is extension
    assert reader.get("missing") is None


def test_find_by_capability_filters_extensions() -> None:
    save_registry = MagicMock()
    reader = ExtensionStateReader(
        {
            "ext-a": _make_extension("ext-a", capabilities=["audio", "video"]),
            "ext-b": _make_extension("ext-b", capabilities=["video"]),
            "ext-c": _make_extension("ext-c", capabilities=["text"]),
        },
        save_registry,
    )

    matches = reader.find_by_capability("video")

    assert [ext.id for ext in matches] == ["ext-a", "ext-b"]


def test_find_by_tag_filters_extensions() -> None:
    save_registry = MagicMock()
    reader = ExtensionStateReader(
        {
            "ext-a": _make_extension("ext-a", tags=["stable"]),
            "ext-b": _make_extension("ext-b", tags=["experimental", "beta"]),
            "ext-c": _make_extension("ext-c", tags=["experimental"]),
        },
        save_registry,
    )

    matches = reader.find_by_tag("experimental")

    assert [ext.id for ext in matches] == ["ext-b", "ext-c"]


def test_record_eu_consumption_updates_totals_and_saves() -> None:
    save_registry = MagicMock()
    extension = _make_extension("ext-a", current_eu_spent=1.0, total_invocations=2)
    reader = ExtensionStateReader({"ext-a": extension}, save_registry)

    reader.record_eu_consumption("ext-a", 0.5)

    assert extension.current_eu_spent == 1.5
    assert extension.total_invocations == 3
    save_registry.assert_called_once_with()


def test_record_eu_consumption_ignores_missing_extension() -> None:
    save_registry = MagicMock()
    reader = ExtensionStateReader({}, save_registry)

    reader.record_eu_consumption("missing", 2.0)

    save_registry.assert_not_called()


def test_get_eu_stats_returns_aggregates() -> None:
    save_registry = MagicMock()
    extension = _make_extension("ext-a", current_eu_spent=3.0, total_invocations=3)
    reader = ExtensionStateReader({"ext-a": extension}, save_registry)

    stats = reader.get_eu_stats("ext-a")

    assert stats == {
        "current_eu_spent": 3.0,
        "total_invocations": 3,
        "avg_eu_per_invocation": 1.0,
    }


def test_get_eu_stats_handles_zero_and_missing_extensions() -> None:
    save_registry = MagicMock()
    zero_extension = _make_extension("ext-a", current_eu_spent=0.0, total_invocations=0)
    reader = ExtensionStateReader({"ext-a": zero_extension}, save_registry)

    assert reader.get_eu_stats("ext-a") == {
        "current_eu_spent": 0.0,
        "total_invocations": 0,
        "avg_eu_per_invocation": 0,
    }
    assert reader.get_eu_stats("missing") is None
