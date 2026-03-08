"""
Tests for Workstream O: Plugin Market Prototype.

Prefix: test_m7_* to avoid collision with existing test files.
"""
from __future__ import annotations

import asyncio
from pathlib import Path
from unittest.mock import MagicMock

import pytest
import yaml

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

REGISTRY_PATH = Path(__file__).resolve().parents[2] / "config" / "plugin_registry.yaml"
CALCULATOR_DIR = Path(__file__).resolve().parents[2] / "config" / "plugins" / "examples" / "calculator"


def _load_registry() -> dict:
    with REGISTRY_PATH.open() as fh:
        return yaml.safe_load(fh) or {}


def _registry_plugins() -> list[dict]:
    return _load_registry().get("plugins", [])


# ---------------------------------------------------------------------------
# O1 — Registry YAML
# ---------------------------------------------------------------------------


def test_registry_yaml_loads() -> None:
    """config/plugin_registry.yaml must exist and contain a plugins list."""
    assert REGISTRY_PATH.is_file(), f"Registry not found at {REGISTRY_PATH}"
    data = _load_registry()
    assert "plugins" in data
    assert isinstance(data["plugins"], list)
    assert len(data["plugins"]) >= 1


def test_registry_has_calculator() -> None:
    """Registry must include a 'calculator' entry."""
    names = [p["name"] for p in _registry_plugins()]
    assert "calculator" in names


def test_registry_has_required_fields() -> None:
    """Every registry entry must have name, version, description, capabilities."""
    for entry in _registry_plugins():
        for field in ("name", "version", "description", "capabilities"):
            assert field in entry, f"Entry {entry.get('name')!r} missing field {field!r}"


# ---------------------------------------------------------------------------
# O3 — Calculator plugin
# ---------------------------------------------------------------------------


def _load_calculator_plugin():
    """Import the calculator plugin from source path (not via PluginLoader)."""
    import importlib.util
    import sys

    spec = importlib.util.spec_from_file_location(
        "_test_calculator", CALCULATOR_DIR / "__init__.py"
    )
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules["_test_calculator"] = module
    spec.loader.exec_module(module)  # type: ignore[union-attr]
    return module.plugin_class()


def test_calculator_plugin_metadata() -> None:
    """CalculatorPlugin.metadata must have correct name, version, and capabilities."""
    plugin = _load_calculator_plugin()
    meta = plugin.metadata
    assert meta.name == "calculator"
    assert meta.version == "1.0.0"
    assert "math" in meta.capabilities
    assert "calculate" in meta.capabilities
    assert meta.requires_network is False
    assert meta.eu_cost_per_call == pytest.approx(0.05)


def test_calculator_eval_simple() -> None:
    """eval action with '2+2' must return result 4."""
    plugin = _load_calculator_plugin()
    result = asyncio.run(plugin.execute({"action": "eval", "expression": "2+2"}))
    assert result["success"] is True
    assert result["result"] == pytest.approx(4.0)
    assert result["error"] is None


def test_calculator_eval_math_function() -> None:
    """eval action with 'sqrt(16)' must return 4.0."""
    plugin = _load_calculator_plugin()
    result = asyncio.run(plugin.execute({"action": "eval", "expression": "sqrt(16)"}))
    assert result["success"] is True
    assert result["result"] == pytest.approx(4.0)


def test_calculator_eval_eu_consumed() -> None:
    """Successful eval must return eu_consumed == 0.05."""
    plugin = _load_calculator_plugin()
    result = asyncio.run(plugin.execute({"action": "eval", "expression": "1+1"}))
    assert result["success"] is True
    assert result["eu_consumed"] == pytest.approx(0.05)


def test_calculator_unknown_action() -> None:
    """Unknown action must return success=False with an error message."""
    plugin = _load_calculator_plugin()
    result = asyncio.run(plugin.execute({"action": "convert", "expression": "1km"}))
    assert result["success"] is False
    assert result["result"] is None
    assert "Unknown action" in result["error"]


def test_calculator_eval_error() -> None:
    """Malformed expression must return success=False and non-empty error."""
    plugin = _load_calculator_plugin()
    result = asyncio.run(plugin.execute({"action": "eval", "expression": "1/0"}))
    assert result["success"] is False
    assert result["result"] is None
    assert result["error"]


