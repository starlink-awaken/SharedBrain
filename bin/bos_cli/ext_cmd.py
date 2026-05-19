from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Owner: "@Prime"
Layer: L0
Summary: B-OS Extension CLI - Manage extensions from market, git, and federation
Tags: [cli, extension, market, git, federation]
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Ext Cmd ≡ Module
# 内涵 ≝ {Ext, Cmd}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, ExtCmd)}
# 功能 ⊢ {Ext_Cmd, Init_Ext, Validate_Cmd}
# =============================================================================



import argparse
import asyncio
import base64
import binascii
import json
import sys
import zipfile
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Protocol

from .ui import console, create_table, print_error, print_info, print_success, print_warning

EXIT_OK = 0
EXIT_ERROR = 1
EXIT_USAGE = 2


class _ValueFieldLike(Protocol):
    value: str


class _InstalledExtensionLike(Protocol):
    id: str
    name: str
    version: str
    description: str | None
    author: str | None
    source: _ValueFieldLike
    source_ref: str
    state: _ValueFieldLike
    install_path: Path
    capabilities: list[str]
    tags: list[str]
    eu_cost: float
    installed_at: object
    updated_at: object
    total_invocations: int
    current_eu_spent: float
    last_error: str | None


class _InstallResultLike(Protocol):
    success: bool
    extension: _InstalledExtensionLike
    security_report: Mapping[str, object] | None
    error: str | None


class _UpdateResultLike(Protocol):
    success: bool
    updated: bool
    new_version: str | None
    error: str | None


class _ExtensionManagerLike(Protocol):
    def list_installed(self) -> Sequence[_InstalledExtensionLike]: ...
    def get(self, extension_id: str) -> _InstalledExtensionLike | None: ...
    async def install_from_git(
        self, *, url: str, ref: str, auto_activate: bool
    ) -> _InstallResultLike: ...
    async def install_from_federation(
        self, node_id: str, extension_id: str, auto_activate: bool
    ) -> _InstallResultLike: ...
    async def install_from_market(
        self, *, extension_id: str, version: str | None, auto_activate: bool
    ) -> _InstallResultLike: ...
    async def update_all(self) -> Mapping[str, _UpdateResultLike]: ...
    async def update(self, extension_id: str) -> _UpdateResultLike: ...
    async def remove(self, extension_id: str, *, keep_data: bool) -> bool: ...
    async def activate(self, extension_id: str) -> bool: ...
    async def deactivate(self, extension_id: str) -> bool: ...


class _MarketExtensionLike(Protocol):
    id: str
    name: str
    version: str
    author: str | None
    description: str | None
    rating: float
    rating_count: int
    downloads: int
    eu_cost: float


class _MarketSearchResultsLike(Protocol):
    extensions: Sequence[_MarketExtensionLike]
    total: int


class _MarketClientLike(Protocol):
    def search(
        self,
        *,
        query: str,
        capabilities: list[str] | None,
        tags: list[str] | None,
    ) -> _MarketSearchResultsLike: ...


class _DiscoveredExtensionLike(Protocol):
    extension_id: str
    name: str
    version: str
    node_id: str
    node_name: str | None
    node_reputation: float
    author: str | None
    eu_cost: float


class _DiscoveryLike(Protocol):
    async def discover(self, query: object) -> Sequence[_DiscoveredExtensionLike]: ...


class _GitCloneResultLike(Protocol):
    success: bool
    manifest: Mapping[str, object]
    commit_hash: str
    version_tag: str | None
    error: str | None


class _GitIntegrationLike(Protocol):
    def clone(self, source: object, *, target_name: str | None) -> _GitCloneResultLike: ...
    def list_cloned(self) -> Sequence[Mapping[str, str | None]]: ...


class _TrustedAuthorLike(Protocol):
    display_name: str
    public_key: str


class _SignatureVerifierLike(Protocol):
    def list_trusted_authors(self, *, min_trust_level: int) -> Sequence[_TrustedAuthorLike]: ...
    def generate_keypair(self, algorithm: str) -> tuple[str, str]: ...
    def sign_extension(self, zip_path: Path, private_key: str) -> Path | str: ...
    def create_signed_bundle(
        self,
        extension_path: Path,
        manifest: Mapping[str, object],
        signatures: list[Mapping[str, object]],
    ) -> Path | str: ...


