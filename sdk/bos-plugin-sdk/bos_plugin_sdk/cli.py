# ---
# domain: sdk
# layer: tool
# status: active
# ---
"""
B-OS Plugin CLI

Command-line interface for plugin development.
"""

from __future__ import annotations

import json
from pathlib import Path

import click
import yaml


@click.group()
@click.version_option(version="1.0.0", prog_name="bos-plugin")
def main() -> None:
    """B-OS Plugin SDK - Develop and manage B-OS plugins."""
    pass


@main.command()
@click.argument("plugin_id")
@click.option("--name", help="Plugin display name")
@click.option("--description", help="Plugin description")
@click.option("--author", help="Plugin author")
@click.option("--template", default="basic", type=click.Choice(["basic", "advanced", "tool"]))
def init(plugin_id: str, name: str | None, description: str | None, author: str | None, template: str) -> None:
    """
    Initialize a new plugin project.

    Creates a new plugin directory with all necessary files.
    """
    plugin_dir = Path.cwd() / plugin_id
    if plugin_dir.exists():
        click.echo(f"Error: Directory {plugin_id} already exists", err=True)
        raise click.Abort()

    # Create plugin directory structure
    plugin_dir.mkdir()
    (plugin_dir / "tests").mkdir()
    (plugin_dir / "docs").mkdir()

    # Generate plugin.yaml
    manifest = {
        "name": name or plugin_id.replace("-", " ").title(),
        "id": plugin_id,
        "version": "1.0.0",
        "description": description or f"A B-OS plugin for {plugin_id}",
        "author": author or "",
        "tags": [],
        "capabilities": [],
        "requires_network": False,
        "bos_version": ">=8.0.0",
    }

    with open(plugin_dir / "plugin.yaml", "w") as f:
        yaml.dump(manifest, f, default_flow_style=False)

    # Generate __init__.py
    init_code = f'''"""
{manifest["name"]} - {manifest["description"]}
"""

from bos_plugin_sdk import BosPlugin


class {plugin_id.replace("-", "_").title()}Plugin(BosPlugin):
    """B-OS plugin: {manifest["name"]}."""

    plugin_id = "{plugin_id}"
    plugin_version = "{manifest["version"]}"
    plugin_name = "{manifest["name"]}"
    plugin_description = "{manifest["description"]}"
    plugin_author = "{manifest.get("author", "")}"

    def execute(self, **kwargs):
        """Execute the plugin's primary functionality."""
        # TODO: Implement your plugin logic here
        return {{
            "status": "success",
            "message": "Plugin executed successfully"
        }}
'''

    with open(plugin_dir / "__init__.py", "w") as f:
        f.write(init_code)

    # Generate test file
    test_code = f'''"""
Tests for {plugin_id} plugin
"""

import pytest
from {plugin_id} import {plugin_id.replace("-", "_").title()}Plugin


def test_plugin_metadata():
    """Test plugin metadata is correctly set."""
    plugin = {plugin_id.replace("-", "_").title()}Plugin()
    assert plugin.plugin_id == "{plugin_id}"
    assert plugin.plugin_version == "1.0.0"


def test_plugin_execute():
    """Test plugin execute method."""
    plugin = {plugin_id.replace("-", "_").title()}Plugin()
    result = plugin.execute()
    assert result["status"] == "success"
'''

    with open(plugin_dir / "tests" / "test_plugin.py", "w") as f:
        f.write(test_code)

    # Generate README.md
    capability_lines = "\n".join(
        f"- {capability}"
        for capability in (manifest.get("capabilities") or ["(none)"])
    )

    readme = f'''# {manifest["name"]}

{manifest["description"]}

## Installation

```bash
bos plugin install ./{plugin_id}
```

## Usage

```python
from bos_plugin_sdk import BosPlugin

plugin = {plugin_id.replace("-", "_").title()}Plugin()
result = plugin.execute()
```

## Capabilities

{capability_lines}

## Author

{manifest.get("author", "Unknown")}
'''

    with open(plugin_dir / "README.md", "w") as f:
        f.write(readme)

    click.echo(click.style(f"✓ Plugin {plugin_id} created successfully!", fg="green"))
    click.echo("\nNext steps:")
    click.echo(f"  1. cd {plugin_id}")
    click.echo("  2. Edit __init__.py to implement your plugin")
    click.echo("  3. Run: bos-plugin test")
    click.echo("  4. Run: bos-plugin package")


