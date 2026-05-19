from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 0.0.1
Owner: '@Forge'
Layer: L3
Domain: D-Execution
Summary: 'P16 integration tests — full plugin ecosystem lifecycle'
Tags: [test, plugin, integration, p16, ecosystem]
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test P16 Plugin Ecosystem ≡ Test
# 内涵 ≝ {Test, P16, Plugin, Ecosystem}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestP16PluginEcosystem)}
# 功能 ⊢ {Test_P16, P16_Plugin, Plugin_Init}
# =============================================================================



from pathlib import Path

import pytest

from organs.D_Execution.organs.plugin_base import BosPlugin, PluginState
from organs.D_Execution.organs.plugin_registry import PluginRegistry

_ROOT = Path(__file__).resolve().parents[2]
_EXAMPLES = str(_ROOT / "config" / "plugins" / "examples")

# ---------------------------------------------------------------------------
# Shared minimal plugins
# ---------------------------------------------------------------------------


class _EchoPlugin(BosPlugin):
    plugin_id = "echo"
    plugin_tags = ["integration", "utility"]

    def _on_activate(self) -> None:
        self.calls: list[str] = []

    def echo(self, msg: str) -> str:
        self.calls.append(msg)
        return msg


class _CountPlugin(BosPlugin):
    plugin_id = "count-int"
    plugin_tags = ["integration", "counter"]

    def _on_activate(self) -> None:
        self.n = 0

    def inc(self) -> int:
        self.n += 1
        return self.n


class _APlugin(BosPlugin):
    plugin_id = "alpha-int"
    plugin_tags = ["integration", "alpha"]


class _BPlugin(BosPlugin):
    plugin_id = "beta-int"
    plugin_tags = ["integration", "beta"]


class _CPlugin(BosPlugin):
    plugin_id = "gamma-int"
    plugin_tags = ["integration", "gamma"]


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def registry() -> PluginRegistry:
    return PluginRegistry()


@pytest.fixture()
def loaded_registry() -> PluginRegistry:
    r = PluginRegistry()
    r.load_from_directory(_EXAMPLES)
    return r


# ---------------------------------------------------------------------------
# 1. Full lifecycle: register → activate → use → deactivate → unregister
# ---------------------------------------------------------------------------


class TestFullLifecycle:
    def test_register_then_get_returns_instance(self, registry):
        registry.register("echo", _EchoPlugin)
        plugin = registry.get("echo")
        assert isinstance(plugin, _EchoPlugin)

    def test_activate_then_plugin_is_active(self, registry):
        registry.register("echo", _EchoPlugin)
        registry.activate("echo")
        assert registry.get("echo").is_active

    def test_use_plugin_after_activation(self, registry):
        registry.register("echo", _EchoPlugin)
        registry.activate("echo")
        plugin = registry.get("echo")
        result = plugin.echo("hello")
        assert result == "hello"

    def test_deactivate_makes_inactive(self, registry):
        registry.register("echo", _EchoPlugin)
        registry.activate("echo")
        registry.deactivate("echo")
        assert registry.get("echo").state == PluginState.INACTIVE

    def test_unregister_removes_from_registry(self, registry):
        registry.register("echo", _EchoPlugin)
        registry.unregister("echo")
        assert "echo" not in registry

    def test_full_lifecycle_end_to_end(self, registry):
        # register
        ok = registry.register("count-int", _CountPlugin)
        assert ok

        # activate
        ok = registry.activate("count-int")
        assert ok

        # use
        plugin = registry.get("count-int")
        assert plugin.inc() == 1
        assert plugin.inc() == 2

        # deactivate
        ok = registry.deactivate("count-int")
        assert ok
        assert plugin.state == PluginState.INACTIVE

        # unregister
        ok = registry.unregister("count-int")
        assert ok
        assert "count-int" not in registry

    def test_reregister_after_unregister(self, registry):
        registry.register("echo", _EchoPlugin)
        registry.unregister("echo")
        # re-register should succeed
        assert registry.register("echo", _EchoPlugin) is True

    def test_activate_with_config(self, registry):
        registry.register("count-int", _CountPlugin)
        registry.activate("count-int", config={"custom": True})
        plugin = registry.get("count-int")
        assert plugin._config.get("custom") is True


# ---------------------------------------------------------------------------
# 2. Multiple plugins coexisting
# ---------------------------------------------------------------------------