def _get_extension_manager() -> _ExtensionManagerLike | None:
    """Get extension manager instance."""
    try:
        from organs.D_Execution.organs.extension_manager import get_extension_manager
        return get_extension_manager()
    except ImportError as e:
        print_error(f"Extension manager not available: {e}")
        return None


def _get_market_client() -> _MarketClientLike | None:
    """Get market client instance."""
    try:
        from organs.D_Gateway.organs.extension_market_client import get_extension_market_client
        return get_extension_market_client()
    except ImportError as e:
        print_error(f"Market client not available: {e}")
        return None


def _get_git_integration() -> _GitIntegrationLike | None:
    """Get git integration instance."""
    try:
        from organs.D_Gateway.organs.extension_git_integration import get_extension_git_integration
        return get_extension_git_integration()
    except ImportError as e:
        print_error(f"Git integration not available: {e}")
        return None


def _get_discovery() -> _DiscoveryLike | None:
    """Get cross-node discovery instance."""
    try:
        from organs.D_Gateway.organs.cross_node_extension_discovery import (
            get_cross_node_extension_discovery,
        )
        return get_cross_node_extension_discovery()
    except ImportError as e:
        print_error(f"Discovery service not available: {e}")
        return None


def _get_signature_verifier() -> _SignatureVerifierLike | None:
    """Get extension signature verifier instance."""
    try:
        from organs.D_Gateway.organs.extension_signature_verifier import (
            get_extension_signature_verifier,
        )

        return get_extension_signature_verifier()
    except ImportError as e:
        print_error(f"Signature verifier not available: {e}")
        return None


def _resolve_extension_dir(path: str) -> Path:
    """Resolve and validate an extension directory path."""
    ext_path = Path(path).expanduser().resolve()
    if not ext_path.exists():
        print_error(f"Extension not found: {path}")
        sys.exit(EXIT_ERROR)
    if not ext_path.is_dir():
        print_error(f"Extension path must be a directory: {path}")
        sys.exit(EXIT_ERROR)
    return ext_path


def _load_extension_manifest(ext_path: Path) -> dict[str, object]:
    """Load and validate an extension manifest."""
    manifest_path = ext_path / "manifest.json"
    if not manifest_path.exists():
        print_error(f"Extension manifest not found: {manifest_path}")
        sys.exit(EXIT_ERROR)

    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print_error(f"Failed to read manifest.json: {exc}")
        sys.exit(EXIT_ERROR)

    if not isinstance(manifest, dict):
        print_error(f"Extension manifest must be a JSON object: {manifest_path}")
        sys.exit(EXIT_ERROR)

    required_fields = {"id", "name", "version"}
    missing_fields = sorted(field for field in required_fields if field not in manifest)
    if missing_fields:
        print_error(
            "Extension manifest is missing required fields: "
            + ", ".join(missing_fields)
        )
        sys.exit(EXIT_ERROR)

    return manifest


def _derive_public_key_from_private_key(private_key: str) -> str | None:
    """Derive a public key string from a private key when possible."""
    try:
        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.primitives.asymmetric.ed25519 import (
            Ed25519PrivateKey,
        )
    except ImportError:
        return None

    normalized_key = private_key.strip()
    if not normalized_key:
        return None

    try:
        if normalized_key.startswith("-----BEGIN"):
            private_key_obj = serialization.load_pem_private_key(
                normalized_key.encode(),
                password=None,
            )
            public_bytes = private_key_obj.public_key().public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo,
            )
            return public_bytes.decode()

        key_bytes = base64.b64decode(normalized_key)
        private_key_obj = Ed25519PrivateKey.from_private_bytes(key_bytes)
        public_bytes = private_key_obj.public_key().public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw,
        )
        return base64.b64encode(public_bytes).decode()
    except (TypeError, ValueError, binascii.Error):
        return None