def test_calculator_eval_blocks_builtins() -> None:
    """Calculator eval must not allow access to __import__ or other builtins."""
    plugin = _load_calculator_plugin()
    result = asyncio.run(
        plugin.execute({"action": "eval", "expression": "__import__('os')"})
    )
    assert result["success"] is False


# ---------------------------------------------------------------------------
# O2 — Plugin search
# ---------------------------------------------------------------------------


def test_plugin_search_by_name() -> None:
    """Search for 'calc' must find the calculator entry."""
    from io import StringIO

    from rich.console import Console

    import bin.bos_cli.plugin as plugin_mod
    from bin.bos_cli.plugin import handle_plugin_search

    args = MagicMock()
    args.query = "calc"
    args.tag = None

    buf = StringIO()
    orig_console = plugin_mod.console
    plugin_mod.console = Console(file=buf, highlight=False)  # type: ignore[assignment]
    try:
        handle_plugin_search(args)
    finally:
        plugin_mod.console = orig_console  # type: ignore[assignment]

    output = buf.getvalue().lower()
    assert "calculator" in output


def test_plugin_search_by_tag() -> None:
    """Search with --tag math must return the calculator entry."""
    from io import StringIO

    from rich.console import Console

    import bin.bos_cli.plugin as plugin_mod
    from bin.bos_cli.plugin import handle_plugin_search

    args = MagicMock()
    args.query = ""
    args.tag = "math"

    buf = StringIO()
    orig_console = plugin_mod.console
    plugin_mod.console = Console(file=buf, highlight=False)  # type: ignore[assignment]
    try:
        handle_plugin_search(args)
    finally:
        plugin_mod.console = orig_console  # type: ignore[assignment]

    output = buf.getvalue().lower()
    assert "calculator" in output


def test_plugin_search_no_match(capsys: pytest.CaptureFixture) -> None:
    """Search for a nonsense string must print 'No plugins found' to stdout."""
    from bin.bos_cli.plugin import handle_plugin_search

    args = MagicMock()
    args.query = "zzznomatch999"
    args.tag = None

    handle_plugin_search(args)

    captured = capsys.readouterr()
    output = (captured.out + captured.err).lower()
    assert "no plugins found" in output


# ---------------------------------------------------------------------------
# O4 — PluginLoader version management
# ---------------------------------------------------------------------------


def _make_loader_with_calculator() -> object:
    """Return a PluginLoader instance pre-loaded with the calculator plugin."""
    from nucleus.interfaces.plugin_loader import PluginLoader

    loader = PluginLoader(plugin_dirs=[CALCULATOR_DIR.parent])
    loader.load("calculator")
    return loader


def test_plugin_loader_version() -> None:
    """get_version('calculator') must return '1.0.0'."""
    loader = _make_loader_with_calculator()
    assert loader.get_version("calculator") == "1.0.0"


def test_plugin_loader_version_not_loaded() -> None:
    """get_version for an unloaded plugin must return None."""
    from nucleus.interfaces.plugin_loader import PluginLoader

    loader = PluginLoader(plugin_dirs=[])
    assert loader.get_version("nonexistent") is None


def test_check_update_available_true() -> None:
    """When registry lists a newer version, update_available must be True."""
    loader = _make_loader_with_calculator()
    registry = [{"name": "calculator", "version": "2.0.0"}]
    update_available, latest = loader.check_update_available("calculator", registry)
    assert update_available is True
    assert latest == "2.0.0"


def test_check_update_available_false() -> None:
    """When registry version matches installed version, no update available."""
    loader = _make_loader_with_calculator()
    registry = [{"name": "calculator", "version": "1.0.0"}]
    update_available, latest = loader.check_update_available("calculator", registry)
    assert update_available is False
    assert latest == "1.0.0"


def test_check_update_not_in_registry() -> None:
    """When plugin is not in registry, update check returns (False, '')."""
    loader = _make_loader_with_calculator()
    registry = [{"name": "web-search", "version": "9.9.9"}]
    update_available, latest = loader.check_update_available("calculator", registry)
    assert update_available is False
    assert latest == ""


def test_check_update_not_loaded() -> None:
    """When plugin is not loaded, update check returns (False, '')."""
    from nucleus.interfaces.plugin_loader import PluginLoader

    loader = PluginLoader(plugin_dirs=[])
    registry = [{"name": "calculator", "version": "1.0.0"}]
    update_available, latest = loader.check_update_available("calculator", registry)
    assert update_available is False
    assert latest == ""
