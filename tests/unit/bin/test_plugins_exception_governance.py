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
# Test Plugins Exception Governance ≡ Test
# 内涵 ≝ {Test, Plugins, Exception, Governance}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestPluginsExceptionGovernance)}
# 功能 ⊢ {Test_Plugins, Plugins_Exception, Exception_Init}
# =============================================================================

# ---
# domain: bin
# layer: test
# status: active
# ---

from unittest.mock import patch

import pytest

from bin.bos_cli.plugins import _loader_plugins


class ExternalPluginMetadataError(TypeError):
    """Type error raised by an external plugin implementation."""


def test_loader_plugins_propagates_external_type_error() -> None:
    with (
        patch(
            "nucleus.Z_Spore.interfaces.plugin_loader.PluginLoader.discover",
            return_value=["demo-plugin"],
        ),
        patch(
            "nucleus.Z_Spore.interfaces.plugin_loader.PluginLoader.load",
            side_effect=ExternalPluginMetadataError("plugin boom"),
        ),
        pytest.raises(ExternalPluginMetadataError, match="plugin boom"),
    ):
        _loader_plugins()


def test_loader_plugins_wraps_supported_file_not_found_error() -> None:
    with (
        patch(
            "nucleus.Z_Spore.interfaces.plugin_loader.PluginLoader.discover",
            return_value=["demo-plugin"],
        ),
        patch(
            "nucleus.Z_Spore.interfaces.plugin_loader.PluginLoader.load",
            side_effect=FileNotFoundError("missing plugin manifest"),
        ),
    ):
        plugins = _loader_plugins()

    assert plugins == [
        {
            "name": "demo-plugin",
            "version": "?",
            "description": "(load error)",
            "capabilities": [],
            "author": "",
            "status": "error",
        }
    ]
