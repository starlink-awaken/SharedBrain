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
# Test Plugin Exception Governance ≡ Test
# 内涵 ≝ {Test, Plugin, Exception, Governance}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestPluginExceptionGovernance)}
# 功能 ⊢ {Test_Plugin, Plugin_Exception, Exception_Init}
# =============================================================================

# ---
# domain: bin
# layer: test
# status: active
# ---

import argparse
import json
from unittest.mock import patch

import pytest

from bin.bos_cli.plugin import handle_plugin_list


class ExternalPluginLoadError(TypeError):
    """Type error raised by an external plugin implementation."""


def test_handle_plugin_list_propagates_external_type_error() -> None:
    args = argparse.Namespace(json=True)

    with (
        patch(
            "nucleus.Z_Spore.interfaces.plugin_loader.PluginLoader.discover",
            return_value=["demo-plugin"],
        ),
        patch(
            "nucleus.Z_Spore.interfaces.plugin_loader.PluginLoader.load",
            side_effect=ExternalPluginLoadError("plugin boom"),
        ),
        pytest.raises(ExternalPluginLoadError, match="plugin boom"),
    ):
        handle_plugin_list(args)


def test_handle_plugin_list_wraps_supported_file_not_found_error(
    capsys: pytest.CaptureFixture[str],
) -> None:
    args = argparse.Namespace(json=True)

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
        handle_plugin_list(args)

    data = json.loads(capsys.readouterr().out)
    assert data == [
        {
            "name": "demo-plugin",
            "status": "error",
            "error": "missing plugin manifest",
        }
    ]
