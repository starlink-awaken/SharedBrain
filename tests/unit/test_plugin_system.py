"""
Tests for Workstream K: Plugin Standard — nucleus/interfaces/plugin_*.py
and bin/bos_cli/plugin.py.

Test count: 16 (≥15 required)
"""
from __future__ import annotations

import argparse
import asyncio
import sys
import textwrap
from unittest.mock import AsyncMock, patch

import pytest

# ---------------------------------------------------------------------------
# Helpers — in-memory mock plugin (no disk required)
# ---------------------------------------------------------------------------


def _make_mock_plugin_class(
    name: str = "test-plugin",
    version: str = "1.0.0",
    description: str = "A mock plugin for testing",
):
    """Return a concrete SynapsePlugin subclass (never touches disk)."""
    from nucleus.interfaces.plugin_interface import PluginMetadata, SynapsePlugin

    class MockPlugin(SynapsePlugin):
        @property
        def metadata(self) -> PluginMetadata:
            return PluginMetadata(
                name=name,
                version=version,
                description=description,
                author="Test Author",
                capabilities=["test_cap"],
                eu_cost_per_call=0.05,
                requires_network=False,
            )

        async def init(self, config: dict) -> None:
            self._config = config

        async def execute(self, task: dict) -> dict:
            return {
                "success": True,
                "output": {"echo": task.get("payload", {})},
                "error": None,
                "eu_consumed": self.metadata.eu_cost_per_call,
            }

    return MockPlugin


# ===========================================================================
# K2 — PluginMetadata tests
# ===========================================================================


class TestPluginMetadata:
    def test_required_fields_set_correctly(self):
        from nucleus.interfaces.plugin_interface import PluginMetadata

        meta = PluginMetadata(name="my-plugin", version="2.3.4", description="Does stuff")
        assert meta.name == "my-plugin"
        assert meta.version == "2.3.4"
        assert meta.description == "Does stuff"

    def test_optional_fields_default_values(self):
        from nucleus.interfaces.plugin_interface import PluginMetadata

        meta = PluginMetadata(name="x", version="0.1.0", description="y")
        assert meta.author == ""
        assert meta.capabilities == []
        assert meta.eu_cost_per_call == pytest.approx(0.1)
        assert meta.requires_network is False

    def test_explicit_optional_fields(self):
        from nucleus.interfaces.plugin_interface import PluginMetadata

        meta = PluginMetadata(
            name="net-plugin",
            version="1.0.0",
            description="Needs net",
            author="Alice",
            capabilities=["web_search"],
            eu_cost_per_call=0.5,
            requires_network=True,
        )
        assert meta.author == "Alice"
        assert meta.capabilities == ["web_search"]
        assert meta.eu_cost_per_call == pytest.approx(0.5)
        assert meta.requires_network is True


# ===========================================================================
# K2 — SynapsePlugin ABC tests
# ===========================================================================


class TestSynapsePluginABC:
    def test_cannot_instantiate_abstract_class_directly(self):
        from nucleus.interfaces.plugin_interface import SynapsePlugin

        with pytest.raises(TypeError):
            SynapsePlugin()  # type: ignore[abstract]

    def test_concrete_subclass_can_be_instantiated(self):
        MockPlugin = _make_mock_plugin_class()
        plugin = MockPlugin()
        assert plugin is not None

    def test_metadata_property_returns_correct_values(self):
        MockPlugin = _make_mock_plugin_class(name="echo-plugin", version="3.0.0")
        plugin = MockPlugin()
        assert plugin.metadata.name == "echo-plugin"
        assert plugin.metadata.version == "3.0.0"

    def test_repr_contains_class_name_and_metadata(self):
        MockPlugin = _make_mock_plugin_class(name="repr-plugin", version="0.0.1")
        plugin = MockPlugin()
        r = repr(plugin)
        assert "repr-plugin" in r
        assert "0.0.1" in r

    def test_execute_returns_correct_result_schema(self):
        MockPlugin = _make_mock_plugin_class()
        plugin = MockPlugin()
        result = asyncio.get_event_loop().run_until_complete(
            plugin.execute({"task_id": "t1", "action": "ping", "payload": {"k": "v"}})
        )
        assert "success" in result
        assert "output" in result
        assert "error" in result
        assert "eu_consumed" in result
        assert result["success"] is True
        assert result["error"] is None

    def test_cleanup_default_is_noop(self):
        MockPlugin = _make_mock_plugin_class()
        plugin = MockPlugin()
        # Should not raise
        asyncio.get_event_loop().run_until_complete(plugin.cleanup())

    def test_subclass_missing_execute_raises(self):
        from nucleus.interfaces.plugin_interface import PluginMetadata, SynapsePlugin

        class Incomplete(SynapsePlugin):
            @property
            def metadata(self) -> PluginMetadata:
                return PluginMetadata(name="x", version="1", description="x")

            async def init(self, config: dict) -> None:
                pass

            # execute() intentionally omitted

        with pytest.raises(TypeError):
            Incomplete()  # type: ignore[abstract]