def _resolve_signing_material(
    verifier: _SignatureVerifierLike,
    ext_path: Path,
) -> tuple[str, str | None, bool, Path]:
    """Resolve a local private key or generate a new keypair."""
    key_file = ext_path / ".signing_key"
    if key_file.exists():
        try:
            private_key = key_file.read_text(encoding="utf-8").strip()
        except OSError as exc:
            print_error(f"Failed to read signing key {key_file}: {exc}")
            sys.exit(EXIT_ERROR)

        if not private_key:
            print_error(f"Signing key is empty: {key_file}")
            sys.exit(EXIT_ERROR)

        return private_key, _derive_public_key_from_private_key(private_key), False, key_file

    authors = verifier.list_trusted_authors(min_trust_level=1)
    if authors:
        print_error(
            "No local .signing_key found. Refusing to sign with a public key placeholder. "
            f"Create {key_file} with a private key or remove the trusted-author fallback assumption."
        )
        sys.exit(EXIT_ERROR)

    try:
        private_key, public_key = verifier.generate_keypair("ed25519")
        key_file.write_text(private_key, encoding="utf-8")
        key_file.chmod(0o600)
    except (OSError, TypeError, ValueError) as exc:
        print_error(f"Failed to generate signing keypair: {exc}")
        sys.exit(EXIT_ERROR)

    return private_key, public_key, True, key_file


def _should_skip_archive_entry(relative_path: Path) -> bool:
    """Return True when a file should not be packed into an extension archive."""
    if ".git" in relative_path.parts or "__pycache__" in relative_path.parts:
        return True
    if relative_path.name == ".signing_key":
        return True
    if relative_path.suffix in {".pyc", ".sig"}:
        return True
    return relative_path.name.endswith(".bundle.tar.gz")


def _create_extension_archive(ext_path: Path) -> Path:
    """Create a deterministic extension zip archive without secret material."""
    zip_path = ext_path.parent / f"{ext_path.name}.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as archive:
        for file_path in sorted(ext_path.rglob("*")):
            if not file_path.is_file():
                continue

            relative_path = file_path.relative_to(ext_path)
            if _should_skip_archive_entry(relative_path):
                continue

            archive.write(file_path, relative_path.as_posix())
    return zip_path


def _prepare_signed_extension_assets(
    verifier: _SignatureVerifierLike,
    ext_path: Path,
) -> dict[str, object]:
    """Create a signed extension archive and return publishable metadata."""
    manifest = _load_extension_manifest(ext_path)
    private_key, public_key, generated_key, key_file = _resolve_signing_material(
        verifier, ext_path
    )
    zip_path = _create_extension_archive(ext_path)

    try:
        signature_path = Path(verifier.sign_extension(zip_path, private_key))
        signature_b64 = base64.b64encode(signature_path.read_bytes()).decode()
    except (OSError, TypeError, ValueError) as exc:
        print_error(f"Failed to sign extension package: {exc}")
        sys.exit(EXIT_ERROR)

    signature_record: dict[str, object] = {
        "algorithm": "ed25519",
        "signature_b64": signature_b64,
        "signed_at": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
        "author": manifest.get("author"),
    }
    if public_key is not None:
        signature_record["public_key"] = public_key

    return {
        "manifest": manifest,
        "zip_path": zip_path,
        "signature_path": signature_path,
        "signature_record": signature_record,
        "key_file": key_file,
        "generated_key": generated_key,
        "public_key": public_key,
    }


def _render_signing_setup_notice(assets: Mapping[str, object]) -> None:
    """Render signing-key setup details when a new keypair was generated."""
    if not assets.get("generated_key"):
        return

    key_file = assets["key_file"]
    print_warning("No local signing key found. Generated a new Ed25519 keypair.")
    print_info(f"Private key saved to: {key_file}")
    public_key = assets.get("public_key")
    if isinstance(public_key, str):
        print_info(f"Public key: {public_key[:64]}...")
    print_warning("Keep this file secret and do not commit it to version control.")


