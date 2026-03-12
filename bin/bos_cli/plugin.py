"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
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

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Plugin ≡ Module
# 内涵 ≝ {handle_plugin_list, handle_plugin_install,
#          handle_plugin_remove, handle_plugin_info, register_plugin_parser}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Plugin)}
# 功能 ⊢ {List_Plugins, Install_Plugin, Remove_Plugin, Show_Info}
# =============================================================================
import shutil
import sys
from pathlib import Path

from .ui import console, create_table, print_error, print_info, print_success, print_warning

_PLUGIN_HOME = Path.home() / ".sharedbrain" / "plugins"


# ---------------------------------------------------------------------------
# Handlers
# ---------------------------------------------------------------------------


def handle_plugin_list(args) -> None:  # noqa: ANN001
    """List installed plugins with name / version / description."""
    from nucleus.interfaces.plugin_loader import PluginLoader

    loader = PluginLoader()
    names = loader.discover()

    if not names:
        print_info("No plugins installed.")
        return

    table = create_table("Installed Plugins", ["Name", "Version", "Description"])

    for name in names:
        try:
            plugin = loader.load(name)
            meta = plugin.metadata
            table.add_row(meta.name, meta.version, meta.description)
        except Exception as exc:  # noqa: BLE001
            table.add_row(name, "[red]error[/]", str(exc))

    console.print(table)


def handle_plugin_install(args) -> None:  # noqa: ANN001
    """Install plugin from a local path: ``bos plugin install <source>``."""
    source = Path(args.source).expanduser().resolve()

    if not source.is_dir():
        print_error(f"Source path does not exist or is not a directory: {source}")
        sys.exit(1)

    yaml_path = source / "plugin.yaml"
    if not yaml_path.is_file():
        print_error(f"No plugin.yaml found in {source}")
        sys.exit(1)

    import yaml  # type: ignore[import-untyped]

    with yaml_path.open() as fh:
        raw: dict = yaml.safe_load(fh) or {}

    plugin_name: str = raw.get("name", "")
    if not plugin_name:
        print_error("plugin.yaml must contain a 'name' field.")
        sys.exit(1)

    dest = _PLUGIN_HOME / plugin_name
    _PLUGIN_HOME.mkdir(parents=True, exist_ok=True)

    if dest.exists():
        print_warning(f"Plugin {plugin_name!r} already installed at {dest}. Overwriting…")
        shutil.rmtree(dest)

    shutil.copytree(source, dest)
    print_success(f"Plugin {plugin_name!r} installed to {dest}")


def handle_plugin_remove(args) -> None:  # noqa: ANN001
    """Remove plugin: ``bos plugin remove <name>``."""
    name: str = args.name
    dest = _PLUGIN_HOME / name

    if not dest.is_dir():
        print_error(f"Plugin {name!r} is not installed at {dest}")
        sys.exit(1)

    shutil.rmtree(dest)
    print_success(f"Plugin {name!r} removed.")


def handle_plugin_search(args) -> None:  # noqa: ANN001
    """Search the plugin registry: ``bos plugin search <query> [--tag TAG]``."""
    from pathlib import Path

    import yaml

    registry_path = Path(__file__).resolve().parents[2] / "config" / "plugin_registry.yaml"
    if not registry_path.is_file():
        print_error(f"Plugin registry not found at {registry_path}")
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
        # Tag filter (applied first, before query matching)
        if tag_filter:
            entry_tags = [t.lower() for t in entry.get("tags", [])]
            if tag_filter not in entry_tags:
                continue

        # Query match: name, description, or tags
        if query:
            name_match = query in entry.get("name", "").lower()
            desc_match = query in entry.get("description", "").lower()
            tag_match = any(query in t.lower() for t in entry.get("tags", []))
            if not (name_match or desc_match or tag_match):
                continue

        results.append(entry)

    if not results:
        print_info("No plugins found matching your query.")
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


