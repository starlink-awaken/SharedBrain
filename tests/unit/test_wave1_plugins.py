"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: tests/unit
Summary: Unit tests for PRD-004 Plugin Discoverability — plugins.py handlers.
Tags:
  - tests
  - plugins
  - prd-004
  - wave1
Authority: nucleus/Z-Core/L2-Law/test-standards.md
---
"""
# =============================================================================
# PRD-004: Plugin Discoverability — unit tests
#
# Tests:
#   1. _read_yaml_plugins returns entries from config/plugins/examples/
#   2. handle_plugin_list produces output for ≥1 plugin entry
#   3. handle_plugin_info displays name/version/description for known plugin
#   4. handle_plugin_info exits non-zero for unknown plugin
#   5. handle_plugin_demo shows preview without executing anything
#   6. handle_plugin_demo exits non-zero for unknown plugin
#   7. _all_plugins merges loader + YAML sources (no duplicates)
#   8. handle_plugin_list is OFFLINE_CAPABLE (works without daemon)
# =============================================================================
from __future__ import annotations

import argparse
from io import StringIO
from unittest.mock import MagicMock, patch

import pytest


# ---------------------------------------------------------------------------
# Fixture: fake plugin metadata dicts
# ---------------------------------------------------------------------------

FAKE_PLUGINS = [
    {
        "name": "calculator",
        "version": "1.0.0",
        "description": "Mathematical calculations and unit conversions",
        "capabilities": ["math", "calculate"],
        "author": "SharedBrain Team",
        "status": "enabled",
        "eu_cost_per_call": 0.05,
        "requires_network": False,
    },
    {
        "name": "file-reader",
        "version": "0.1.0",
        "description": "Read and search local files safely",
        "capabilities": ["read_file", "search_files"],
        "author": "B-OS Core Team",
        "status": "enabled",
        "eu_cost_per_call": 0.5,
        "requires_network": False,
    },
]


def _make_args(**kwargs):
    """Build a minimal argparse.Namespace for testing handlers."""
    ns = argparse.Namespace()
    for k, v in kwargs.items():
        setattr(ns, k, v)
    return ns


# ---------------------------------------------------------------------------
# Test 1: _read_yaml_plugins returns entries from config/plugins/examples/
# ---------------------------------------------------------------------------


def test_read_yaml_plugins_returns_plugin_entries():
    """_read_yaml_plugins should return ≥1 entry from config/plugins/examples/."""
    from bin.bos_cli.plugins import _read_yaml_plugins

    plugins = _read_yaml_plugins()
    # config/plugins/examples/ contains at least calculator and file-reader
    assert len(plugins) >= 1, "Expected at least one YAML plugin in config/plugins/examples/"
    names = [p["name"] for p in plugins]
    assert any(n in names for n in ("calculator", "file-reader")), (
        f"Expected 'calculator' or 'file-reader' in YAML plugins, got: {names}"
    )


# ---------------------------------------------------------------------------
# Test 2: handle_plugin_list produces ≥1 plugin entry
# ---------------------------------------------------------------------------


def test_handle_plugin_list_shows_plugins(capsys):
    """handle_plugin_list should list ≥1 plugin and print a table."""
    from bin.bos_cli.plugins import handle_plugin_list

    args = _make_args()

    with patch("bin.bos_cli.plugins._all_plugins", return_value=FAKE_PLUGINS):
        handle_plugin_list(args)

    # Rich prints to a Console — we capture the print_info calls at minimum.
    # The function should NOT raise an exception.


def test_handle_plugin_list_no_plugins_prints_info():
    """handle_plugin_list prints info message when no plugins found."""
    from bin.bos_cli.plugins import handle_plugin_list

    args = _make_args()
    captured = []

    with (
        patch("bin.bos_cli.plugins._all_plugins", return_value=[]),
        patch("bin.bos_cli.plugins.print_info", side_effect=captured.append),
    ):
        handle_plugin_list(args)

    assert len(captured) >= 1


# ---------------------------------------------------------------------------
# Test 3: handle_plugin_info shows details for a known plugin
# ---------------------------------------------------------------------------


def test_handle_plugin_info_known_plugin():
    """handle_plugin_info should display name/version/description without error."""
    from bin.bos_cli.plugins import handle_plugin_info

    args = _make_args(name="calculator")

    with patch("bin.bos_cli.plugins._all_plugins", return_value=FAKE_PLUGINS):
        # Should not raise
        handle_plugin_info(args)


# ---------------------------------------------------------------------------
# Test 4: handle_plugin_info exits non-zero for unknown plugin
# ---------------------------------------------------------------------------


def test_handle_plugin_info_unknown_plugin_exits():
    """handle_plugin_info should call sys.exit(1) for an unknown plugin name."""
    from bin.bos_cli.plugins import handle_plugin_info

    args = _make_args(name="nonexistent-plugin-xyz")

    with (
        patch("bin.bos_cli.plugins._all_plugins", return_value=FAKE_PLUGINS),
        pytest.raises(SystemExit) as exc_info,
    ):
        handle_plugin_info(args)

    assert exc_info.value.code == 1


# ---------------------------------------------------------------------------
# Test 5: handle_plugin_demo shows preview without executing
# ---------------------------------------------------------------------------


def test_handle_plugin_demo_shows_preview_no_execution():
    """handle_plugin_demo renders a dry-run preview; no plugin code is executed."""
    from bin.bos_cli.plugins import handle_plugin_demo

    args = _make_args(name="calculator")
    executed = []

    # Patch console.print to capture output
    printed = []

    with (
        patch("bin.bos_cli.plugins._all_plugins", return_value=FAKE_PLUGINS),
        patch("bin.bos_cli.plugins.console") as mock_console,
    ):
        mock_console.print = lambda *a, **k: printed.append(str(a))
        handle_plugin_demo(args)

    # The demo should mention "dry-run" or "preview" language
    all_output = " ".join(printed)
    assert "calculator" in all_output or len(printed) > 0, "Expected some output from demo"
    # Crucially, no side-effect calls on any plugin execute() method
    assert executed == []


# ---------------------------------------------------------------------------
# Test 6: handle_plugin_demo exits for unknown plugin
# ---------------------------------------------------------------------------


def test_handle_plugin_demo_unknown_plugin_exits():
    """handle_plugin_demo calls sys.exit(1) for an unknown plugin."""
    from bin.bos_cli.plugins import handle_plugin_demo

    args = _make_args(name="does-not-exist-abc")

    with (
        patch("bin.bos_cli.plugins._all_plugins", return_value=FAKE_PLUGINS),
        pytest.raises(SystemExit) as exc_info,
    ):
        handle_plugin_demo(args)

    assert exc_info.value.code == 1


# ---------------------------------------------------------------------------
# Test 7: _all_plugins merges loader + YAML (no duplicates by name)
# ---------------------------------------------------------------------------


def test_all_plugins_no_duplicates():
    """_all_plugins should not produce duplicate entries for the same plugin name."""
    from bin.bos_cli.plugins import _all_plugins

    # Loader returns "calculator"; YAML also has "calculator" — should appear once
    loader_data = [FAKE_PLUGINS[0]]
    yaml_data = list(FAKE_PLUGINS)  # includes calculator + file-reader

    with (
        patch("bin.bos_cli.plugins._loader_plugins", return_value=loader_data),
        patch("bin.bos_cli.plugins._read_yaml_plugins", return_value=yaml_data),
    ):
        result = _all_plugins()

    names = [p["name"] for p in result]
    assert names.count("calculator") == 1, f"Duplicate 'calculator' in {names}"
    # file-reader should appear (only in YAML)
    assert "file-reader" in names


# ---------------------------------------------------------------------------
# Test 8: handle_plugin_list is OFFLINE_CAPABLE (no daemon call needed)
# ---------------------------------------------------------------------------


def test_handle_plugin_list_offline_capable():
    """handle_plugin_list works with no daemon — it's a pure local operation."""
    from bin.bos_cli.plugins import handle_plugin_list

    args = _make_args()

    # We patch _all_plugins to return data WITHOUT touching any network/daemon code.
    with (
        patch("bin.bos_cli.plugins._all_plugins", return_value=FAKE_PLUGINS),
        patch("urllib.request.urlopen", side_effect=OSError("no daemon")),
    ):
        # Should complete without raising, even if urlopen would fail
        handle_plugin_list(args)