def handle_ext_list(args: argparse.Namespace) -> None:
    """List installed extensions."""
    manager = _get_extension_manager()
    if not manager:
        sys.exit(EXIT_ERROR)

    extensions = manager.list_installed()

    if args.json:
        data = [
            {
                "id": ext.id,
                "name": ext.name,
                "version": ext.version,
                "source": ext.source.value,
                "state": ext.state.value,
                "eu_cost": ext.eu_cost,
                "capabilities": ext.capabilities,
            }
            for ext in extensions
        ]
        print(json.dumps(data, indent=2))
        return

    if not extensions:
        print_info("No extensions installed.")
        print_info("Install one with: bos ext install <market-id|git-url>")
        return

    table = create_table(
        f"Installed Extensions ({len(extensions)})",
        ["ID", "Name", "Version", "Source", "State", "EU Cost", "Capabilities"]
    )

    for ext in extensions:
        state_fmt = {
            "active": "[green]●[/] active",
            "installed": "[dim]○[/] installed",
            "paused": "[yellow]⏸[/] paused",
            "error": "[red]✗[/] error",
            "updating": "[blue]⟳[/] updating",
        }.get(ext.state.value, ext.state.value)

        caps_str = ", ".join(ext.capabilities[:3])
        if len(ext.capabilities) > 3:
            caps_str += f" (+{len(ext.capabilities) - 3})"

        table.add_row(
            ext.id,
            ext.name,
            ext.version,
            ext.source.value,
            state_fmt,
            f"{ext.eu_cost:.1f}",
            caps_str or "—"
        )

    console.print(table)


def handle_ext_info(args: argparse.Namespace) -> None:
    """Show detailed extension information."""
    manager = _get_extension_manager()
    if not manager:
        sys.exit(EXIT_ERROR)

    ext = manager.get(args.extension_id)
    if not ext:
        print_error(f"Extension not found: {args.extension_id}")
        print_info("List installed: bos ext list")
        sys.exit(EXIT_ERROR)

    if args.json:
        data = {
            "id": ext.id,
            "name": ext.name,
            "version": ext.version,
            "description": ext.description,
            "author": ext.author,
            "source": ext.source.value,
            "source_ref": ext.source_ref,
            "state": ext.state.value,
            "install_path": str(ext.install_path),
            "capabilities": ext.capabilities,
            "tags": ext.tags,
            "eu_cost": ext.eu_cost,
            "installed_at": ext.installed_at,
            "updated_at": ext.updated_at,
            "total_invocations": ext.total_invocations,
            "current_eu_spent": ext.current_eu_spent,
        }
        print(json.dumps(data, indent=2))
        return

    from rich.panel import Panel

    lines = [
        f"[bold]Name:[/] {ext.name}",
        f"[bold]Version:[/] {ext.version}",
        f"[bold]Author:[/] {ext.author or 'Unknown'}",
        f"[bold]Description:[/] {ext.description or 'No description'}",
        "",
        f"[bold]Source:[/] {ext.source.value} ({ext.source_ref})",
        f"[bold]State:[/] {ext.state.value}",
        f"[bold]Install Path:[/] {ext.install_path}",
        "",
        f"[bold]EU Cost:[/] {ext.eu_cost}",
        f"[bold]Total Invocations:[/] {ext.total_invocations}",
        f"[bold]EU Spent:[/] {ext.current_eu_spent:.2f}",
        "",
        f"[bold]Capabilities:[/] {', '.join(ext.capabilities) or 'None'}",
        f"[bold]Tags:[/] {', '.join(ext.tags) or 'None'}",
    ]

    panel = Panel("\n".join(lines), title=f"Extension: {ext.id}", border_style="cyan")
    console.print(panel)


async def _install_async(args: argparse.Namespace) -> bool:
    """Async install handler."""
    manager = _get_extension_manager()
    if not manager:
        return False

    source = args.source

    # Detect source type
    if source.startswith(("http://", "https://", "git@", "ssh://")):
        # Git URL
        print_info(f"Installing from Git: {source}")
        result = await manager.install_from_git(
            url=source,
            ref=args.ref or "main",
            auto_activate=not args.no_activate
        )
    elif source.startswith("federation://"):
        # Federation source
        parts = source.replace("federation://", "").split("/")
        if len(parts) != 2:
            print_error("Invalid federation source. Use: federation://node-id/extension-id")
            return False
        node_id, ext_id = parts
        print_info(f"Installing from federation node: {node_id}")
        result = await manager.install_from_federation(node_id, ext_id, not args.no_activate)
    elif "/" in source or source.endswith(".git"):
        # Assume Git
        print_info(f"Installing from Git: {source}")
        result = await manager.install_from_git(
            url=source,
            ref=args.ref or "main",
            auto_activate=not args.no_activate
        )
    else:
        # Assume market ID
        print_info(f"Installing from market: {source}")
        result = await manager.install_from_market(
            extension_id=source,
            version=args.version,
            auto_activate=not args.no_activate
        )

    if result.success:
        print_success(f"✓ Installed: {result.extension.name} ({result.extension.version})")
        if result.security_report:
            print_info(f"Security score: {result.security_report.get('score', 'N/A')}")
        return True
    else:
        print_error(f"Installation failed: {result.error}")
        return False


