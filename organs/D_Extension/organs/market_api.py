from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L3
Domain: D-Extension
Summary: 'Market API - Extension marketplace catalog and install API'
Tags: [extension, market, api, catalog, install]
Authority: organs/D-Extension/AGENTS.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Market_API ≡ Catalog_API
# 内涵 ≝ {List, Search, Get, Install}
# 外延 ≝ {m | m ∈ D-Extension ∧ serves(m, Extension_Marketplace)}
# 功能 ⊢ {Browse_Catalog, Search_Extensions, Install_Extension}
# =============================================================================
import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

_log = logging.getLogger(__name__)

# ============================================================================
# Data Models
# ============================================================================


@dataclass
class MarketExtension:
    """Market extension metadata."""

    extension_id: str
    name: str
    version: str
    author: str
    description: str
    capabilities: list[str] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)
    eu_cost: float = 0.0
    rating: float = 0.0
    install_count: int = 0
    source_url: str = ""
    source_type: str = "market"  # 'market', 'git', 'local'
    manifest_path: str = ""
    readme_path: str = ""
    compatibility: str = ">=1.0.0"


@dataclass
class SearchFilters:
    """Search/filter options for market API."""

    query: str = ""
    tags: list[str] = field(default_factory=list)
    min_rating: float = 0.0
    max_eu_cost: float = 999999.0
    source_type: str = ""  # empty = all
    sort_by: str = "rating"  # 'rating', 'installs', 'name', 'cost'


@dataclass
class InstallResult:
    """Result of install operation."""

    success: bool
    extension_id: str = ""
    version: str = ""
    install_path: str = ""
    rating_before: float = 0.0
    rating_after: float = 0.0
    error: str = ""


# ============================================================================
# Market Catalog (in-memory mock — production would use a real DB/API)
# ============================================================================

# Built-in catalog of known extensions
_BUILTIN_CATALOG: dict[str, MarketExtension] = {
    "markdown-processor": MarketExtension(
        extension_id="markdown-processor",
        name="Markdown Processor",
        version="1.0.0",
        author="@Prime",
        description="Process and render markdown content with syntax highlighting",
        capabilities=["markdown", "rendering", "syntax-highlighting"],
        tags=["text", "rendering", "productivity"],
        eu_cost=0.5,
        rating=92.0,
        install_count=1240,
        source_type="local",
        manifest_path="docs/archive/legacy_20260428/examples/07-markdown-processor/manifest.json",
    ),
    "hello-world": MarketExtension(
        extension_id="hello-world",
        name="Hello World",
        version="1.0.0",
        author="@Prime",
        description="Minimal example extension demonstrating B-OS plugin lifecycle",
        capabilities=["greeting", "demo"],
        tags=["example", "demo", "beginner"],
        eu_cost=0.1,
        rating=88.0,
        install_count=3420,
        source_type="local",
        manifest_path="docs/archive/legacy_20260428/examples/01-hello-world/README.md",
    ),
    "bos-uri-cli": MarketExtension(
        extension_id="bos-uri-cli",
        name="BOS-URI CLI",
        version="1.0.0",
        author="@Prime",
        description="CLI tool for BOS-URI protocol testing and debugging",
        capabilities=["cli", "testing", "bos-uri"],
        tags=["developer", "tool", "cli"],
        eu_cost=0.2,
        rating=85.0,
        install_count=890,
        source_type="local",
        manifest_path="docs/archive/legacy_20260428/examples/02-cli-usage/README.md",
    ),
    "text-summarizer": MarketExtension(
        extension_id="text-summarizer",
        name="Text Summarizer",
        version="0.9.0",
        author="@Community",
        description="AI-powered text summarization using BOS-URI D-Intelligence integration",
        capabilities=["summarization", "nlp", "text"],
        tags=["ai", "nlp", "text-processing"],
        eu_cost=1.5,
        rating=78.0,
        install_count=456,
        source_type="local",
        manifest_path="docs/archive/legacy_20260428/examples/03-api-integration/README.md",
    ),
    "my-first-plugin": MarketExtension(
        extension_id="my-first-plugin",
        name="My First Plugin",
        version="1.0.0",
        author="@Prime",
        description="Step-by-step plugin development tutorial extension",
        capabilities=["education", "plugin-dev"],
        tags=["tutorial", "education", "plugin"],
        eu_cost=0.1,
        rating=95.0,
        install_count=5670,
        source_type="local",
        manifest_path="docs/archive/legacy_20260428/examples/04-plugin-development/README.md",
    ),
}