class TestMultiplePlugins:
    def test_three_plugins_coexist(self, registry):
        registry.register("alpha-int", _APlugin)
        registry.register("beta-int", _BPlugin)
        registry.register("gamma-int", _CPlugin)
        assert len(registry) == 3

    def test_all_three_can_activate(self, registry):
        for cls in (_APlugin, _BPlugin, _CPlugin):
            registry.register(cls.plugin_id, cls)
            registry.activate(cls.plugin_id)

        stats = registry.get_stats()
        assert stats["active_count"] == 3

    def test_deactivate_one_leaves_others_active(self, registry):
        for cls in (_APlugin, _BPlugin, _CPlugin):
            registry.register(cls.plugin_id, cls)
            registry.activate(cls.plugin_id)

        registry.deactivate("alpha-int")
        assert not registry.get("alpha-int").is_active
        assert registry.get("beta-int").is_active
        assert registry.get("gamma-int").is_active

    def test_list_by_tag_isolation(self, registry):
        registry.register("alpha-int", _APlugin)
        registry.register("beta-int", _BPlugin)
        registry.register("gamma-int", _CPlugin)

        alpha_list = registry.list_plugins(tag="alpha")
        beta_list = registry.list_plugins(tag="beta")
        assert len(alpha_list) == 1
        assert len(beta_list) == 1
        assert alpha_list[0]["plugin_id"] == "alpha-int"

    def test_stats_reflects_all_plugins(self, registry):
        for cls in (_APlugin, _BPlugin, _CPlugin):
            registry.register(cls.plugin_id, cls)
        stats = registry.get_stats()
        assert stats["total_registered"] == 3
        assert stats["current_count"] == 3


# ---------------------------------------------------------------------------
# 3. Plugin discovery from directory
# ---------------------------------------------------------------------------


class TestPluginDiscovery:
    def test_load_from_directory_returns_gte_10(self, registry):
        count = registry.load_from_directory(_EXAMPLES)
        assert count >= 10

    def test_all_example_plugins_registered(self, loaded_registry):
        expected = [
            "greeting",
            "timestamp",
            "metrics",
            "cache",
            "formatter",
            "validator",
            "logger",
            "counter",
            "scheduler",
            "health",
        ]
        for pid in expected:
            assert pid in loaded_registry, f"{pid!r} not found after load_from_directory"

    def test_loaded_plugins_activatable(self, loaded_registry):
        for pid in ["greeting", "timestamp", "metrics"]:
            ok = loaded_registry.activate(pid)
            assert ok, f"Failed to activate {pid!r}"

    def test_load_twice_does_not_duplicate(self, registry):
        registry.load_from_directory(_EXAMPLES)
        count_before = len(registry)
        registry.load_from_directory(_EXAMPLES)
        count_after = len(registry)
        # duplicates are silently skipped — count must not grow
        assert count_after == count_before

    def test_directory_load_stats(self, registry):
        registry.load_from_directory(_EXAMPLES)
        stats = registry.get_stats()
        assert stats["load_from_directory_calls"] == 1
        assert stats["total_registered"] >= 10

    def test_example_plugins_do_not_use_sys_path_hacks(self):
        for py_file in Path(_EXAMPLES).glob("*.py"):
            source = py_file.read_text(encoding="utf-8")
            assert "sys.path.insert" not in source, f"{py_file.name} should use canonical imports"

    def test_greeting_plugin_functional(self, loaded_registry):
        loaded_registry.activate("greeting")
        plugin = loaded_registry.get("greeting")
        msg = plugin.greet("Marcus")
        assert "Marcus" in msg

    def test_counter_plugin_functional(self, loaded_registry):
        loaded_registry.activate("counter")
        plugin = loaded_registry.get("counter")
        plugin.increment("req")
        plugin.increment("req")
        assert plugin.get("req") == 2

    def test_cache_plugin_functional(self, loaded_registry):
        loaded_registry.activate("cache")
        plugin = loaded_registry.get("cache")
        plugin.set("k", "v")
        assert plugin.get("k") == "v"

    def test_formatter_plugin_functional(self, loaded_registry):
        loaded_registry.activate("formatter")
        plugin = loaded_registry.get("formatter")
        assert plugin.uppercase("hello") == "HELLO"
        assert plugin.slug("Hello World!") == "hello-world"

    def test_validator_plugin_functional(self, loaded_registry):
        loaded_registry.activate("validator")
        plugin = loaded_registry.get("validator")
        assert plugin.is_email("user@example.com") is True
        assert plugin.is_email("not-an-email") is False