# ===========================================================================
# K3 — PluginLoader tests
# ===========================================================================


class TestPluginLoader:
    def test_discover_returns_empty_when_dirs_dont_exist(self, tmp_path):
        from nucleus.interfaces.plugin_loader import PluginLoader

        non_existent = [tmp_path / "does_not_exist", tmp_path / "also_missing"]
        loader = PluginLoader(plugin_dirs=non_existent)
        assert loader.discover() == []

    def test_list_loaded_empty_initially(self, tmp_path):
        from nucleus.interfaces.plugin_loader import PluginLoader

        loader = PluginLoader(plugin_dirs=[tmp_path])
        assert loader.list_loaded() == []

    def test_get_returns_none_for_unknown_plugin(self, tmp_path):
        from nucleus.interfaces.plugin_loader import PluginLoader

        loader = PluginLoader(plugin_dirs=[tmp_path])
        assert loader.get("nonexistent") is None

    def test_load_from_path_loads_valid_plugin(self, tmp_path):
        """Create a minimal plugin on disk and load it."""
        from nucleus.interfaces.plugin_loader import PluginLoader

        # Build plugin directory
        plugin_dir = tmp_path / "hello-plugin"
        plugin_dir.mkdir()

        (plugin_dir / "plugin.yaml").write_text(
            textwrap.dedent("""\
                name: hello-plugin
                version: 1.0.0
                description: "Hello world plugin"
                author: "Tester"
                capabilities: []
                eu_cost_per_call: 0.1
                requires_network: false
            """)
        )

        (plugin_dir / "__init__.py").write_text(
            textwrap.dedent("""\
                from nucleus.interfaces.plugin_interface import SynapsePlugin, PluginMetadata

                class HelloPlugin(SynapsePlugin):
                    @property
                    def metadata(self):
                        return PluginMetadata(
                            name="hello-plugin",
                            version="1.0.0",
                            description="Hello world plugin",
                        )
                    async def init(self, config):
                        pass
                    async def execute(self, task):
                        return {"success": True, "output": "hello", "error": None, "eu_consumed": 0.1}

                plugin_class = HelloPlugin
            """)
        )

        loader = PluginLoader(plugin_dirs=[tmp_path])
        plugin = loader._load_from_path(plugin_dir)
        assert plugin is not None
        assert plugin.metadata.name == "hello-plugin"

    def test_load_all_skips_failing_plugins(self, tmp_path, caplog):
        import logging

        from nucleus.interfaces.plugin_loader import PluginLoader

        bad_dir = tmp_path / "bad-plugin"
        bad_dir.mkdir()
        (bad_dir / "plugin.yaml").write_text("name: bad-plugin\nversion: 1.0.0\ndescription: bad\n")
        (bad_dir / "__init__.py").write_text("raise ImportError('oops')\nplugin_class = None\n")

        loader = PluginLoader(plugin_dirs=[tmp_path])
        with caplog.at_level(logging.WARNING):
            result = loader.load_all()
        # Should not raise; bad plugin is skipped
        assert "bad-plugin" not in result

    def test_discover_finds_valid_plugin_dirs(self, tmp_path):
        from nucleus.interfaces.plugin_loader import PluginLoader

        plugin_dir = tmp_path / "found-plugin"
        plugin_dir.mkdir()
        (plugin_dir / "plugin.yaml").write_text("name: found-plugin\nversion: 1.0.0\ndescription: f\n")
        (plugin_dir / "__init__.py").write_text("")

        loader = PluginLoader(plugin_dirs=[tmp_path])
        discovered = loader.discover()
        assert "found-plugin" in discovered