def handle_plugin_info(args) -> None:  # noqa: ANN001
    """Show plugin details: ``bos plugin info <name>``."""
    from nucleus.interfaces.plugin_loader import PluginLoader

    loader = PluginLoader()
    try:
        plugin = loader.load(args.name)
    except FileNotFoundError:
        print_error(f"Plugin {args.name!r} not found.")
        sys.exit(1)
    except (ImportError, AttributeError, OSError) as exc:
        print_error(f"Failed to load plugin {args.name!r}: {exc}")
        sys.exit(1)

    meta = plugin.metadata
    console.rule(f"[bold cyan]Plugin: {meta.name}")
    console.print(f"[bold]Version:[/]      {meta.version}")
    console.print(f"[bold]Description:[/]  {meta.description}")
    console.print(f"[bold]Author:[/]       {meta.author or '(unknown)'}")
    console.print(f"[bold]Capabilities:[/] {', '.join(meta.capabilities) or '(none)'}")
    console.print(f"[bold]EU/call:[/]      {meta.eu_cost_per_call}")
    console.print(f"[bold]Network:[/]      {'yes' if meta.requires_network else 'no'}")


def handle_plugin_publish(args) -> None:  # noqa: ANN001
    """Package plugin directory into a ``.bosplug`` ZIP archive.

    Usage: ``bos plugin publish <plugin_dir> [--out <path>]``
    """
    import zipfile
    from pathlib import Path as _Path

    import yaml  # type: ignore[import-untyped]

    src = _Path(args.plugin_dir).resolve()
    if not src.exists():
        print_error(f"Directory not found: {args.plugin_dir}")
        sys.exit(1)

    manifest_path = src / "plugin.yaml"
    if not manifest_path.is_file():
        print_error("plugin.yaml not found in plugin directory")
        sys.exit(1)

    # Read and validate manifest
    try:
        with manifest_path.open() as fh:
            manifest: dict = yaml.safe_load(fh) or {}
    except (yaml.YAMLError, ValueError, OSError) as exc:
        print_error(f"Failed to parse plugin.yaml: {exc}")
        sys.exit(1)

    name: str = manifest.get("name") or src.name
    version: str = manifest.get("version") or "0.0.1"

    output_path = _Path(args.out) if args.out else _Path(f"{name}-{version}.bosplug")

    with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for file in sorted(src.rglob("*")):
            if file.is_file() and not file.name.startswith("."):
                zf.write(file, file.relative_to(src))

    size = output_path.stat().st_size
    print_success(f"Published: {output_path}  ({size} bytes)")


# ---------------------------------------------------------------------------
# Parser registration
# ---------------------------------------------------------------------------


def register_plugin_parser(subparsers) -> None:  # noqa: ANN001
    """Register the ``plugin`` subcommand and its sub-subcommands."""
    plugin_parser = subparsers.add_parser(
        "plugin",
        help="Manage SynapsePlugins — install, list, remove, info",
    )
    plugin_subparsers = plugin_parser.add_subparsers(
        dest="plugin_cmd",
        required=True,
    )

    # list
    plugin_subparsers.add_parser("list", help="List installed plugins")

    # install
    install_p = plugin_subparsers.add_parser(
        "install",
        help="Install a plugin from a local path",
    )
    install_p.add_argument("source", help="Path to plugin directory")

    # remove
    remove_p = plugin_subparsers.add_parser(
        "remove",
        help="Remove an installed plugin by name",
    )
    remove_p.add_argument("name", help="Plugin name (kebab-case)")

    # info
    info_p = plugin_subparsers.add_parser(
        "info",
        help="Show detailed info for an installed plugin",
    )
    info_p.add_argument("name", help="Plugin name (kebab-case)")

    # search
    search_p = plugin_subparsers.add_parser(
        "search",
        help="Search the plugin registry by name, description, or tag",
    )
    search_p.add_argument(
        "query",
        nargs="?",
        default="",
        help="Search query (matches name, description, or tags)",
    )
    search_p.add_argument(
        "--tag",
        default=None,
        help="Filter results to plugins with this tag",
    )

    # publish
    publish_p = plugin_subparsers.add_parser(
        "publish",
        help="Package a plugin directory into a .bosplug ZIP archive",
    )
    publish_p.add_argument("plugin_dir", help="Path to plugin directory")
    publish_p.add_argument(
        "--out",
        default=None,
        metavar="PATH",
        help="Output .bosplug file path (default: <name>-<version>.bosplug)",
    )