def handle_ext_install(args: argparse.Namespace) -> None:
    """Install an extension."""
    success = asyncio.run(_install_async(args))
    if not success:
        sys.exit(EXIT_ERROR)


async def _update_async(args: argparse.Namespace) -> bool:
    """Async update handler."""
    manager = _get_extension_manager()
    if not manager:
        return False

    if args.extension_id == "all":
        print_info("Updating all extensions...")
        results = await manager.update_all()

        updated = 0
        failed = 0
        for ext_id, result in results.items():
            if result.success and result.updated:
                print_success(f"✓ Updated: {ext_id} → {result.new_version}")
                updated += 1
            elif not result.success:
                print_error(f"✗ Failed: {ext_id} - {result.error}")
                failed += 1

        print_info(f"Updated: {updated}, Failed: {failed}, Unchanged: {len(results) - updated - failed}")
        return failed == 0
    else:
        print_info(f"Updating: {args.extension_id}")
        result = await manager.update(args.extension_id)

        if result.success:
            if result.updated:
                print_success(f"✓ Updated: {args.extension_id} → {result.new_version}")
            else:
                print_info(f"Already up to date: {args.extension_id}")
            return True
        else:
            print_error(f"Update failed: {result.error}")
            return False


def handle_ext_update(args: argparse.Namespace) -> None:
    """Update an extension."""
    success = asyncio.run(_update_async(args))
    if not success:
        sys.exit(EXIT_ERROR)


async def _remove_async(args: argparse.Namespace) -> bool:
    """Async remove handler."""
    manager = _get_extension_manager()
    if not manager:
        return False

    print_info(f"Removing: {args.extension_id}")
    success = await manager.remove(args.extension_id, keep_data=args.keep_data)

    if success:
        print_success(f"✓ Removed: {args.extension_id}")
        return True
    else:
        print_error(f"Failed to remove: {args.extension_id}")
        return False


def handle_ext_remove(args: argparse.Namespace) -> None:
    """Remove an extension."""
    success = asyncio.run(_remove_async(args))
    if not success:
        sys.exit(EXIT_ERROR)


def handle_ext_search(args: argparse.Namespace) -> None:
    """Search extensions in market."""
    market = _get_market_client()
    if not market:
        sys.exit(EXIT_ERROR)

    results = market.search(
        query=args.query,
        capabilities=args.capability,
        tags=args.tag,
    )

    if args.json:
        data = [
            {
                "id": ext.id,
                "name": ext.name,
                "version": ext.version,
                "author": ext.author,
                "description": ext.description,
                "rating": ext.rating,
                "downloads": ext.downloads,
                "eu_cost": ext.eu_cost,
            }
            for ext in results.extensions
        ]
        print(json.dumps(data, indent=2))
        return

    if not results.extensions:
        print_info(f"No extensions found for: {args.query}")
        return

    table = create_table(
        f"Market Search Results: '{args.query}' ({results.total} total)",
        ["ID", "Name", "Version", "Author", "Rating", "Downloads", "EU Cost"]
    )

    for ext in results.extensions:
        rating_str = f"{'★' * int(ext.rating)}{'☆' * (5 - int(ext.rating))} ({ext.rating_count})" if ext.rating_count > 0 else "—"
        table.add_row(
            ext.id,
            ext.name,
            ext.version,
            ext.author,
            rating_str,
            str(ext.downloads),
            f"{ext.eu_cost:.1f}"
        )

    console.print(table)
    print_info("Install with: bos ext install <id>")