@main.command()
@click.option("--verbose", "-v", is_flag=True)
def test(verbose: bool) -> None:
    """Run plugin tests."""
    if not (Path.cwd() / "tests").exists():
        click.echo("No tests directory found", err=True)
        raise click.Abort()

    import subprocess

    args = ["pytest", "tests/", "-v" if verbose else ""]
    args = [a for a in args if a]

    result = subprocess.run(args, capture_output=False)
    raise SystemExit(result.returncode)


@main.command()
def package() -> None:
    """Package plugin as a .bosplug file."""
    import zipfile

    plugin_dir = Path.cwd()
    manifest_path = plugin_dir / "plugin.yaml"

    if not manifest_path.exists():
        click.echo("plugin.yaml not found. Are you in a plugin directory?", err=True)
        raise click.Abort()

    with open(manifest_path) as f:
        manifest = yaml.safe_load(f)

    plugin_id = manifest["id"]
    version = manifest["version"]
    output_file = Path.cwd() / f"{plugin_id}-{version}.bosplug"

    with zipfile.ZipFile(output_file, "w", zipfile.ZIP_DEFLATED) as zf:
        for file in plugin_dir.rglob("*"):
            if file.is_file() and not file.name.startswith("."):
                if ".bosplug" not in str(file):
                    zf.write(file, file.relative_to(plugin_dir))

    size = output_file.stat().st_size
    click.echo(click.style(f"✓ Package created: {output_file} ({size} bytes)", fg="green"))


@main.command()
def validate() -> None:
    """Validate plugin manifest and code."""
    plugin_dir = Path.cwd()
    manifest_path = plugin_dir / "plugin.yaml"

    if not manifest_path.exists():
        click.echo("✗ plugin.yaml not found", err=True)
        raise click.Abort()

    with open(manifest_path) as f:
        manifest = yaml.safe_load(f)

    # Validate required fields
    required_fields = ["id", "name", "version", "description"]
    missing = [f for f in required_fields if f not in manifest]

    if missing:
        click.echo(f"✗ Missing required fields: {', '.join(missing)}", err=True)
        raise click.Abort()

    # Validate plugin ID format
    plugin_id = manifest["id"]
    if not plugin_id.replace("-", "").replace("_", "").isalnum():
        click.echo(f"✗ Invalid plugin ID format: {plugin_id}", err=True)
        click.echo("Plugin ID must be kebab-case (letters, numbers, hyphens, underscores)", err=True)
        raise click.Abort()

    # Validate version format
    version = manifest["version"]
    parts = version.split(".")
    if len(parts) < 2 or not all(p.isdigit() for p in parts[:2]):
        click.echo(f"✗ Invalid version format: {version}", err=True)
        click.echo("Version must be semver (e.g., 1.0.0)", err=True)
        raise click.Abort()

    click.echo(click.style("✓ Plugin validation passed!", fg="green"))
    click.echo(f"\nPlugin: {manifest['name']} (v{version})")
    click.echo(f"ID: {plugin_id}")
    click.echo(f"Description: {manifest['description']}")


@main.command()
def info() -> None:
    """Show plugin information."""
    plugin_dir = Path.cwd()
    manifest_path = plugin_dir / "plugin.yaml"

    if not manifest_path.exists():
        click.echo("plugin.yaml not found", err=True)
        raise click.Abort()

    with open(manifest_path) as f:
        manifest = yaml.safe_load(f)

    click.echo(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
