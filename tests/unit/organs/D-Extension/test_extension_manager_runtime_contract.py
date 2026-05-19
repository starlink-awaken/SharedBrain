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
# Test Extension Manager Runtime Contract ≡ Test
# 内涵 ≝ {Test, Extension, Manager, Runtime, Contract}
# 外延 ≝ {e | e ∈ D-Extension ∧ implements(e, TestExtensionManagerRuntimeContract)}
# 功能 ⊢ {Test_Extension, Extension_Manager, Manager_Init}
# =============================================================================


from pathlib import Path

import pytest

from organs.D_Extension.organs.core.extension_manager import (
    ExtensionManager,
    ExtensionSource,
    ExtensionState,
    InstalledExtension,
)


class _StubLoader:
    def __init__(self, unload_result: bool):
        self.unload_result = unload_result
        self.unload_calls: list[str] = []
        self.load_calls: list[tuple[object, bool]] = []
        self.load_result: object | None = None

    def unload(self, extension_id: str) -> bool:
        self.unload_calls.append(extension_id)
        return self.unload_result

    def load(self, source: object, use_sandbox: bool = False) -> object:
        self.load_calls.append((source, use_sandbox))
        if self.load_result is None:
            class _DefaultLoadResult:
                success = True
                extension = type("_LoadedExtension", (), {"extension_id": "runtime-instance"})()
                error = None

            return _DefaultLoadResult()
        return self.load_result


def _make_manager(tmp_path: Path) -> ExtensionManager:
    return ExtensionManager(
        extensions_dir=tmp_path / "extensions",
        registry_file=tmp_path / "registry.json",
    )


def _make_extension(tmp_path: Path, *, state: ExtensionState) -> InstalledExtension:
    install_path = tmp_path / "extensions" / "demo-extension"
    install_path.mkdir(parents=True, exist_ok=True)
    return InstalledExtension(
        id="demo-extension",
        name="Demo Extension",
        version="1.0.0",
        source=ExtensionSource.LOCAL,
        source_ref="local:/demo-extension",
        state=state,
        install_path=install_path,
        instance_id="runtime-instance",
    )


@pytest.mark.asyncio
async def test_deactivate_returns_false_when_unload_fails(tmp_path: Path) -> None:
    manager = _make_manager(tmp_path)
    extension = _make_extension(tmp_path, state=ExtensionState.ACTIVE)
    loader = _StubLoader(unload_result=False)
    manager._extensions[extension.id] = extension
    manager._extension_loader = loader

    result = await manager.deactivate(extension.id)

    assert result is False
    assert extension.state is ExtensionState.ERROR
    assert extension.instance_id == "runtime-instance"
    assert loader.unload_calls == ["runtime-instance"]
    assert extension.last_error == "Failed to unload extension: runtime-instance"


@pytest.mark.asyncio
async def test_deactivate_installed_extension_is_idempotent_noop(tmp_path: Path) -> None:
    manager = _make_manager(tmp_path)
    extension = _make_extension(tmp_path, state=ExtensionState.INSTALLED)
    manager._extensions[extension.id] = extension

    result = await manager.deactivate(extension.id)

    assert result is True
    assert extension.state is ExtensionState.INSTALLED
    assert extension.instance_id == "runtime-instance"
    assert extension.last_error is None


@pytest.mark.asyncio
async def test_deactivate_only_clears_instance_id_after_successful_unload(
    tmp_path: Path,
) -> None:
    manager = _make_manager(tmp_path)
    extension = _make_extension(tmp_path, state=ExtensionState.ACTIVE)
    loader = _StubLoader(unload_result=True)
    manager._extensions[extension.id] = extension
    manager._extension_loader = loader

    result = await manager.deactivate(extension.id)

    assert result is True
    assert extension.state is ExtensionState.INSTALLED
    assert extension.instance_id is None
    assert extension.last_error is None
    assert loader.unload_calls == ["runtime-instance"]


@pytest.mark.asyncio
async def test_remove_active_extension_fails_closed_when_deactivation_fails(
    tmp_path: Path,
) -> None:
    manager = _make_manager(tmp_path)
    extension = _make_extension(tmp_path, state=ExtensionState.ACTIVE)
    loader = _StubLoader(unload_result=False)
    manager._extensions[extension.id] = extension
    manager._extension_loader = loader

    result = await manager.remove(extension.id)

    assert result is False
    assert extension.id in manager._extensions
    assert extension.install_path.exists()
    assert extension.state is ExtensionState.ERROR
    assert extension.instance_id == "runtime-instance"
    assert loader.unload_calls == ["runtime-instance"]


@pytest.mark.asyncio
async def test_activate_uses_sandboxed_loader_path(tmp_path: Path) -> None:
    manager = _make_manager(tmp_path)
    extension = _make_extension(tmp_path, state=ExtensionState.INSTALLED)
    loader = _StubLoader(unload_result=True)
    manager._extensions[extension.id] = extension
    manager._extension_loader = loader

    result = await manager.activate(extension.id)

    assert result is True
    assert extension.state is ExtensionState.ACTIVE
    assert extension.instance_id == "runtime-instance"
    assert loader.load_calls
    assert loader.load_calls[0][1] is True