def handle_ext_discover(args: argparse.Namespace) -> None:
    """Discover extensions from federated peers."""
    discovery = _get_discovery()
    if not discovery:
        sys.exit(EXIT_ERROR)

    async def discover() -> Sequence[_DiscoveredExtensionLike]:
        from organs.D_Gateway.organs.cross_node_extension_discovery import DiscoveryQuery

        query = DiscoveryQuery(
            capabilities=args.capability,
            tags=args.tag,
            min_reputation=args.min_reputation,
        )

        print_info("Discovering extensions from peers...")
        extensions = await discovery.discover(query)
        return extensions

    extensions = asyncio.run(discover())

    if args.json:
        data = [
            {
                "extension_id": ext.extension_id,
                "name": ext.name,
                "version": ext.version,
                "node_id": ext.node_id,
                "node_reputation": ext.node_reputation,
                "author": ext.author,
                "eu_cost": ext.eu_cost,
            }
            for ext in extensions
        ]
        print(json.dumps(data, indent=2))
        return

    if not extensions:
        print_info("No extensions discovered from peers.")
        print_info("Make sure federation is enabled in config/federation.yaml")
        return

    table = create_table(
        f"Discovered Extensions ({len(extensions)})",
        ["ID", "Name", "Version", "Node", "Reputation", "EU Cost", "Author"]
    )

    for ext in extensions:
        rep_color = "green" if ext.node_reputation >= 0.8 else "yellow" if ext.node_reputation >= 0.5 else "red"
        table.add_row(
            ext.extension_id,
            ext.name,
            ext.version,
            ext.node_name or ext.node_id[:8],
            f"[{rep_color}]{ext.node_reputation:.2f}[/{rep_color}]",
            f"{ext.eu_cost:.1f}",
            ext.author
        )

    console.print(table)
    print_info("Install with: bos ext install federation://node-id/extension-id")


def handle_ext_activate(args: argparse.Namespace) -> None:
    """Activate an installed extension."""
    manager = _get_extension_manager()
    if not manager:
        sys.exit(EXIT_ERROR)

    async def activate() -> bool:
        success = await manager.activate(args.extension_id)
        if success:
            print_success(f"✓ Activated: {args.extension_id}")
        else:
            ext = manager.get(args.extension_id)
            if ext and ext.last_error:
                print_error(f"Activation failed: {ext.last_error}")
            else:
                print_error(f"Failed to activate: {args.extension_id}")
        return success

    success = asyncio.run(activate())
    if not success:
        sys.exit(EXIT_ERROR)


def handle_ext_deactivate(args: argparse.Namespace) -> None:
    """Deactivate an active extension."""
    manager = _get_extension_manager()
    if not manager:
        sys.exit(EXIT_ERROR)

    async def deactivate() -> bool:
        success = await manager.deactivate(args.extension_id)
        if success:
            print_success(f"✓ Deactivated: {args.extension_id}")
        else:
            print_error(f"Failed to deactivate: {args.extension_id}")
        return success

    success = asyncio.run(deactivate())
    if not success:
        sys.exit(EXIT_ERROR)


def handle_ext_git_clone(args: argparse.Namespace) -> None:
    """Clone extension from Git repository."""
    git = _get_git_integration()
    if not git:
        sys.exit(EXIT_ERROR)

    from organs.D_Gateway.organs.extension_git_integration import GitSource

    source = GitSource(
        url=args.url,
        ref=args.ref,
        subdir=args.subdir,
    )

    print_info(f"Cloning from: {args.url}@{args.ref}")
    result = git.clone(source, target_name=args.name)

    if result.success:
        print_success(f"✓ Cloned: {result.manifest.get('name', args.name)} ({result.commit_hash[:8]})")
        if result.version_tag:
            print_info(f"Version: {result.version_tag}")
    else:
        print_error(f"Clone failed: {result.error}")
        sys.exit(EXIT_ERROR)


def handle_ext_git_list(args: argparse.Namespace) -> None:
    """List cloned Git extensions."""
    git = _get_git_integration()
    if not git:
        sys.exit(EXIT_ERROR)

    cloned = git.list_cloned()

    if args.json:
        print(json.dumps(cloned, indent=2, default=str))
        return

    if not cloned:
        print_info("No Git-sourced extensions cloned.")
        return

    table = create_table(
        f"Git Cloned Extensions ({len(cloned)})",
        ["Name", "URL", "Ref", "Commit", "Version"]
    )

    for item in cloned:
        table.add_row(
            item["name"],
            item["url"] or "—",
            item["ref"] or "—",
            (item["commit"] or "—")[:8],
            item["version"] or "—"
        )

    console.print(table)


