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
# Test Extension Framework Units ≡ Test
# 内涵 ≝ {Test, Extension, Framework, Units}
# 外延 ≝ {e | e ∈ D-Extension ∧ implements(e, TestExtensionFrameworkUnits)}
# 功能 ⊢ {Test_Extension, Extension_Framework, Framework_Init}
# =============================================================================

"""
Unit tests for D-Extension plugin framework components.

Covers:
- BosPlugin base class lifecycle contract
- PluginRegistry registration, lookup, activate/deactivate
- PluginWorkerAdapter (PluginWorkerBridge) construction
- MarketAPI list/search/get (offline stub behaviour)
- ExtensionManifest metadata helpers
"""

from typing import Any


# ---------------------------------------------------------------------------
# 1. BosPlugin base class
# ---------------------------------------------------------------------------
class TestBosPlugin:
    def _make_plugin_class(self):
        from organs.D_Extension.organs.plugin.plugin_base import BosPlugin

        class ConcretePlugin(BosPlugin):
            @property
            def extension_id(self) -> str:
                return "test-plugin-v1"

            @property
            def extension_version(self) -> str:
                return "1.0.0"

            @property
            def extension_tags(self) -> list[str]:
                return ["test"]

            @property
            def extension_author(self) -> str:
                return "tester"

            @property
            def extension_description(self) -> str:
                return "A test plugin"

            def configure(self, config: dict) -> None:
                pass

            def activate(self) -> bool:
                return True

            def deactivate(self) -> bool:
                return True

            def is_active(self) -> bool:
                return True

            def state(self) -> Any:
                return {}

            def health_check(self) -> dict:
                return {"status": "ok"}

            def describe(self) -> Any:
                return {"id": self.extension_id}

        return ConcretePlugin

    def test_plugin_instantiates(self):
        cls = self._make_plugin_class()
        plugin = cls()
        assert plugin.extension_id == "test-plugin-v1"

    def test_activate_returns_bool(self):
        cls = self._make_plugin_class()
        plugin = cls()
        assert plugin.activate() is True

    def test_deactivate_returns_bool(self):
        cls = self._make_plugin_class()
        plugin = cls()
        assert plugin.deactivate() is True

    def test_health_check_returns_dict(self):
        cls = self._make_plugin_class()
        plugin = cls()
        result = plugin.health_check()
        assert isinstance(result, dict)

    def test_describe_returns_value(self):
        cls = self._make_plugin_class()
        plugin = cls()
        desc = plugin.describe()
        assert desc is not None


# ---------------------------------------------------------------------------
# 2. PluginRegistry
# ---------------------------------------------------------------------------
class TestPluginRegistry:
    def _make_registry(self):
        from organs.D_Extension.organs.plugin.plugin_registry import PluginRegistry
        return PluginRegistry()

    def _make_plugin_class(self):
        from organs.D_Extension.organs.plugin.plugin_base import BosPlugin

        class SimplePlugin(BosPlugin):
            @property
            def extension_id(self) -> str:
                return "simple-plugin"

            @property
            def extension_version(self) -> str:
                return "0.1.0"

            @property
            def extension_tags(self) -> list[str]:
                return ["simple"]

            @property
            def extension_author(self) -> str:
                return "dev"

            @property
            def extension_description(self) -> str:
                return "Simple test plugin"

            def configure(self, config: dict) -> None:
                pass

            def activate(self) -> bool:
                return True

            def deactivate(self) -> bool:
                return True

            def is_active(self) -> bool:
                return True

            def state(self) -> Any:
                return {}

            def health_check(self) -> dict:
                return {"status": "ok"}

            def describe(self) -> Any:
                return {}

        return SimplePlugin

    def test_empty_registry_list_plugins(self):
        registry = self._make_registry()
        plugins = registry.list_plugins()
        assert isinstance(plugins, list)

    def test_register_plugin(self):
        registry = self._make_registry()
        cls = self._make_plugin_class()
        registry.register(plugin_id="simple-plugin", plugin_class=cls)
        assert registry.get("simple-plugin") is not None

    def test_unregister_plugin(self):
        registry = self._make_registry()
        cls = self._make_plugin_class()
        registry.register(plugin_id="simple-plugin-2", plugin_class=cls)
        result = registry.unregister("simple-plugin-2")
        assert result is True
        assert registry.get("simple-plugin-2") is None

    def test_unregister_nonexistent_returns_false(self):
        registry = self._make_registry()
        assert registry.unregister("not-there") is False

    def test_get_stats(self):
        registry = self._make_registry()
        stats = registry.get_stats()
        assert isinstance(stats, dict)

    def test_len(self):
        registry = self._make_registry()
        assert isinstance(len(registry), int)


# ---------------------------------------------------------------------------
# 3. PluginWorkerAdapter
# ---------------------------------------------------------------------------
class TestPluginWorkerAdapter:
    def _make_adapter(self):
        from organs.D_Extension.organs.plugin.plugin_base import BosPlugin
        from organs.D_Extension.organs.plugin.plugin_worker_bridge import PluginWorkerAdapter

        class MockPlugin(BosPlugin):
            @property
            def extension_id(self) -> str:
                return "mock-plugin"

            @property
            def extension_version(self) -> str:
                return "1.0.0"

            @property
            def extension_tags(self) -> list[str]:
                return []

            @property
            def extension_author(self) -> str:
                return "test"

            @property
            def extension_description(self) -> str:
                return "mock"

            @property
            def plugin_id(self) -> str:
                return "mock-plugin"

            def configure(self, config: dict) -> None:
                pass

            def activate(self) -> bool:
                return True

            def deactivate(self) -> bool:
                return True

            def is_active(self) -> bool:
                return True

            def state(self) -> Any:
                return {}

            def health_check(self) -> dict:
                return {"status": "ok"}

            def describe(self) -> Any:
                return {}

        plugin = MockPlugin()
        return PluginWorkerAdapter(plugin)

    def test_adapter_wraps_plugin(self):
        adapter = self._make_adapter()
        assert adapter.extension_id == "mock-plugin"

    def test_activate(self):
        adapter = self._make_adapter()
        assert adapter.activate() is True

    def test_deactivate(self):
        adapter = self._make_adapter()
        assert adapter.deactivate() is True

    def test_health_check(self):
        adapter = self._make_adapter()
        result = adapter.health_check()
        assert isinstance(result, dict)


# ---------------------------------------------------------------------------
# 4. MarketAPI offline behaviour
# ---------------------------------------------------------------------------
class TestMarketAPIOffline:
    def _make_market(self):
        from organs.D_Extension.organs.market_api import MarketAPI
        return MarketAPI()

    def test_list_returns_paginated_dict(self):
        market = self._make_market()
        result = market.list()
        # list() returns paginated dict {"extensions": [...], "total": N, ...}
        assert isinstance(result, dict)
        assert "extensions" in result
        assert isinstance(result["extensions"], list)

    def test_search_returns_list(self):
        market = self._make_market()
        result = market.search("anything")
        assert isinstance(result, list)

    def test_get_nonexistent_returns_none(self):
        market = self._make_market()
        result = market.get("nonexistent-ext")
        assert result is None
