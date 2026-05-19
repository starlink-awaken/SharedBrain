from __future__ import annotations

"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: L0
Summary: bos plugin discoverability subcommands — list, info, demo (PRD-004).
Tags:
  - cli
  - plugin
  - discoverability
  - prd-004
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Plugins ≡ Module
# 内涵 ≝ {handle_plugin_list, handle_plugin_info,
#          handle_plugin_demo, register_plugins_parser}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Plugins)}
# 功能 ⊢ {List_Plugins, Show_Plugin_Info, Demo_Plugin, Register_Parser}
# =============================================================================
import sys
from pathlib import Path

import yaml

from .ui import console, create_table, print_error, print_info, print_warning

# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

_CONFIG_EXAMPLES_DIR = Path("config/plugins/examples")
_PLUGINS_LOADER_OPERATIONAL_ERRORS = (
    AttributeError,
    ImportError,
    KeyError,
    OSError,
    TypeError,
    ValueError,
    yaml.YAMLError,
)
_PLUGINS_LOADER_SUPPORTED_ERROR_MODULE_PREFIXES = (
    "builtins",
    "nucleus.Z_Spore.interfaces.plugin_loader",
    "yaml",
)


def _is_supported_plugins_loader_error(exc: BaseException) -> bool:
    module_name = type(exc).__module__
    return any(
        module_name == prefix or module_name.startswith(f"{prefix}.")
        for prefix in _PLUGINS_LOADER_SUPPORTED_ERROR_MODULE_PREFIXES
    )


def _read_yaml_plugins() -> list[dict]:
    """Return a list of plugin metadata dicts from ``config/plugins/examples``.

    Each entry in the returned list has at minimum: ``name``, ``version``,
    ``description``, ``capabilities`` (list), ``author``.
    """
    plugins: list[dict] = []
    base = _CONFIG_EXAMPLES_DIR
    if not base.is_dir():
        return plugins
    for candidate in sorted(base.iterdir()):
        if not candidate.is_dir():
            continue
        yaml_file = candidate / "plugin.yaml"
        if yaml_file.is_file():
            try:
                with yaml_file.open() as fh:
                    data: dict = yaml.safe_load(fh) or {}
                data.setdefault("name", candidate.name)
                data.setdefault("version", "0.0.0")
                data.setdefault("description", "(no description)")
                data.setdefault("capabilities", [])
                data.setdefault("author", "")
                data.setdefault("status", "enabled")
                plugins.append(data)
            except (yaml.YAMLError, ValueError, OSError):
                pass
    return plugins


def _loader_plugins() -> list[dict]:
    """Return plugin metadata dicts via :class:`PluginLoader`.

    Falls back gracefully if discovery fails (e.g. import errors, missing dirs).
    """
    try:
        from nucleus.Z_Spore.interfaces.plugin_loader import PluginLoader

        loader = PluginLoader()
        names = loader.discover()
        results: list[dict] = []
        for name in names:
            try:
                plugin = loader.load(name)
                meta = plugin.metadata
                results.append(
                    {
                        "name": meta.name,
                        "version": meta.version,
                        "description": meta.description,
                        "capabilities": meta.capabilities,
                        "author": getattr(meta, "author", ""),
                        "status": "enabled",
                    }
                )
            except _PLUGINS_LOADER_OPERATIONAL_ERRORS as exc:
                if not _is_supported_plugins_loader_error(exc):
                    raise
                results.append(
                    {
                        "name": name,
                        "version": "?",
                        "description": "(load error)",
                        "capabilities": [],
                        "author": "",
                        "status": "error",
                    }
                )
        return results
    except ImportError:
        return []


def _all_plugins() -> list[dict]:
    """Return merged plugin list from PluginLoader + config/plugins/examples YAML files.

    PluginLoader results take priority; YAML-only plugins are appended.
    """
    from_loader = _loader_plugins()
    loader_names = {p["name"] for p in from_loader}

    from_yaml = _read_yaml_plugins()
    yaml_only = [p for p in from_yaml if p["name"] not in loader_names]

    return from_loader + yaml_only


def _find_plugin(name: str) -> dict | None:
    """Return metadata dict for plugin *name*, or ``None`` if not found."""
    for plugin in _all_plugins():
        if plugin["name"] == name:
            return plugin
    return None


# ---------------------------------------------------------------------------
# Command handlers
# ---------------------------------------------------------------------------