def handle_ext_publish(args: argparse.Namespace) -> None:
    """Prepare a signed local publish bundle for an extension."""
    verifier = _get_signature_verifier()
    if verifier is None:
        sys.exit(EXIT_ERROR)

    ext_path = _resolve_extension_dir(args.path)
    assets = _prepare_signed_extension_assets(verifier, ext_path)

    try:
        bundle_path = Path(
            verifier.create_signed_bundle(
                assets["zip_path"],
                assets["manifest"],
                [assets["signature_record"]],
            )
        )
    except (OSError, TypeError, ValueError) as exc:
        print_error(f"Failed to create publish bundle: {exc}")
        sys.exit(EXIT_ERROR)

    payload = {
        "status": "prepared",
        "publish_mode": "local_bundle",
        "remote_publish_supported": False,
        "extension_id": assets["manifest"]["id"],
        "version": assets["manifest"]["version"],
        "package_path": str(assets["zip_path"]),
        "signature_path": str(assets["signature_path"]),
        "bundle_path": str(bundle_path),
        "manifest_path": str(ext_path / "manifest.json"),
        "key_file": str(assets["key_file"]),
        "generated_key": assets["generated_key"],
        "next_step": "Submit the bundle when the Extension Market publisher API is available.",
    }

    if getattr(args, "json", False):
        print(json.dumps(payload, indent=2))
        return

    _render_signing_setup_notice(assets)
    print_success(f"Prepared local publish bundle: {bundle_path}")
    print_info(f"Package: {assets['zip_path']}")
    print_info(f"Signature: {assets['signature_path']}")
    print_warning("Remote market publishing is not available in this installation.")
    print_info("Use the generated bundle when the publisher API or web intake is available.")


def handle_ext_sign(args: argparse.Namespace) -> None:
    """Sign an extension package."""
    verifier = _get_signature_verifier()
    if verifier is None:
        sys.exit(EXIT_ERROR)

    ext_path = _resolve_extension_dir(args.path)
    assets = _prepare_signed_extension_assets(verifier, ext_path)
    payload = {
        "status": "signed",
        "extension_id": assets["manifest"]["id"],
        "version": assets["manifest"]["version"],
        "package_path": str(assets["zip_path"]),
        "signature_path": str(assets["signature_path"]),
        "manifest_path": str(ext_path / "manifest.json"),
        "key_file": str(assets["key_file"]),
        "generated_key": assets["generated_key"],
    }

    if getattr(args, "json", False):
        print(json.dumps(payload, indent=2))
        return

    _render_signing_setup_notice(assets)
    print_success(f"Signed package: {assets['zip_path']}")
    print_success(f"Signature: {assets['signature_path']}")


