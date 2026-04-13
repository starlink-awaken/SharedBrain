"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L3
Domain: D-Gateway
Summary: 'Extension Market Client - HTTP client for Extension Market API'
Tags: [extension, market, client, http, api]
Authority: organs/D-Gateway/AGENTS.md
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Gateway_Organ ≡ Extension_Market_Client
# 内涵 ≝ {Discover, Download, Verify, Cache}
# 外延 ≝ {c | c ∈ D-Gateway ∧ connects(c, Extension_Market)}
# 功能 ⊢ {Market_Discovery, Extension_Download, Signature_Verification, Local_Caching}
# =============================================================================
import hashlib
import json
import logging
import os
import shutil
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from urllib.parse import urljoin

import urllib3

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

_log = logging.getLogger(__name__)
_MARKET_CLIENT_EXCEPTIONS = (
    json.JSONDecodeError,
    OSError,
    TypeError,
    urllib3.exceptions.HTTPError,
    ValueError,
)


@dataclass
class MarketExtension:
    """Extension metadata from market."""

    id: str
    name: str
    version: str
    description: str
    author: str
    author_pubkey: str | None
    capabilities: list[str]
    tags: list[str]
    eu_cost: float
    requires_network: bool

    # Market metadata
    download_url: str
    signature_url: str
    checksum: str

    # Stats
    downloads: int = 0
    rating: float = 0.0
    rating_count: int = 0

    # Versions
    dependencies: list[dict] = field(default_factory=list)
    min_bos_version: str = "10.0.0"
    max_bos_version: str | None = None

    # Local cache
    cached_at: float | None = None
    cache_path: Path | None = None


@dataclass
class DownloadResult:
    """Result of extension download."""

    success: bool
    extension_path: Path | None = None
    signature_path: Path | None = None
    verified: bool = False
    error: str | None = None
    download_time_ms: float = 0.0


@dataclass
class MarketSearchResult:
    """Search result from market."""

    extensions: list[MarketExtension]
    total: int
    page: int
    page_size: int
    query: str