def handle_plugin_list(args) -> None:  # noqa: ANN001
    """List all registered plugins in a rich table (offline capable)."""
    plugins = _all_plugins()

    if not plugins:
        print_info("No plugins found.")
        print_info(
            "Install plugins to ~/.sharedbrain/plugins/ or add YAML descriptors"
            " to config/plugins/examples/."
        )
        return

    table = create_table(
        "Available Plugins",
        ["Name", "Version", "Description", "Status"],
    )
    for p in plugins:
        table.add_row(
            p.get("name", "?"),
            p.get("version", "?"),
            p.get("description", ""),
            p.get("status", "enabled"),
        )
    console.print(table)


def handle_plugin_info(args) -> None:  # noqa: ANN001
    """Show full details for a single plugin: ``bos plugin info <name>``."""
    name: str = args.name
    plugin = _find_plugin(name)
    if plugin is None:
        print_error(f"Plugin {name!r} not found.")
        sys.exit(1)

    caps = plugin.get("capabilities", [])
    caps_str = ", ".join(caps) if caps else "(none)"

    console.print(f"\n[bold]Plugin:[/] {plugin['name']}")
    console.print(f"  [dim]Version:[/]     {plugin.get('version', '?')}")
    console.print(f"  [dim]Author:[/]      {plugin.get('author', '(unknown)')}")
    console.print(f"  [dim]Status:[/]      {plugin.get('status', 'enabled')}")
    console.print(f"  [dim]Description:[/] {plugin.get('description', '')}")
    console.print(f"  [dim]Capabilities:[/]{caps_str}")

    if plugin.get("eu_cost_per_call") is not None:
        console.print(f"  [dim]EU cost/call:[/] {plugin['eu_cost_per_call']}")
    if plugin.get("requires_network") is not None:
        console.print(f"  [dim]Needs network:[/]{plugin['requires_network']}")
    console.print()


def handle_plugin_demo(args) -> None:  # noqa: ANN001
    """Dry-run preview of a plugin (no execution): ``bos plugin demo <name>``."""
    name: str = args.name
    plugin = _find_plugin(name)
    if plugin is None:
        print_error(f"Plugin {name!r} not found.")
        sys.exit(1)

    caps = plugin.get("capabilities", [])
    cap_example = caps[0] if caps else "execute"

    console.print(f"\n[bold cyan]── Plugin Demo: {plugin['name']} ──[/]")
    console.print(f"[dim]Version:[/]     {plugin.get('version', '?')}")
    console.print(f"[dim]Description:[/] {plugin.get('description', '')}")
    console.print()
    console.print("[bold yellow]Example invocation (dry-run — nothing is executed):[/]")
    console.print(
        f"  bos call bos://execution/plugin/{plugin['name']}/{cap_example} "
        f'{{"payload": "example input"}}'
    )
    console.print()
    console.print("[dim]↳ This is a preview only.  No plugin code was executed.[/]")
    console.print()


# ---------------------------------------------------------------------------
# Parser registration
# ---------------------------------------------------------------------------


def register_plugins_parser(subparsers) -> None:  # noqa: ANN001
    """Extend the existing ``bos plugin`` subparser with PRD-004 subcommands.

    Specifically adds the ``demo`` subcommand (``list`` and ``info`` already
    exist from :func:`bin.bos_cli.plugin.register_plugin_parser`).

    This function is intentionally idempotent: if ``demo`` is already registered
    it returns silently.
    """
    # Locate the already-registered `plugin` parser in subparsers
    name_map: dict = getattr(subparsers, "_name_parser_map", {})
    plugin_parser = name_map.get("plugin")
    if plugin_parser is None:
        # `plugin` command not registered yet — nothing to extend.
        print_warning("plugins: 'plugin' subcommand not yet registered; skipping demo extension.")
        return

    # Find the subparsers action object inside the plugin parser.
    plugin_subs = None
    subparsers_group = getattr(plugin_parser, "_subparsers", None)
    if subparsers_group is not None:
        for action in getattr(subparsers_group, "_group_actions", []):
            if hasattr(action, "_name_parser_map"):
                plugin_subs = action
                break

    if plugin_subs is None:
        return

    # Guard against double-registration
    if "demo" in getattr(plugin_subs, "_name_parser_map", {}):
        return

    demo_p = plugin_subs.add_parser(
        "demo",
        help="Dry-run preview of what a plugin does (no execution)",
    )
    demo_p.add_argument("name", help="Plugin name (kebab-case)")