def register_ext_parser(subparsers: argparse._SubParsersAction) -> None:  # type: ignore[type-arg]
    """Register extension CLI commands."""

    ext_parser = subparsers.add_parser(
        "ext",
        help="Extension lifecycle across market, Git, and federation",
        description=(
            "Extension lifecycle across market, Git, and federation.\n"
            "Use bos ext for distributed install, update, discover, activation,\n"
            "and signing workflows across the extension ecosystem.\n"
            "Use bos plugin instead for local SynapsePlugin packaging and installation."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""Examples:
  bos ext list                        # List installed extensions
  bos ext info <id>                   # Show extension details
  bos ext install <market-id>         # Install from market
  bos ext install <git-url>           # Install from Git
  bos ext install federation://n/e    # Install from peer node
  bos ext update <id>                 # Update an extension
  bos ext update all                  # Update all extensions
  bos ext remove <id>                 # Remove an extension
  bos ext search <query>              # Search market
  bos ext discover                    # Discover from federation
  bos ext activate <id>               # Activate extension
  bos ext deactivate <id>             # Deactivate extension
  bos ext git clone <url>             # Clone from Git
  bos ext sign <path>                 # Sign extension package
  bos ext publish <path>              # Publish to market
"""
    )

    ext_subparsers = ext_parser.add_subparsers(dest="ext_cmd", required=True)

    # List
    list_p = ext_subparsers.add_parser("list", help="List installed extensions")
    list_p.add_argument("--json", action="store_true", help="Output as JSON")
    list_p.set_defaults(func=handle_ext_list)

    # Info
    info_p = ext_subparsers.add_parser("info", help="Show extension details")
    info_p.add_argument("extension_id", help="Extension ID")
    info_p.add_argument("--json", action="store_true", help="Output as JSON")
    info_p.set_defaults(func=handle_ext_info)

    # Install
    install_p = ext_subparsers.add_parser(
        "install",
        help="Install extension from market, Git, or federation",
        description="Install an extension from the market, a Git repository, or a federated peer."
    )
    install_p.add_argument("source", help="Market ID, Git URL, or federation://node/extension")
    install_p.add_argument("--version", help="Specific version to install")
    install_p.add_argument("--ref", help="Git ref (branch/tag) to checkout")
    install_p.add_argument("--no-activate", action="store_true", help="Don't activate after install")
    install_p.set_defaults(func=handle_ext_install)

    # Update
    update_p = ext_subparsers.add_parser("update", help="Update an extension")
    update_p.add_argument("extension_id", help="Extension ID or 'all'")
    update_p.set_defaults(func=handle_ext_update)

    # Remove
    remove_p = ext_subparsers.add_parser("remove", help="Remove an extension")
    remove_p.add_argument("extension_id", help="Extension ID")
    remove_p.add_argument("--keep-data", action="store_true", help="Keep extension data")
    remove_p.set_defaults(func=handle_ext_remove)

    # Search
    search_p = ext_subparsers.add_parser("search", help="Search extensions in market")
    search_p.add_argument("query", help="Search query")
    search_p.add_argument("--capability", action="append", help="Filter by capability")
    search_p.add_argument("--tag", action="append", help="Filter by tag")
    search_p.add_argument("--json", action="store_true", help="Output as JSON")
    search_p.set_defaults(func=handle_ext_search)

    # Discover
    discover_p = ext_subparsers.add_parser("discover", help="Discover extensions from federation")
    discover_p.add_argument("--capability", action="append", help="Filter by capability")
    discover_p.add_argument("--tag", action="append", help="Filter by tag")
    discover_p.add_argument("--min-reputation", type=float, default=0.0, help="Minimum node reputation")
    discover_p.add_argument("--json", action="store_true", help="Output as JSON")
    discover_p.set_defaults(func=handle_ext_discover)

    # Activate
    activate_p = ext_subparsers.add_parser("activate", help="Activate an extension")
    activate_p.add_argument("extension_id", help="Extension ID")
    activate_p.set_defaults(func=handle_ext_activate)

    # Deactivate
    deactivate_p = ext_subparsers.add_parser("deactivate", help="Deactivate an extension")
    deactivate_p.add_argument("extension_id", help="Extension ID")
    deactivate_p.set_defaults(func=handle_ext_deactivate)

    # Git subcommand
    git_p = ext_subparsers.add_parser("git", help="Git-based extension management")
    git_subparsers = git_p.add_subparsers(dest="git_cmd", required=True)

    git_clone_p = git_subparsers.add_parser("clone", help="Clone extension from Git")
    git_clone_p.add_argument("url", help="Git repository URL")
    git_clone_p.add_argument("--ref", default="main", help="Git ref to checkout")
    git_clone_p.add_argument("--subdir", help="Subdirectory within repo")
    git_clone_p.add_argument("--name", help="Local name for the extension")
    git_clone_p.set_defaults(func=handle_ext_git_clone)

    git_list_p = git_subparsers.add_parser("list", help="List Git-sourced extensions")
    git_list_p.add_argument("--json", action="store_true", help="Output as JSON")
    git_list_p.set_defaults(func=handle_ext_git_list)

    # Publish
    publish_p = ext_subparsers.add_parser("publish", help="Publish extension to market")
    publish_p.add_argument("path", nargs="?", default=".", help="Extension directory")
    publish_p.add_argument("--json", action="store_true", help="Output as JSON")
    publish_p.set_defaults(func=handle_ext_publish)

    # Sign
    sign_p = ext_subparsers.add_parser("sign", help="Sign extension package")
    sign_p.add_argument("path", help="Extension directory to sign")
    sign_p.add_argument("--json", action="store_true", help="Output as JSON")
    sign_p.set_defaults(func=handle_ext_sign)


def handle_ext(args: argparse.Namespace) -> None:
    """Main extension command handler."""
    if hasattr(args, "func"):
        args.func(args)
    else:
        print_error("No subcommand specified")
        sys.exit(EXIT_USAGE)
