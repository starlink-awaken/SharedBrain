from __future__ import annotations

"""
---
Type: Tool
Status: ACTIVE
Version: 1.1.0
Owner: "@Builder"
Layer: L0
Summary: bos plugin subcommands — install, list, remove, info.
Tags:
  - cli
  - plugin
  - extensibility
  - m5
Authority: nucleus/Z-Core/L2-Law/plugin-spec.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Plugin ≡ Module
# 内涵 ≝ {Plugin}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Plugin)}
# 功能 ⊢ {Init_Plugin, Execute_Plugin, Validate_Plugin}
# =============================================================================



import argparse
import json
import shutil
import sys
from pathlib import Path

import yaml

from .ui import (
    console,
    create_table,
    print_error_payload,
    print_info,
    print_success,
    print_warning,
)

_PLUGIN_HOME = Path.home() / ".sharedbrain" / "plugins"

_PLUGIN_LIST_OPERATIONAL_ERRORS = (
    AttributeError,
    ImportError,
    KeyError,
    OSError,
    TypeError,
    ValueError,
    yaml.YAMLError,
)
_PLUGIN_LIST_SUPPORTED_ERROR_MODULE_PREFIXES = (
    "builtins",
    "nucleus.Z_Spore.interfaces.plugin_loader",
    "yaml",
)


def _is_supported_plugin_list_error(exc: BaseException) -> bool:
    module_name = type(exc).__module__
    return any(
        module_name == prefix or module_name.startswith(f"{prefix}.")
        for prefix in _PLUGIN_LIST_SUPPORTED_ERROR_MODULE_PREFIXES
    )


# ---------------------------------------------------------------------------
# Handlers
# ---------------------------------------------------------------------------


def handle_plugin_list(args: argparse.Namespace) -> None:
    """List installed plugins with name / version / description."""
    from nucleus.Z_Spore.interfaces.plugin_loader import PluginLoader

    is_json = getattr(args, "json", False)
    loader = PluginLoader()
    names = loader.discover()

    if not names:
        if is_json:
            print(json.dumps([]))
        else:
            print_info("No plugins installed.")
        return

    plugins_data = []
    table = create_table("Installed Plugins", ["Name", "Version", "Description"])

    for name in names:
        try:
            plugin = loader.load(name)
            meta = plugin.metadata
            plugins_data.append(
                {
                    "name": meta.name,
                    "version": meta.version,
                    "description": meta.description,
                    "status": "active",
                }
            )
            if not is_json:
                table.add_row(meta.name, meta.version, meta.description)
        except _PLUGIN_LIST_OPERATIONAL_ERRORS as exc:
            if not _is_supported_plugin_list_error(exc):
                raise
            plugins_data.append({"name": name, "status": "error", "error": str(exc)})
            if not is_json:
                table.add_row(name, "[red]error[/]", str(exc))

    if is_json:
        print(json.dumps(plugins_data, indent=2))
    else:
        console.print(table)


def handle_plugin_install(args: argparse.Namespace) -> None:
    """Install plugin from a local path: ``bos plugin install <source>``."""
    source = Path(args.source).expanduser().resolve()
    is_json = getattr(args, "json", False)

    if not source.is_dir():
        if is_json:
            print(
                json.dumps(
                    {
                        "status": "error",
                        "message": f"Source path does not exist or is not a directory: {source}",
                    }
                )
            )
            sys.exit(1)
        print_error_payload(
            {
                "error": {
                    "code": "invalid_source",
                    "message": f"Source path does not exist: {source}",
                }
            },
            "Install Error",
        )
        sys.exit(1)

    yaml_path = source / "plugin.yaml"
    if not yaml_path.is_file():
        if is_json:
            print(json.dumps({"status": "error", "message": f"No plugin.yaml found in {source}"}))
            sys.exit(1)
        print_error_payload(
            {"error": {"code": "missing_manifest", "message": f"No plugin.yaml found in {source}"}},
            "Install Error",
        )
        sys.exit(1)

    with yaml_path.open() as fh:
        raw: dict = yaml.safe_load(fh) or {}

    plugin_name: str = raw.get("name", "")
    if not plugin_name:
        if is_json:
            print(
                json.dumps(
                    {"status": "error", "message": "plugin.yaml must contain a 'name' field."}
                )
            )
            sys.exit(1)
        print_error_payload(
            {
                "error": {
                    "code": "invalid_manifest",
                    "message": "plugin.yaml must contain a 'name' field.",
                }
            },
            "Install Error",
        )
        sys.exit(1)

    dest = _PLUGIN_HOME / plugin_name
    _PLUGIN_HOME.mkdir(parents=True, exist_ok=True)

    if dest.exists():
        if not is_json:
            print_warning(f"Plugin {plugin_name!r} already installed at {dest}. Overwriting…")
        shutil.rmtree(dest)

    shutil.copytree(source, dest)
    if is_json:
        print(json.dumps({"status": "success", "plugin_name": plugin_name, "path": str(dest)}))
    else:
        print_success(f"Plugin {plugin_name!r} installed to {dest}")


def handle_plugin_remove(args: argparse.Namespace) -> None:
    """Remove plugin: ``bos plugin remove <name>``."""
    name: str = args.name
    dest = _PLUGIN_HOME / name
    is_json = getattr(args, "json", False)

    if not dest.is_dir():
        if is_json:
            print(json.dumps({"status": "error", "message": f"Plugin {name!r} is not installed"}))
            sys.exit(1)
        print_error_payload(
            {
                "error": {
                    "code": "not_installed",
                    "message": f"Plugin {name!r} is not installed at {dest}",
                }
            },
            "Remove Error",
        )
        sys.exit(1)

    shutil.rmtree(dest)
    if is_json:
        print(json.dumps({"status": "success", "message": f"Plugin {name!r} removed"}))
    else:
        print_success(f"Plugin {name!r} removed.")


def handle_plugin_search(args: argparse.Namespace) -> None:
    """Search the plugin registry: ``bos plugin search <query> [--tag TAG]``."""
    from pathlib import Path

    import yaml

    is_json = getattr(args, "json", False)
    registry_path = Path(__file__).resolve().parents[2] / "config" / "plugin_registry.yaml"

    if not registry_path.is_file():
        if is_json:
            print(
                json.dumps(
                    {"status": "error", "message": f"Plugin registry not found at {registry_path}"}
                )
            )
            sys.exit(1)
        print_error_payload(
            {
                "error": {
                    "code": "registry_not_found",
                    "message": f"Plugin registry not found at {registry_path}",
                }
            },
            "Search Error",
        )
        sys.exit(1)

    with registry_path.open() as fh:
        raw: dict = yaml.safe_load(fh) or {}

    plugins: list[dict] = raw.get("plugins", [])
    query: str = getattr(args, "query", "").lower().strip()
    tag_filter: str = getattr(args, "tag", None)
    if tag_filter:
        tag_filter = tag_filter.lower().strip()

    results: list[dict] = []
    for entry in plugins:
        if tag_filter:
            entry_tags = [t.lower() for t in entry.get("tags", [])]
            if tag_filter not in entry_tags:
                continue
        if query:
            name_match = query in entry.get("name", "").lower()
            desc_match = query in entry.get("description", "").lower()
            tag_match = any(query in t.lower() for t in entry.get("tags", []))
            if not (name_match or desc_match or tag_match):
                continue
        results.append(entry)

    if not results:
        if is_json:
            print(json.dumps([]))
        else:
            print_info("No plugins found matching your query.")
        return

    if is_json:
        print(json.dumps(results, indent=2))
        return

    table = create_table(
        f"Plugin Registry — {len(results)} result(s)",
        ["Name", "Version", "Description", "Capabilities", "EU/call"],
    )
    for entry in results:
        caps = ", ".join(entry.get("capabilities", []))
        table.add_row(
            entry.get("name", ""),
            entry.get("version", ""),
            entry.get("description", ""),
            caps,
            str(entry.get("eu_cost_per_call", "")),
        )

    console.print(table)


def handle_plugin_info(args: argparse.Namespace) -> None:
    """Show plugin details: ``bos plugin info <name>``."""
    from nucleus.Z_Spore.interfaces.plugin_loader import PluginLoader

    is_json = getattr(args, "json", False)

    loader = PluginLoader()
    try:
        plugin = loader.load(args.name)
    except FileNotFoundError:
        if is_json:
            print(json.dumps({"status": "error", "message": f"Plugin {args.name!r} not found."}))
            sys.exit(1)
        print_error_payload(
            {"error": {"code": "not_found", "message": f"Plugin {args.name!r} not found."}},
            "Info Error",
        )
        sys.exit(1)
    except (ImportError, AttributeError, OSError) as exc:
        if is_json:
            print(json.dumps({"status": "error", "message": str(exc)}))
            sys.exit(1)
        print_error_payload({"error": {"code": "load_failed", "message": str(exc)}}, "Info Error")
        sys.exit(1)

    meta = plugin.metadata

    if is_json:
        print(
            json.dumps(
                {
                    "name": meta.name,
                    "version": meta.version,
                    "description": meta.description,
                    "author": meta.author,
                    "capabilities": meta.capabilities,
                    "eu_cost_per_call": meta.eu_cost_per_call,
                    "requires_network": meta.requires_network,
                },
                indent=2,
            )
        )
        return

    console.rule(f"[bold cyan]Plugin: {meta.name}")
    console.print(f"[bold]Version:[/]      {meta.version}")
    console.print(f"[bold]Description:[/]  {meta.description}")
    console.print(f"[bold]Author:[/]       {meta.author or '(unknown)'}")
    console.print(f"[bold]Capabilities:[/] {', '.join(meta.capabilities) or '(none)'}")
    console.print(f"[bold]EU/call:[/]      {meta.eu_cost_per_call}")
    console.print(f"[bold]Network:[/]      {'yes' if meta.requires_network else 'no'}")


def handle_plugin_publish(args: argparse.Namespace) -> None:
    """Package plugin directory into a ``.bosplug`` ZIP archive."""
    import zipfile
    from pathlib import Path as _Path

    import yaml

    is_json = getattr(args, "json", False)
    src = _Path(args.plugin_dir).resolve()

    if not src.exists():
        if is_json:
            print(
                json.dumps(
                    {"status": "error", "message": f"Directory not found: {args.plugin_dir}"}
                )
            )
            sys.exit(1)
        print_error_payload(
            {
                "error": {
                    "code": "dir_not_found",
                    "message": f"Directory not found: {args.plugin_dir}",
                }
            },
            "Publish Error",
        )
        sys.exit(1)

    manifest_path = src / "plugin.yaml"
    if not manifest_path.is_file():
        if is_json:
            print(json.dumps({"status": "error", "message": "plugin.yaml not found"}))
            sys.exit(1)
        print_error_payload(
            {
                "error": {
                    "code": "missing_manifest",
                    "message": "plugin.yaml not found in plugin directory",
                }
            },
            "Publish Error",
        )
        sys.exit(1)

    try:
        with manifest_path.open() as fh:
            manifest: dict = yaml.safe_load(fh) or {}
    except (yaml.YAMLError, ValueError, OSError) as exc:
        if is_json:
            print(json.dumps({"status": "error", "message": f"Failed to parse plugin.yaml: {exc}"}))
            sys.exit(1)
        print_error_payload(
            {
                "error": {
                    "code": "invalid_manifest",
                    "message": f"Failed to parse plugin.yaml: {exc}",
                }
            },
            "Publish Error",
        )
        sys.exit(1)

    name: str = manifest.get("name") or src.name
    version: str = manifest.get("version") or "0.0.1"
    output_path = _Path(args.out) if args.out else _Path(f"{name}-{version}.bosplug")

    with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for file in sorted(src.rglob("*")):
            if file.is_file() and not file.name.startswith("."):
                zf.write(file, file.relative_to(src))

    size = output_path.stat().st_size
    if is_json:
        print(json.dumps({"status": "success", "file": str(output_path), "size": size}))
    else:
        print_success(f"Published: {output_path}  ({size} bytes)")


# ---------------------------------------------------------------------------
# Parser registration
# ---------------------------------------------------------------------------


def register_plugin_parser(subparsers: argparse._SubParsersAction) -> None:
    """Register the ``plugin`` subcommand and its sub-subcommands."""
    plugin_parser = subparsers.add_parser(
        "plugin",
        help="Local SynapsePlugin packaging and installation",
        description=(
            "Local SynapsePlugin packaging and installation surface.\n"
            "Use bos plugin for local install, list, remove, publish, and demo\n"
            "workflows around .bosplug-compatible plugin packages.\n"
            "Use bos ext for market, Git, and federation extension lifecycle management."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  bos plugin search search-web\n"
            "  bos plugin install ./my-plugin\n"
            "  bos plugin list --json\n"
        ),
    )
    plugin_parser.add_argument(
        "--json", action="store_true", default=False, help="Output as machine-readable JSON"
    )

    plugin_subparsers = plugin_parser.add_subparsers(dest="plugin_cmd", required=True)

    plugin_subparsers.add_parser("list", help="List installed plugins")

    install_p = plugin_subparsers.add_parser("install", help="Install a plugin from a local path")
    install_p.add_argument("source", help="Path to plugin directory")

    remove_p = plugin_subparsers.add_parser("remove", help="Remove an installed plugin by name")
    remove_p.add_argument("name", help="Plugin name (kebab-case)")

    info_p = plugin_subparsers.add_parser("info", help="Show detailed info for an installed plugin")
    info_p.add_argument("name", help="Plugin name (kebab-case)")

    search_p = plugin_subparsers.add_parser("search", help="Search the plugin registry")
    search_p.add_argument("query", nargs="?", default="", help="Search query")
    search_p.add_argument("--tag", default=None, help="Filter results by tag")

    publish_p = plugin_subparsers.add_parser("publish", help="Package a plugin into a .bosplug ZIP")
    publish_p.add_argument("plugin_dir", help="Path to plugin directory")
    publish_p.add_argument("--out", default=None, metavar="PATH", help="Output .bosplug file path")


def handle_plugin(args: argparse.Namespace) -> None:
    """Route `bos plugin <subcmd>` to the appropriate handler."""
    subcmd = getattr(args, "plugin_cmd", None)
    if subcmd == "list":
        handle_plugin_list(args)
    elif subcmd == "install":
        handle_plugin_install(args)
    elif subcmd == "remove":
        handle_plugin_remove(args)
    elif subcmd == "info":
        handle_plugin_info(args)
    elif subcmd == "search":
        handle_plugin_search(args)
    elif subcmd == "publish":
        handle_plugin_publish(args)
    else:
        is_json = getattr(args, "json", False)
        if is_json:
            print(
                json.dumps({"status": "error", "message": f"Unknown plugin subcommand: {subcmd}"})
            )
        else:
            print_error_payload(
                {
                    "error": {
                        "code": "unknown_command",
                        "message": f"Unknown plugin subcommand: {subcmd}",
                    }
                },
                "Usage Error",
            )
