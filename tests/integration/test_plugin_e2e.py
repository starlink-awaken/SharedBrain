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
# Test Plugin E2e ≡ Test
# 内涵 ≝ {Test, Plugin, E2e}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestPluginE2e)}
# 功能 ⊢ {Test_Plugin, Plugin_E2e, E2e_Init}
# =============================================================================

"""End-to-end plugin lifecycle integration tests.

Tests exercise :class:`~nucleus.interfaces.plugin_loader.PluginLoader` and
:class:`~nucleus.interfaces.plugin_interface.SynapsePlugin` using a real
(but minimal) test plugin written to a temporary directory.

Run with::

    python3 -m pytest tests/integration/test_plugin_e2e.py \\
        --override-ini="addopts=" -v
"""


import asyncio
import textwrap
from pathlib import Path

import pytest

from nucleus.Z_Spore.interfaces.plugin_interface import SynapsePlugin
from nucleus.Z_Spore.interfaces.plugin_loader import PluginLoader

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def create_test_plugin(plugin_dir: Path, name: str = "test-plugin") -> Path:
    """Write a minimal but complete SynapsePlugin package to *plugin_dir/name*.

    Args:
        plugin_dir: Parent directory that will contain the plugin sub-package.
        name: Plugin kebab-case name.

    Returns:
        Path to the created plugin package directory.
    """
    pkg = plugin_dir / name
    pkg.mkdir(parents=True, exist_ok=True)

    (pkg / "plugin.yaml").write_text(
        textwrap.dedent(f"""\
            name: {name}
            version: 1.0.0
            description: Test plugin for integration tests
            eu_cost_per_call: 0.1
        """)
    )

    (pkg / "__init__.py").write_text(
        textwrap.dedent("""\
            from __future__ import annotations

            from nucleus.Z_Spore.interfaces.plugin_interface import PluginMetadata, SynapsePlugin


            class TestPlugin(SynapsePlugin):
                @property
                def metadata(self) -> PluginMetadata:
                    return PluginMetadata(
                        name="test-plugin",
                        version="1.0.0",
                        description="Test plugin",
                    )

                async def init(self, config: dict) -> None:  # type: ignore[override]
                    pass

                async def execute(self, task: dict) -> dict:  # type: ignore[override]
                    return {"success": True, "output": "hello", "eu_consumed": 0.1}


            plugin_class = TestPlugin
        """)
    )
    return pkg


# ---------------------------------------------------------------------------
# TestPluginLifecycle
# ---------------------------------------------------------------------------


class TestPluginLifecycle:
    """Tests the full PluginLoader discover → load → execute → unload cycle."""

    def test_plugin_discover_finds_test_plugin(self, tmp_path: Path) -> None:
        """PluginLoader.discover() includes the test plugin by name."""
        create_test_plugin(tmp_path)
        loader = PluginLoader(plugin_dirs=[tmp_path])
        assert "test-plugin" in loader.discover()

    def test_plugin_load_creates_instance(self, tmp_path: Path) -> None:
        """PluginLoader.load() returns a SynapsePlugin instance."""
        create_test_plugin(tmp_path)
        loader = PluginLoader(plugin_dirs=[tmp_path])
        plugin = loader.load("test-plugin")
        assert isinstance(plugin, SynapsePlugin)

    def test_plugin_execute_returns_result(self, tmp_path: Path) -> None:
        """Loaded plugin.execute() returns the expected success dict."""
        create_test_plugin(tmp_path)
        loader = PluginLoader(plugin_dirs=[tmp_path])
        plugin = loader.load("test-plugin")
        result = asyncio.run(plugin.execute({"action": "test"}))
        assert result["success"] is True
        assert result["output"] == "hello"
        assert result["eu_consumed"] == pytest.approx(0.1)

    def test_plugin_unload_removes_from_loaded(self, tmp_path: Path) -> None:
        """PluginLoader.unload() removes the plugin from loaded dict."""
        create_test_plugin(tmp_path)
        loader = PluginLoader(plugin_dirs=[tmp_path])
        loader.load("test-plugin")
        assert "test-plugin" in loader.list_loaded()

        removed = loader.unload("test-plugin")
        assert removed is True
        assert "test-plugin" not in loader.list_loaded()

    def test_load_all_loads_multiple_plugins(self, tmp_path: Path) -> None:
        """load_all() discovers and loads every plugin under tmp_path."""
        create_test_plugin(tmp_path, "plugin-a")
        create_test_plugin(tmp_path, "plugin-b")
        loader = PluginLoader(plugin_dirs=[tmp_path])
        loaded = loader.load_all()
        assert len(loaded) == 2
        assert loaded["plugin-a"].status == "loaded"
        assert loaded["plugin-a"].plugin is loader.get("plugin-a")
        assert loaded["plugin-b"].status == "loaded"
        assert loaded["plugin-b"].plugin is loader.get("plugin-b")

    def test_load_all_reports_broken_plugin_without_hiding_it(self, tmp_path: Path) -> None:
        """load_all() returns an explicit error entry for broken plugins."""
        create_test_plugin(tmp_path, "healthy-plugin")
        broken = tmp_path / "broken-plugin"
        broken.mkdir()
        (broken / "plugin.yaml").write_text(
            textwrap.dedent("""\
                name: broken-plugin
                version: 1.0.0
                description: Broken plugin for integration tests
            """)
        )
        (broken / "__init__.py").write_text("raise RuntimeError('boom during import')\n")

        loader = PluginLoader(plugin_dirs=[tmp_path])
        loaded = loader.load_all()

        assert loaded["healthy-plugin"].status == "loaded"
        assert loaded["broken-plugin"].status == "error"
        assert loaded["broken-plugin"].plugin is None
        assert "boom during import" in (loaded["broken-plugin"].error or "")
        assert loader.get("broken-plugin") is None

    def test_get_returns_none_for_unknown_plugin(self, tmp_path: Path) -> None:
        """PluginLoader.get() returns None for a plugin that was never loaded."""
        loader = PluginLoader(plugin_dirs=[tmp_path])
        assert loader.get("no-such-plugin") is None

    def test_second_load_returns_same_instance(self, tmp_path: Path) -> None:
        """Loading the same plugin twice returns the cached instance."""
        create_test_plugin(tmp_path)
        loader = PluginLoader(plugin_dirs=[tmp_path])
        p1 = loader.load("test-plugin")
        p2 = loader.load("test-plugin")
        assert p1 is p2

    def test_plugin_metadata_is_correct(self, tmp_path: Path) -> None:
        """Loaded plugin metadata matches the values in plugin.yaml / __init__."""
        create_test_plugin(tmp_path)
        loader = PluginLoader(plugin_dirs=[tmp_path])
        plugin = loader.load("test-plugin")
        meta = plugin.metadata
        assert meta.name == "test-plugin"
        assert meta.version == "1.0.0"
        assert meta.description == "Test plugin"
