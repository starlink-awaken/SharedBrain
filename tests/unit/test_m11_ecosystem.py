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
# Test M11 Ecosystem ≡ Test
# 内涵 ≝ {Test, M11, Ecosystem}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM11Ecosystem)}
# 功能 ⊢ {Test_M11, M11_Ecosystem, Ecosystem_Init}
# =============================================================================

"""
Tests for Workstream T: Ecosystem Scaling + Plugin Market CLI (M11).

Covers:
  - FileReaderPlugin (read_file, search_files, error handling, lifecycle)
  - PluginMarketAPI (list, get, install, search)
  - bos plugin publish (bosplug packaging)

Test count: ≥ 15 (actual: 19)
"""


import zipfile
from pathlib import Path

import pytest
import yaml

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

REGISTRY_PATH = Path(__file__).resolve().parents[2] / "config" / "plugin_registry.yaml"


# ===========================================================================
# FileReaderPlugin
# ===========================================================================


class TestFileReaderPlugin:
    """Tests for plugins/examples/file_reader/FileReaderPlugin."""

    @pytest.fixture()
    def plugin(self):
        from config.plugins.examples.file_reader import FileReaderPlugin

        return FileReaderPlugin()

    @pytest.fixture()
    def initialized_plugin(self, tmp_path):
        from config.plugins.examples.file_reader import FileReaderPlugin

        p = FileReaderPlugin()
        p.initialize({"base_path": str(tmp_path)})
        return p

    # ------------------------------------------------------------------
    # Lifecycle tests
    # ------------------------------------------------------------------

    def test_initialize_sets_base_path(self, plugin, tmp_path):
        """initialize() resolves and stores base_path from config."""
        plugin.initialize({"base_path": str(tmp_path)})
        assert plugin._initialized is True
        assert plugin._base_path == tmp_path.resolve()

    def test_initialize_defaults_to_cwd(self, plugin):
        """initialize() without config uses CWD as base_path."""
        plugin.initialize()
        assert plugin._initialized is True
        assert plugin._base_path == Path(".").resolve()

    def test_teardown_resets_initialized(self, initialized_plugin):
        """teardown() sets _initialized to False."""
        initialized_plugin.teardown()
        assert initialized_plugin._initialized is False

    def test_execute_before_init_raises(self, plugin):
        """execute() before initialize() raises RuntimeError."""
        with pytest.raises(RuntimeError, match="not initialized"):
            plugin.execute("read_file", {"path": "anything.txt"})

    def test_execute_unknown_action_raises(self, initialized_plugin):
        """execute() with unrecognised action raises ValueError."""
        with pytest.raises(ValueError, match="Unknown action"):
            initialized_plugin.execute("explode", {})

    # ------------------------------------------------------------------
    # Metadata
    # ------------------------------------------------------------------

    def test_metadata_returns_correct_name(self, plugin):
        """metadata.name is 'file-reader'."""
        assert plugin.metadata.name == "file-reader"

    def test_metadata_has_capabilities(self, plugin):
        """metadata.capabilities includes read_file and search_files."""
        caps = plugin.metadata.capabilities
        assert "read_file" in caps
        assert "search_files" in caps

    # ------------------------------------------------------------------
    # read_file action
    # ------------------------------------------------------------------

    def test_read_existing_file(self, initialized_plugin, tmp_path):
        """read_file returns success=True and file content."""
        f = tmp_path / "hello.txt"
        f.write_text("Hello, B-OS!")
        result = initialized_plugin.execute("read_file", {"path": "hello.txt"})
        assert result["success"] is True
        assert "Hello, B-OS!" in result["content"]
        assert result["size_bytes"] > 0

    def test_read_missing_file_returns_error(self, initialized_plugin):
        """read_file for a non-existent path returns success=False."""
        result = initialized_plugin.execute("read_file", {"path": "ghost.txt"})
        assert result["success"] is False
        assert "error" in result

    def test_read_disallowed_extension_returns_error(self, initialized_plugin, tmp_path):
        """read_file for a .exe (disallowed) extension returns success=False."""
        f = tmp_path / "bad.exe"
        f.write_bytes(b"\x00\x01")
        result = initialized_plugin.execute("read_file", {"path": "bad.exe"})
        assert result["success"] is False
        assert "not allowed" in result["error"]

    def test_read_file_truncation_flag(self, initialized_plugin, tmp_path):
        """truncated flag is True for files > 10 000 chars."""
        f = tmp_path / "big.txt"
        f.write_text("x" * 15_000)
        result = initialized_plugin.execute("read_file", {"path": "big.txt"})
        assert result["success"] is True
        assert result["truncated"] is True
        assert len(result["content"]) == 10_000

    # ------------------------------------------------------------------
    # search_files action
    # ------------------------------------------------------------------

    def test_search_files_by_name(self, initialized_plugin, tmp_path):
        """search_files matches files whose names contain the query string."""
        (tmp_path / "notes_alpha.md").write_text("some content")
        (tmp_path / "readme.md").write_text("other content")
        result = initialized_plugin.execute(
            "search_files", {"query": "notes", "directory": str(tmp_path)}
        )
        assert result["success"] is True
        assert result["count"] >= 1
        names = [m["name"] for m in result["matches"]]
        assert any("notes" in n for n in names)

    def test_search_files_by_content(self, initialized_plugin, tmp_path):
        """search_files matches files whose content contains the query string."""
        f = tmp_path / "data.txt"
        f.write_text("The answer is forty-two")
        (tmp_path / "other.txt").write_text("nothing relevant here")
        result = initialized_plugin.execute(
            "search_files", {"query": "forty-two", "directory": str(tmp_path)}
        )
        assert result["success"] is True
        assert result["count"] >= 1
        assert any("data.txt" in m["name"] for m in result["matches"])

    def test_search_files_missing_directory_returns_error(self, initialized_plugin, tmp_path):
        """search_files on non-existent directory returns success=False."""
        result = initialized_plugin.execute(
            "search_files", {"query": "x", "directory": str(tmp_path / "no_such_dir")}
        )
        assert result["success"] is False
        assert "error" in result