# ===========================================================================
# K4 — SandboxConfig & PluginSandbox tests
# ===========================================================================


class TestSandboxConfig:
    def test_default_timeout(self):
        from nucleus.interfaces.plugin_sandbox import SandboxConfig

        cfg = SandboxConfig()
        assert cfg.timeout_seconds == pytest.approx(30.0)

    def test_default_max_eu_cost(self):
        from nucleus.interfaces.plugin_sandbox import SandboxConfig

        cfg = SandboxConfig()
        assert cfg.max_eu_cost == pytest.approx(10.0)

    def test_default_allow_network(self):
        from nucleus.interfaces.plugin_sandbox import SandboxConfig

        cfg = SandboxConfig()
        assert cfg.allow_network is True

    def test_default_memory_limit(self):
        from nucleus.interfaces.plugin_sandbox import SandboxConfig

        cfg = SandboxConfig()
        assert cfg.memory_limit_mb == 256


class TestPluginSandbox:
    def test_sandbox_timeout_handling(self):
        """PluginSandbox.run returns error result when subprocess times out."""
        from nucleus.interfaces.plugin_sandbox import PluginSandbox, SandboxConfig

        sandbox = PluginSandbox(SandboxConfig(timeout_seconds=0.01))

        async def _run():
            # Patch _execute_subprocess to simulate timeout
            with patch.object(
                sandbox,
                "_execute_subprocess",
                new_callable=AsyncMock,
                return_value={
                    "success": False,
                    "output": None,
                    "error": "timeout after 0.01s",
                    "eu_consumed": 0.0,
                },
            ):
                return await sandbox.run("slow-plugin", {"task_id": "t1"})

        result = asyncio.get_event_loop().run_until_complete(_run())
        assert result["success"] is False
        assert "timeout" in result["error"]

    def test_build_runner_command_structure(self):
        from nucleus.interfaces.plugin_sandbox import PluginSandbox

        sandbox = PluginSandbox()
        cmd = sandbox._build_runner_command("my-plugin", "/tmp/task.json")
        assert cmd[0] == sys.executable
        assert "nucleus.interfaces._plugin_runner" in cmd
        assert "my-plugin" in cmd
        assert "/tmp/task.json" in cmd


# ===========================================================================
# K5 — CLI parser tests
# ===========================================================================


class TestPluginCLIParser:
    def test_register_plugin_parser_creates_plugin_subcommand(self):
        """register_plugin_parser adds 'plugin' to subparsers without error."""
        from bin.bos_cli.plugin import register_plugin_parser

        parser = argparse.ArgumentParser()
        subparsers = parser.add_subparsers(dest="command")
        register_plugin_parser(subparsers)

        args = parser.parse_args(["plugin", "list"])
        assert args.command == "plugin"
        assert args.plugin_cmd == "list"

    def test_plugin_install_subcommand_accepts_source(self):
        from bin.bos_cli.plugin import register_plugin_parser

        parser = argparse.ArgumentParser()
        subparsers = parser.add_subparsers(dest="command")
        register_plugin_parser(subparsers)

        args = parser.parse_args(["plugin", "install", "/some/path"])
        assert args.plugin_cmd == "install"
        assert args.source == "/some/path"

    def test_plugin_remove_subcommand_accepts_name(self):
        from bin.bos_cli.plugin import register_plugin_parser

        parser = argparse.ArgumentParser()
        subparsers = parser.add_subparsers(dest="command")
        register_plugin_parser(subparsers)

        args = parser.parse_args(["plugin", "remove", "my-plugin"])
        assert args.plugin_cmd == "remove"
        assert args.name == "my-plugin"

    def test_plugin_info_subcommand_accepts_name(self):
        from bin.bos_cli.plugin import register_plugin_parser

        parser = argparse.ArgumentParser()
        subparsers = parser.add_subparsers(dest="command")
        register_plugin_parser(subparsers)

        args = parser.parse_args(["plugin", "info", "my-plugin"])
        assert args.plugin_cmd == "info"
        assert args.name == "my-plugin"