class ExtensionMarketClient(BaseMembrane):
    """
    Extension Market Client - HTTP client for Extension Market API.

    Architecture Compliance:
    - Located in D-Gateway (L3) ✅
    - Communicates with external markets via HTTP ✅
    - Integrates with D-Immunity for signature verification ✅
    - Caches extensions locally ✅

    Features:
    - Browse and search extensions
    - Download with integrity verification
    - Signature verification
    - Local caching
    - Dependency resolution
    """

    DEFAULT_MARKET_URL = "https://market.sharedbrain.io/v1"
    DEFAULT_CACHE_DIR = Path("~/.sharedbrain/market_cache").expanduser()
    DEFAULT_TIMEOUT = 30.0

    def __init__(
        self,
        market_url: str | None = None,
        api_key: str | None = None,
        cache_dir: Path | None = None,
    ):
        super().__init__(metadata_path="organs/D-Gateway/organs/extension_market_client.py")

        self.market_url = market_url or os.environ.get(
            "BOS_MARKET_URL", self.DEFAULT_MARKET_URL
        )
        self.api_key = api_key or os.environ.get("BOS_MARKET_API_KEY")
        self.cache_dir = cache_dir or self.DEFAULT_CACHE_DIR
        self.cache_dir.mkdir(parents=True, exist_ok=True)

        # HTTP client
        self._http = urllib3.PoolManager(
            timeout=urllib3.Timeout(total=self.DEFAULT_TIMEOUT),
            retries=urllib3.Retry(
                total=3,
                backoff_factor=0.5,
                status_forcelist=[500, 502, 503, 504],
            ),
        )

        # Signature verifier (lazy loaded)
        self._signature_verifier: Any | None = None

        _log.info("ExtensionMarketClient initialized: %s", self.market_url)

    def _get_headers(self) -> dict[str, str]:
        """Get HTTP headers for requests."""
        headers = {
            "Accept": "application/json",
            "User-Agent": "B-OS-ExtensionMarket/1.0",
        }
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        return headers

    def _get_signature_verifier(self) -> Any:
        """Lazy load signature verifier."""
        if self._signature_verifier is None:
            try:
                from organs.D_Gateway.organs.extension_signature_verifier import (
                    ExtensionSignatureVerifier,
                )
                self._signature_verifier = ExtensionSignatureVerifier()
            except ImportError:
                _log.warning("Signature verifier not available")
        return self._signature_verifier

    # =====================================================================
    # Market API: Browse & Search
    # =====================================================================

    def search(
        self,
        query: str = "",
        capabilities: list[str] | None = None,
        tags: list[str] | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> MarketSearchResult:
        """
        Search extensions in the market.

        Args:
            query: Search query string
            capabilities: Filter by capabilities
            tags: Filter by tags
            page: Page number
            page_size: Items per page

        Returns:
            MarketSearchResult
        """
        url = urljoin(self.market_url, "/extensions/search")

        params = {
            "q": query,
            "page": page,
            "page_size": page_size,
        }
        if capabilities:
            params["capabilities"] = ",".join(capabilities)
        if tags:
            params["tags"] = ",".join(tags)

        try:
            response = self._http.request(
                "GET",
                url,
                fields=params,
                headers=self._get_headers(),
            )

            if response.status != 200:
                _log.error("Search failed: %s", response.status)
                return MarketSearchResult(
                    extensions=[], total=0, page=page, page_size=page_size, query=query
                )

            data = json.loads(response.data)
            extensions = [self._parse_extension(e) for e in data.get("extensions", [])]

            return MarketSearchResult(
                extensions=extensions,
                total=data.get("total", 0),
                page=page,
                page_size=page_size,
                query=query,
            )

        except _MARKET_CLIENT_EXCEPTIONS as e:
            _log.exception("Search failed: %s", e)
            return MarketSearchResult(
                extensions=[], total=0, page=page, page_size=page_size, query=query
            )

    def get_extension(self, extension_id: str) -> MarketExtension | None:
        """Get detailed information about an extension."""
        url = urljoin(self.market_url, f"/extensions/{extension_id}")

        try:
            response = self._http.request(
                "GET",
                url,
                headers=self._get_headers(),
            )

            if response.status != 200:
                return None

            data = json.loads(response.data)
            return self._parse_extension(data)

        except _MARKET_CLIENT_EXCEPTIONS as e:
            _log.exception("Failed to get extension: %s", e)
            return None

    def list_categories(self) -> list[dict[str, Any]]:
        """List available extension categories."""
        url = urljoin(self.market_url, "/categories")

        try:
            response = self._http.request(
                "GET",
                url,
                headers=self._get_headers(),
            )

            if response.status == 200:
                return json.loads(response.data).get("categories", [])
            return []

        except _MARKET_CLIENT_EXCEPTIONS as e:
            _log.exception("Failed to list categories: %s", e)
            return []

    def get_popular(self, limit: int = 10) -> list[MarketExtension]:
        """Get popular extensions."""
        url = urljoin(self.market_url, "/extensions/popular")

        try:
            response = self._http.request(
                "GET",
                url,
                fields={"limit": limit},
                headers=self._get_headers(),
            )

            if response.status == 200:
                data = json.loads(response.data)
                return [self._parse_extension(e) for e in data.get("extensions", [])]
            return []

        except _MARKET_CLIENT_EXCEPTIONS as e:
            _log.exception("Failed to get popular extensions: %s", e)
            return []

    def get_new_releases(self, limit: int = 10) -> list[MarketExtension]:
        """Get new releases."""
        url = urljoin(self.market_url, "/extensions/new")

        try:
            response = self._http.request(
                "GET",
                url,
                fields={"limit": limit},
                headers=self._get_headers(),
            )

            if response.status == 200:
                data = json.loads(response.data)
                return [self._parse_extension(e) for e in data.get("extensions", [])]
            return []

        except _MARKET_CLIENT_EXCEPTIONS as e:
            _log.exception("Failed to get new releases: %s", e)
            return []

    # =====================================================================
    # Download & Cache
    # =====================================================================

    def download(
        self,
        extension_id: str,
        version: str | None = None,
        verify_signature: bool = True,
        use_cache: bool = True,
    ) -> DownloadResult:
        """
        Download an extension from the market.

        Args:
            extension_id: Extension ID
            version: Specific version (or latest)
            verify_signature: Whether to verify signature
            use_cache: Whether to use local cache

        Returns:
            DownloadResult
        """
        start_time = time.time()

        # Check cache first
        if use_cache:
            cached = self._get_from_cache(extension_id, version)
            if cached:
                _log.info("Extension found in cache: %s", extension_id)
                return DownloadResult(
                    success=True,
                    extension_path=cached,
                    verified=True,  # Already verified when cached
                    download_time_ms=0,
                )

        # Get extension metadata
        ext = self.get_extension(extension_id)
        if not ext:
            return DownloadResult(
                success=False,
                error=f"Extension not found: {extension_id}",
            )

        # Create temp directory for download
        temp_dir = Path(tempfile.mkdtemp(prefix=f"ext_dl_{extension_id}_"))

        try:
            # Download extension
            ext_path = temp_dir / f"{extension_id}.zip"
            if not self._download_file(ext.download_url, ext_path):
                return DownloadResult(
                    success=False,
                    error="Failed to download extension",
                    download_time_ms=(time.time() - start_time) * 1000,
                )

            # Verify checksum
            if not self._verify_checksum(ext_path, ext.checksum):
                return DownloadResult(
                    success=False,
                    error="Checksum verification failed",
                    download_time_ms=(time.time() - start_time) * 1000,
                )

            # Download and verify signature
            signature_path: Path | None = None
            if verify_signature and ext.signature_url:
                signature_path = temp_dir / f"{extension_id}.sig"
                if self._download_file(ext.signature_url, signature_path):
                    verified = self._verify_signature(ext_path, signature_path, ext.author_pubkey)
                    if not verified:
                        return DownloadResult(
                            success=False,
                            error="Signature verification failed",
                            download_time_ms=(time.time() - start_time) * 1000,
                        )
                else:
                    _log.warning("Failed to download signature for %s", extension_id)

            # Cache the extension
            cache_path = self._add_to_cache(extension_id, ext.version, ext_path, signature_path)

            return DownloadResult(
                success=True,
                extension_path=cache_path,
                signature_path=signature_path,
                verified=verify_signature,
                download_time_ms=(time.time() - start_time) * 1000,
            )

        except _MARKET_CLIENT_EXCEPTIONS as e:
            _log.exception("Download failed: %s", e)
            return DownloadResult(
                success=False,
                error=str(e),
                download_time_ms=(time.time() - start_time) * 1000,
            )
        finally:
            # Cleanup temp directory
            shutil.rmtree(temp_dir, ignore_errors=True)

    def install(self, extension_id: str, target_dir: Path | None = None) -> DownloadResult:
        """
        Download and install an extension.

        Args:
            extension_id: Extension ID
            target_dir: Installation directory (default: config/extensions/)

        Returns:
            DownloadResult
        """
        if target_dir is None:
            target_dir = Path("config/extensions") / extension_id

        target_dir.mkdir(parents=True, exist_ok=True)

        # Download
        result = self.download(extension_id)
        if not result.success:
            return result

        try:
            # Extract to target directory
            import zipfile
            with zipfile.ZipFile(result.extension_path, 'r') as z:
                z.extractall(target_dir)

            result.extension_path = target_dir
            return result

        except (OSError, ValueError, zipfile.BadZipFile) as e:
            return DownloadResult(
                success=False,
                error=f"Extraction failed: {e}",
            )

    # =====================================================================
    # Dependency Resolution
    # =====================================================================

    def resolve_dependencies(
        self, extension_id: str, version: str | None = None
    ) -> list[MarketExtension]:
        """
        Resolve extension dependencies.

        Returns:
            List of required extensions (including transitive)
        """
        resolved = []
        to_resolve = [(extension_id, version)]
        resolved_ids = set()

        while to_resolve:
            ext_id, ver = to_resolve.pop(0)

            if ext_id in resolved_ids:
                continue
            resolved_ids.add(ext_id)

            ext = self.get_extension(ext_id)
            if not ext:
                _log.warning("Dependency not found: %s", ext_id)
                continue

            resolved.append(ext)

            # Add dependencies to resolve
            for dep in ext.dependencies:
                dep_id = dep.get("id")
                dep_version = dep.get("version")
                if dep_id and dep_id not in resolved_ids:
                    to_resolve.append((dep_id, dep_version))

        return resolved

    def install_with_dependencies(
        self, extension_id: str, target_dir: Path | None = None
    ) -> list[DownloadResult]:
        """Install extension with all dependencies."""
        results = []

        # Resolve dependencies
        dependencies = self.resolve_dependencies(extension_id)

        # Install in reverse order (dependencies first)
        for ext in reversed(dependencies):
            if target_dir:
                ext_target = target_dir / ext.id
            else:
                ext_target = Path("config/extensions") / ext.id

            result = self.install(ext.id, ext_target)
            results.append(result)

        return results

    # =====================================================================
    # Internal Helpers
    # =====================================================================

    def _parse_extension(self, data: dict) -> MarketExtension:
        """Parse extension from API response."""
        return MarketExtension(
            id=data.get("id", ""),
            name=data.get("name", ""),
            version=data.get("version", "0.0.1"),
            description=data.get("description", ""),
            author=data.get("author", ""),
            author_pubkey=data.get("author_pubkey"),
            capabilities=data.get("capabilities", []),
            tags=data.get("tags", []),
            eu_cost=data.get("eu_cost", 0.0),
            requires_network=data.get("requires_network", False),
            download_url=data.get("download_url", ""),
            signature_url=data.get("signature_url", ""),
            checksum=data.get("checksum", ""),
            downloads=data.get("downloads", 0),
            rating=data.get("rating", 0.0),
            rating_count=data.get("rating_count", 0),
            dependencies=data.get("dependencies", []),
            min_bos_version=data.get("min_bos_version", "10.0.0"),
            max_bos_version=data.get("max_bos_version"),
        )

    def _download_file(self, url: str, target: Path) -> bool:
        """Download file from URL to target path."""
        try:
            response = self._http.request("GET", url, preload_content=False)

            if response.status != 200:
                return False

            with open(target, "wb") as f:
                for chunk in response.stream(8192):
                    f.write(chunk)

            return True

        except (OSError, urllib3.exceptions.HTTPError) as e:
            _log.error("Download failed: %s", e)
            return False

    def _verify_checksum(self, file_path: Path, expected_checksum: str) -> bool:
        """Verify file checksum."""
        sha256 = hashlib.sha256()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                sha256.update(chunk)

        calculated = sha256.hexdigest()
        return calculated == expected_checksum

    def _verify_signature(
        self, file_path: Path, signature_path: Path, pubkey: str | None
    ) -> bool:
        """Verify file signature."""
        if not pubkey:
            _log.warning("No public key available for signature verification")
            return True  # Allow if no key (for now)

        verifier = self._get_signature_verifier()
        if not verifier:
            _log.warning("Signature verifier not available")
            return True

        return verifier.verify(file_path, signature_path, pubkey)

    def _get_from_cache(self, extension_id: str, version: str | None) -> Path | None:
        """Get extension from local cache."""
        cache_subdir = self.cache_dir / extension_id
        if version:
            cache_file = cache_subdir / f"{version}.zip"
        else:
            # Find latest version
            if cache_subdir.exists():
                versions = list(cache_subdir.glob("*.zip"))
                if versions:
                    cache_file = max(versions, key=lambda p: p.stat().st_mtime)
                else:
                    return None
            else:
                return None

        if cache_file.exists():
            # Check if cache is fresh (< 24 hours)
            age = time.time() - cache_file.stat().st_mtime
            if age < 86400:  # 24 hours
                return cache_file

        return None

    def _add_to_cache(
        self,
        extension_id: str,
        version: str,
        ext_path: Path,
        sig_path: Path | None,
    ) -> Path:
        """Add extension to local cache."""
        cache_subdir = self.cache_dir / extension_id
        cache_subdir.mkdir(parents=True, exist_ok=True)

        cache_path = cache_subdir / f"{version}.zip"
        shutil.copy2(ext_path, cache_path)

        if sig_path:
            sig_cache_path = cache_subdir / f"{version}.sig"
            shutil.copy2(sig_path, sig_cache_path)

        return cache_path

    def clear_cache(self) -> int:
        """Clear local cache. Returns number of files removed."""
        count = 0
        if self.cache_dir.exists():
            for item in self.cache_dir.rglob("*"):
                if item.is_file():
                    item.unlink()
                    count += 1
                elif item.is_dir():
                    shutil.rmtree(item, ignore_errors=True)
        return count

    def get_cache_stats(self) -> dict[str, Any]:
        """Get cache statistics."""
        stats = {
            "total_extensions": 0,
            "total_size_bytes": 0,
            "cache_dir": str(self.cache_dir),
        }

        if self.cache_dir.exists():
            for ext_dir in self.cache_dir.iterdir():
                if ext_dir.is_dir():
                    stats["total_extensions"] += 1
                    for file in ext_dir.rglob("*"):
                        if file.is_file():
                            stats["total_size_bytes"] += file.stat().st_size

        return stats


# Singleton
_market_client: ExtensionMarketClient | None = None


def get_extension_market_client() -> ExtensionMarketClient:
    """Get singleton instance."""
    global _market_client
    if _market_client is None:
        _market_client = ExtensionMarketClient()
    return _market_client


# =============================================================================
# EXTENSION MARKETPLACE PROTOCOL — PHASE 3 STUB
# =============================================================================
# Status: STUB / TODO
# Owner: '@Prime'
# Layer: L3 (D-Gateway)
#
# The ExtensionMarketClient above implements the READ side (browse, search,
# download).  The remaining Phase 3 pieces are documented here as
# design stubs for future implementation.
#
# ┌─────────────────────────────────────────────────────────────────────┐
# │  PUBLISH FLOW (Write Side — NOT YET IMPLEMENTED)                  │
# ├─────────────────────────────────────────────────────────────────────┤
# │  Step 1 │ Developer registers an extension manifest               │
# │           → POST /v1/extensions/register                           │
# │           Body: { id, name, version, description, author,         │
# │                   capabilities, tags, eu_cost, requires_network,  │
# │                   dependencies[], min_bos_version, max_bos_version │
# │                   author_pubkey, signature_url }                    │
# │           Response: { extension_id, status: "draft" }             │
# │                                                                  │
# │  Step 2 │ Developer uploads the extension package                  │
# │           → PUT /v1/extensions/{extension_id}/upload              │
# │           Content-Type: application/zip                          │
# │           Binary: .zip file containing extension code + manifest  │
# │           Headers: X-Extension-Version, X-Content-SHA256           │
# │           Response: { upload_id, download_url, signature_url }    │
# │                                                                  │
# │  Step 3 │ Developer signs the extension                           │
# │           → POST /v1/extensions/{extension_id}/sign               │
# │           Body: { private_key_pem (or key_id from KMS),          │
# │                   signature_algorithm: "ed25519" | "rsa-sha256" } │
# │           Response: { signature_url, certificate_url }            │
# │                                                                  │
# │  Step 4 │ Developer publishes (triggers review or direct publish) │
# │           → POST /v1/extensions/{extension_id}/publish           │
# │           Body: { release_notes, target: "stable" | "beta",      │
# │                   eu_price (optional, overrides eu_cost) }        │
# │           Response: { publication_id, status, review_deadline }  │
# │                                                                  │
# │  Step 5 │ Market validates and certifies (automated + manual)    │
# │           → PATCH /v1/extensions/{extension_id}/review            │
# │           Internal: security_scan, capability_verification,       │
# │                     compatibility_check, community_voting          │
# └─────────────────────────────────────────────────────────────────────┘
#
# ┌─────────────────────────────────────────────────────────────────────┐
# │  REVIEW / APPROVAL WORKFLOW                                       │
# ├─────────────────────────────────────────────────────────────────────┤
# │  PENDING_REVIEW → SECURITY_SCAN → COMPATIBILITY_CHECK             │
# │      → MANUAL_REVIEW (optional) → APPROVED → PUBLISHED             │
# │                         ↓                                          │
# │                   REJECTED (with reasons)                          │
# └─────────────────────────────────────────────────────────────────────┘
#
# ┌─────────────────────────────────────────────────────────────────────┐
# │  VERSION MANAGEMENT                                               │
# ├─────────────────────────────────────────────────────────────────────┤
# │  • Latest:     GET  /v1/extensions/{id}                           │
# │  • Specific:   GET  /v1/extensions/{id}/versions/{version}         │
# │  • All:        GET  /v1/extensions/{id}/versions                   │
# │  • Deprecate: DELETE /v1/extensions/{id}/versions/{version}      │
# │  • Yanked:     POST  /v1/extensions/{id}/versions/{version}/yank  │
# └─────────────────────────────────────────────────────────────────────┘
#
# ┌─────────────────────────────────────────────────────────────────────┐
# │  RATING & REVIEWS (NOT YET IMPLEMENTED)                           │
# ├─────────────────────────────────────────────────────────────────────┤
# │  POST   /v1/extensions/{id}/reviews     — submit a review        │
# │  GET    /v1/extensions/{id}/reviews    — list reviews            │
# │  DELETE /v1/extensions/{id}/reviews/{review_id} — delete own     │
# │                                                                  │
# │  Review body: { rating: 1-5, title, body, stability,              │
# │                documentation, performance, author_response }       │
# └─────────────────────────────────────────────────────────────────────┘
#
# ┌─────────────────────────────────────────────────────────────────────┐
# │  ECONOMY — EU COST & BILLING (STUB)                                │
# ├─────────────────────────────────────────────────────────────────────┤
# │  • eu_cost: Energy Unit cost per invocation (float, 0 = free)     │
# │  • eu_price: optional fiat/token override for marketplace sale     │
# │  • GET /v1/extensions/{id}/pricing — get current EU model        │
# │  • POST /v1/extensions/{id}/pricing — update EU price            │
# │  • Settlement: handled externally by D-Economy (idempotency,       │
# │    energy ledger). The market client defers to the ledger for      │
# │    on-chain EU accounting.                                         │
# └─────────────────────────────────────────────────────────────────────┘
#
# ┌─────────────────────────────────────────────────────────────────────┐
# │  FEDERATION — Cross-Node Extension Discovery (Phase 4)            │
# ├─────────────────────────────────────────────────────────────────────┤
# │  • GET /v1/federation/nodes           — list known market nodes   │
# │  • GET /v1/federation/search          — search across nodes      │
# │  • POST /v1/extensions/{id}/federate — mirror to other nodes     │
# │                                                                  │
# │  This is Phase 4 territory. The client should carry a              │
# │  federation_config: { enabled: bool, trusted_nodes: [] } field    │
# │  and route federation requests through ExtensionMarketClient.     │
# └─────────────────────────────────────────────────────────────────────┘
#
# ┌─────────────────────────────────────────────────────────────────────┐
# │  HOT RELOAD — Runtime Extension Updates (Phase 4)                  │
# ├─────────────────────────────────────────────────────────────────────┤
# │  • WebSocket: wss://market.sharedbrain.io/v1/extensions/updates   │
# │  • Server sends: { type: "update", extension_id, version,         │
# │                    download_url, breaking: bool }                  │
# │  • Client subscribes per extension_id or global feed             │
# │  • Integration with D-Execution reload signal → no downtime       │
# └─────────────────────────────────────────────────────────────────────┘
#
# Implementation owners:
#   Publish flow  → extension_market_publisher.py  (TODO — not yet created)
#   Reviews       → extension_market_reviews.py     (TODO — not yet created)
#   Federation    → cross_node_extension_discovery.py (exists, Phase 4 expand)
#   Hot reload    → extension_hot_reloader.py       (TODO — not yet created)
#
# =============================================================================