# ===========================================================================
# PluginMarketAPI
# ===========================================================================


def _make_test_registry(tmp_path: Path, plugins: list[dict] | None = None) -> Path:
    """Write a minimal plugin_registry.yaml to *tmp_path* and return its path."""
    if plugins is None:
        plugins = [
            {
                "name": "alpha-tool",
                "version": "1.0.0",
                "description": "Alpha tooling plugin",
                "author": "Alice",
                "tags": ["utility", "alpha"],
                "download_url": "https://example.com/alpha",
                "downloads": 10,
                "rating": 4.5,
            },
            {
                "name": "beta-search",
                "version": "2.0.0",
                "description": "Search the web with beta engine",
                "author": "Bob",
                "tags": ["search", "web"],
                "download_url": "https://example.com/beta",
                "downloads": 5,
                "rating": 3.8,
            },
            {
                "name": "gamma-util",
                "version": "0.9.0",
                "description": "General purpose gamma utility",
                "author": "Carol",
                "tags": ["utility"],
                "download_url": "",
                "downloads": 0,
                "rating": 0.0,
            },
        ]
    reg = tmp_path / "plugin_registry.yaml"
    reg.write_text(yaml.dump({"plugins": plugins}))
    return reg


class TestPluginMarketAPI:
    """Tests for organs/D-Gateway/organs/plugin_market_api.PluginMarketAPI."""

    @pytest.fixture()
    def api(self, tmp_path):
        from organs.D_Gateway.organs.plugin_market_api import PluginMarketAPI

        return PluginMarketAPI(registry_path=_make_test_registry(tmp_path))

    # ------------------------------------------------------------------
    # list_plugins
    # ------------------------------------------------------------------

    def test_list_plugins_returns_all(self, api):
        """list_plugins() returns all 3 test registry entries."""
        plugins = api.list_plugins()
        assert len(plugins) == 3
        names = {p["name"] for p in plugins}
        assert "alpha-tool" in names
        assert "beta-search" in names
        assert "gamma-util" in names

    def test_list_plugins_with_tag_filter(self, api):
        """list_plugins(tag='utility') returns only utility-tagged plugins."""
        plugins = api.list_plugins(tag="utility")
        assert len(plugins) == 2
        assert all("utility" in p["tags"] for p in plugins)

    def test_list_plugins_unknown_tag_returns_empty(self, api):
        """list_plugins(tag='nonexistent') returns empty list."""
        assert api.list_plugins(tag="nonexistent") == []

    # ------------------------------------------------------------------
    # get_plugin
    # ------------------------------------------------------------------

    def test_get_plugin_known(self, api):
        """get_plugin('alpha-tool') returns the correct dict."""
        p = api.get_plugin("alpha-tool")
        assert p is not None
        assert p["name"] == "alpha-tool"
        assert p["version"] == "1.0.0"
        assert p["rating"] == 4.5

    def test_get_plugin_unknown_returns_none(self, api):
        """get_plugin for unknown name returns None."""
        assert api.get_plugin("does-not-exist") is None

    # ------------------------------------------------------------------
    # install_plugin
    # ------------------------------------------------------------------

    def test_install_plugin_increments_downloads(self, api):
        """install_plugin() increments the download counter."""
        before = api.get_plugin("alpha-tool")["downloads"]
        result = api.install_plugin("alpha-tool")
        assert result["success"] is True
        assert result["plugin"] == "alpha-tool"
        after = api.get_plugin("alpha-tool")["downloads"]
        assert after == before + 1

    def test_install_plugin_unknown_returns_error(self, api):
        """install_plugin for unknown plugin returns success=False."""
        result = api.install_plugin("phantom-plugin")
        assert result["success"] is False
        assert "error" in result

    def test_install_plugin_returns_installed_at_timestamp(self, api):
        """install_plugin() includes an installed_at timestamp."""
        result = api.install_plugin("beta-search")
        assert "installed_at" in result
        assert isinstance(result["installed_at"], float)

    # ------------------------------------------------------------------
    # search_plugins
    # ------------------------------------------------------------------

    def test_search_plugins_by_name(self, api):
        """search_plugins('alpha') finds alpha-tool."""
        results = api.search_plugins("alpha")
        assert any(p["name"] == "alpha-tool" for p in results)

    def test_search_plugins_by_description(self, api):
        """search_plugins('web') finds beta-search via description."""
        results = api.search_plugins("web")
        assert any(p["name"] == "beta-search" for p in results)

    def test_search_plugins_by_tag(self, api):
        """search_plugins('utility') finds plugins tagged 'utility'."""
        results = api.search_plugins("utility")
        assert len(results) >= 2

    def test_search_plugins_no_match_returns_empty(self, api):
        """search_plugins with no match returns empty list."""
        results = api.search_plugins("zzz_no_match_zzz")
        assert results == []

    # ------------------------------------------------------------------
    # real registry smoke test
    # ------------------------------------------------------------------

    def test_real_registry_loads(self):
        """The real config/plugin_registry.yaml loads with ≥3 plugins."""
        from organs.D_Gateway.organs.plugin_market_api import PluginMarketAPI

        api = PluginMarketAPI(registry_path=REGISTRY_PATH)
        plugins = api.list_plugins()
        assert len(plugins) >= 3, f"Expected ≥3 plugins, got {len(plugins)}"

    def test_real_registry_has_file_reader(self):
        """The real registry includes a file-reader entry."""
        from organs.D_Gateway.organs.plugin_market_api import PluginMarketAPI

        api = PluginMarketAPI(registry_path=REGISTRY_PATH)
        p = api.get_plugin("file-reader")
        assert p is not None
        assert p["name"] == "file-reader"