# ============================================================================
# Market API
# ============================================================================


class MarketAPI:
    """
    Extension Marketplace API.

    Architecture Compliance:
    - Located in D-Extension (L3) ✅
    - Uses BOS-URI for cross-domain calls (not direct D-* imports) ✅
    - Integrates with ExtensionManager ✅
    - Integrates with PluginRatingEngine ✅

    All methods are synchronous. Callers should use asyncio.to_thread()
    if async behavior is needed.
    """

    def __init__(
        self,
        catalog: dict[str, MarketExtension] | None = None,
        extensions_base: Path | str | None = None,
    ) -> None:
        """
        Initialize MarketAPI.

        Args:
            catalog: Optional catalog override (defaults to builtin catalog)
            extensions_base: Base path for extension sources
        """
        self._catalog = catalog if catalog is not None else dict(_BUILTIN_CATALOG)
        self._extensions_base = (
            Path(extensions_base) if extensions_base else Path("examples")
        )

    # =====================================================================
    # Catalog Operations
    # =====================================================================

    def list(
        self,
        filters: SearchFilters | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> dict[str, Any]:
        """
        List extensions with optional filtering.

        Args:
            filters: SearchFilters or None for no filter
            limit: Maximum results (default 50)
            offset: Pagination offset (default 0)

        Returns:
            dict with 'extensions', 'total', 'limit', 'offset'
        """
        filters = filters or SearchFilters()
        results = list(self._catalog.values())

        # Apply filters
        if filters.query:
            q = filters.query.lower()
            results = [
                ext
                for ext in results
                if q in ext.name.lower()
                or q in ext.description.lower()
                or q in ext.extension_id.lower()
            ]

        if filters.tags:
            results = [
                ext for ext in results if any(t in ext.tags for t in filters.tags)
            ]

        if filters.min_rating > 0:
            results = [ext for ext in results if ext.rating >= filters.min_rating]

        if filters.max_eu_cost < 999999.0:
            results = [ext for ext in results if ext.eu_cost <= filters.max_eu_cost]

        if filters.source_type:
            results = [
                ext for ext in results if ext.source_type == filters.source_type
            ]

        # Sort
        if filters.sort_by == "rating":
            results.sort(key=lambda e: e.rating, reverse=True)
        elif filters.sort_by == "installs":
            results.sort(key=lambda e: e.install_count, reverse=True)
        elif filters.sort_by == "name":
            results.sort(key=lambda e: e.name)
        elif filters.sort_by == "cost":
            results.sort(key=lambda e: e.eu_cost)

        total = len(results)
        page = results[offset : offset + limit]

        return {
            "extensions": [self._ext_to_dict(ext) for ext in page],
            "total": total,
            "limit": limit,
            "offset": offset,
        }

    def search(self, query: str, tags: list[str] | None = None, limit: int = 10) -> list[dict]:
        """
        Search extensions by query and optional tags.

        Args:
            query: Search query string
            tags: Optional list of required tags
            limit: Maximum results (default 10)

        Returns:
            List of matching extension dicts
        """
        filters = SearchFilters(query=query, tags=tags or [])
        result = self.list(filters=filters, limit=limit)
        return result["extensions"]

    def get(self, extension_id: str) -> dict[str, Any] | None:
        """
        Get full extension metadata.

        Args:
            extension_id: Extension ID

        Returns:
            Extension dict or None if not found
        """
        ext = self._catalog.get(extension_id)
        if ext is None:
            return None
        return self._ext_to_dict(ext, include_details=True)

    def rate(self, extension_id: str, path: Path | str | None = None) -> dict[str, Any]:
        """
        Get or compute rating for an extension.

        Args:
            extension_id: Extension ID
            path: Optional local path for on-demand rating

        Returns:
            Rating dict
        """
        ext = self._catalog.get(extension_id)
        if ext is None:
            return {"error": "Extension not found"}

        # If local path provided, re-rate
        if path:
            try:
                from organs.D_Extension.organs.plugin_rating_engine import get_rating_engine

                engine = get_rating_engine()
                rating = engine.rate(extension_id, Path(path))
                return rating.to_dict()
            except (ImportError, AttributeError, RuntimeError) as e:
                _log.warning("Failed to rate extension %s: %s", extension_id, e)
                return {"error": str(e)}

        # Return catalog rating
        return {
            "extension_id": extension_id,
            "rating": ext.rating,
            "install_count": ext.install_count,
        }

    # =====================================================================
    # Install Operations
    # =====================================================================

    def install(self, extension_id: str, install_path: Path | str | None = None) -> InstallResult:
        """
        Install an extension to the specified path.

        Args:
            extension_id: Extension to install
            install_path: Target path (defaults to config/extensions/{id})

        Returns:
            InstallResult
        """
        ext = self._catalog.get(extension_id)
        if ext is None:
            return InstallResult(success=False, extension_id=extension_id, error="Extension not found")

        if not ext.manifest_path:
            return InstallResult(success=False, extension_id=extension_id, error="No manifest path")

        manifest_full = self._extensions_base / ext.manifest_path
        if not manifest_full.exists():
            # Try relative to current dir
            manifest_full = Path(ext.manifest_path)

        if not manifest_full.exists():
            return InstallResult(success=False, extension_id=extension_id, error=f"Source not found: {manifest_full}")

        target = Path(install_path) if install_path else Path("config/extensions") / extension_id
        target.parent.mkdir(parents=True, exist_ok=True)

        import shutil as _shutil

        try:
            if manifest_full.is_dir():
                _shutil.copytree(manifest_full, target, dirs_exist_ok=True)
            else:
                target.mkdir(parents=True, exist_ok=True)
                _shutil.copy2(manifest_full, target / manifest_full.name)

            _log.info("Installed extension %s to %s", extension_id, target)

            # Update catalog install count
            ext.install_count += 1

            return InstallResult(
                success=True,
                extension_id=extension_id,
                version=ext.version,
                install_path=str(target),
                rating_before=ext.rating,
                rating_after=ext.rating,
            )

        except (OSError, _shutil.Error) as e:
            _log.exception("Install failed for %s", extension_id)
            return InstallResult(success=False, extension_id=extension_id, error=str(e))

    def install_with_dependencies(
        self, extension_id: str, install_path: Path | str | None = None
    ) -> list[InstallResult]:
        """
        Install extension with its dependencies.

        Args:
            extension_id: Extension to install
            install_path: Target path

        Returns:
            List of InstallResult (one per extension including deps)
        """
        results: list[InstallResult] = []

        # Main extension
        result = self.install(extension_id, install_path)
        results.append(result)

        # In production, would resolve and install dependencies here
        # For alpha, no dependency resolution

        return results

    # =====================================================================
    # Helpers
    # =====================================================================

    def _ext_to_dict(self, ext: MarketExtension, include_details: bool = False) -> dict:
        """Convert MarketExtension to dict."""
        base = {
            "extension_id": ext.extension_id,
            "name": ext.name,
            "version": ext.version,
            "author": ext.author,
            "description": ext.description,
            "rating": ext.rating,
            "eu_cost": ext.eu_cost,
            "install_count": ext.install_count,
            "tags": list(ext.tags),
            "source_type": ext.source_type,
        }
        if include_details:
            base["capabilities"] = list(ext.capabilities)
            base["manifest_path"] = ext.manifest_path
            base["readme_path"] = ext.readme_path
            base["compatibility"] = ext.compatibility
        return base

    def add_to_catalog(self, ext: MarketExtension) -> None:
        """Add or update extension in catalog."""
        self._catalog[ext.extension_id] = ext


# Singleton
_market_api: MarketAPI | None = None


def get_market_api() -> MarketAPI:
    """Get singleton instance."""
    global _market_api
    if _market_api is None:
        _market_api = MarketAPI()
    return _market_api