# ===========================================================================
# bos plugin publish
# ===========================================================================


class TestPublishPlugin:
    """Tests for handle_plugin_publish / publish workflow."""

    @pytest.fixture()
    def sample_plugin_dir(self, tmp_path):
        """Create a minimal plugin directory with plugin.yaml and __init__.py."""
        plugin_dir = tmp_path / "my-plugin"
        plugin_dir.mkdir()
        (plugin_dir / "plugin.yaml").write_text(
            "name: my-plugin\nversion: 1.2.3\ndescription: Test plugin\nauthor: Tester\n"
        )
        (plugin_dir / "__init__.py").write_text('"""My plugin."""\n')
        return plugin_dir

    def test_publish_creates_bosplug(self, sample_plugin_dir, tmp_path):
        """publish_plugin creates a valid .bosplug ZIP file."""
        from bin.bos_cli.plugin import handle_plugin_publish

        out_path = tmp_path / "my-plugin-1.2.3.bosplug"

        class FakeArgs:
            plugin_dir = str(sample_plugin_dir)
            out = str(out_path)

        handle_plugin_publish(FakeArgs())
        assert out_path.exists()
        assert out_path.stat().st_size > 0
        # Must be a valid ZIP
        with zipfile.ZipFile(out_path) as zf:
            names = zf.namelist()
        assert "plugin.yaml" in names
        assert "__init__.py" in names

    def test_publish_default_output_name(self, sample_plugin_dir, tmp_path, monkeypatch):
        """publish without --out generates <name>-<version>.bosplug in CWD."""
        monkeypatch.chdir(tmp_path)
        from bin.bos_cli.plugin import handle_plugin_publish

        class FakeArgs:
            plugin_dir = str(sample_plugin_dir)
            out = None

        handle_plugin_publish(FakeArgs())
        expected = tmp_path / "my-plugin-1.2.3.bosplug"
        assert expected.exists()

    def test_publish_missing_dir_raises(self, tmp_path):
        """publish on a non-existent directory calls sys.exit(1)."""
        from bin.bos_cli.plugin import handle_plugin_publish

        class FakeArgs:
            plugin_dir = str(tmp_path / "no_such_dir")
            out = None

        with pytest.raises(SystemExit) as exc_info:
            handle_plugin_publish(FakeArgs())
        assert exc_info.value.code == 1

    def test_publish_missing_manifest_raises(self, tmp_path):
        """publish on a dir without plugin.yaml calls sys.exit(1)."""
        from bin.bos_cli.plugin import handle_plugin_publish

        empty_dir = tmp_path / "empty-plugin"
        empty_dir.mkdir()

        class FakeArgs:
            plugin_dir = str(empty_dir)
            out = None

        with pytest.raises(SystemExit) as exc_info:
            handle_plugin_publish(FakeArgs())
        assert exc_info.value.code == 1

    def test_publish_bosplug_contains_all_files(self, sample_plugin_dir, tmp_path):
        """The .bosplug archive includes every non-hidden file in the plugin dir."""
        (sample_plugin_dir / "README.md").write_text("# My Plugin")
        subdir = sample_plugin_dir / "helpers"
        subdir.mkdir()
        (subdir / "util.py").write_text("# helper")

        from bin.bos_cli.plugin import handle_plugin_publish

        out_path = tmp_path / "output.bosplug"

        class FakeArgs:
            plugin_dir = str(sample_plugin_dir)
            out = str(out_path)

        handle_plugin_publish(FakeArgs())
        with zipfile.ZipFile(out_path) as zf:
            names = set(zf.namelist())
        assert "plugin.yaml" in names
        assert "__init__.py" in names
        assert "README.md" in names
        assert str(Path("helpers") / "util.py") in names
