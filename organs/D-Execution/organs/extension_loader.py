"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L3
Domain: D-Execution
Summary: 'Extension Loader - Dynamic loading and lifecycle management for unified extensions'
Tags: [extension, loader, dynamic, lifecycle, sandbox]
Authority: organs/D_Execution/AGENTS.md
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# D_Execution_Component ≡ Extension_Loader
# 内涵 ≝ {Load, Validate, Instantiate, Lifecycle}
# 外延 ≝ {e | e ∈ D-Execution ∧ loads(e, UnifiedExtension)}
# 功能 ⊢ {Dynamic_Loading, Security_Validation, Sandbox_Execution}
# =============================================================================

import hashlib
import importlib.util
import json
import logging
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable
from urllib.parse import urlparse

import yaml

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from organs.D_Execution.organs.extension_interface import (
    ExtensionManifest,
    UnifiedExtension,
)

_log = logging.getLogger(__name__)


@dataclass
class ExtensionSource:
    """Source specification for loading an extension."""

    source_type: str  # 'local', 'git', 'market', 'zip'
    location: str  # path, URL, or package identifier
    version: str = "latest"
    checksum: str | None = None  # Expected SHA256 checksum
    auth_token: str | None = None  # For private repositories


@dataclass
class LoadResult:
    """Result of an extension load operation."""

    success: bool
    extension: UnifiedExtension | None = None
    manifest: ExtensionManifest | None = None
    error: str | None = None
    warnings: list[str] = field(default_factory=list)


@dataclass
class SecurityReport:
    """Security validation report for an extension."""

    passed: bool
    score: float  # 0.0 - 100.0
    issues: list[dict] = field(default_factory=list)
    permissions: list[str] = field(default_factory=list)


class ExtensionLoader(BaseMembrane):
    """
    Extension Loader - Dynamic loading and lifecycle management.

    Architecture Compliance:
    - Located in D-Execution (L3) ✅
    - Uses BaseMembrane for security integration ✅
    - Communicates via BOS-URI (no direct D-* imports) ✅
    - Delegates security to D-Immunity (via callbacks) ✅

    Features:
    - Load from local path, git repo, or extension market
    - Security scanning and validation
    - Sandbox isolation (preparation for Phase 2)
    - Hot reload support
    """

    # Standard extension installation paths
    EXTENSION_SEARCH_PATHS = [
        "config/extensions",  # Project-local extensions
        "~/.sharedbrain/extensions",  # User extensions
        "/usr/local/lib/sharedbrain/extensions",  # System extensions
    ]

    def __init__(self):
        super().__init__(metadata_path="organs/D_Execution/organs/extension_loader.py")
        
        self._loaded_extensions: dict[str, UnifiedExtension] = {}
        self._extension_modules: dict[str, Any] = {}
        self._security_validator: Callable | None = None
        self._sandbox_factory: Callable | None = None
        
        # Create extension directories if needed
        self._ensure_extension_paths()

    def _ensure_extension_paths(self) -> None:
        """Ensure extension directories exist."""
        for path in self.EXTENSION_SEARCH_PATHS:
            expanded = Path(path).expanduser()
            expanded.mkdir(parents=True, exist_ok=True)

    def set_security_validator(self, validator: Callable) -> None:
        """
        Set the security validation callback.
        
        Args:
            validator: Function that takes a path and returns SecurityReport
        """
        self._security_validator = validator

    def set_sandbox_factory(self, factory: Callable) -> None:
        """
        Set the sandbox factory for isolated execution.
        
        Args:
            factory: Function that creates a sandbox context
        """
        self._sandbox_factory = factory

    # =====================================================================
    # Public API: Load Methods
    # =====================================================================

    def load(self, source: ExtensionSource) -> LoadResult:
        """
        Load an extension from a source.

        Args:
            source: ExtensionSource describing where to load from

        Returns:
            LoadResult with extension instance or error
        """
        _log.info("Loading extension from %s: %s", source.source_type, source.location)

        try:
            # Phase 1: Acquire extension package
            package_path = self._acquire_package(source)
            if not package_path:
                return LoadResult(
                    success=False,
                    error=f"Failed to acquire package from {source.location}",
                )

            # Phase 2: Validate package integrity
            if source.checksum:
                if not self._verify_checksum(package_path, source.checksum):
                    return LoadResult(
                        success=False,
                        error="Checksum verification failed",
                    )

            # Phase 3: Security scan
            security_report = self._perform_security_scan(package_path)
            if not security_report.passed:
                return LoadResult(
                    success=False,
                    error=f"Security scan failed: {security_report.issues}",
                )

            # Phase 4: Load and instantiate
            result = self._load_from_path(package_path)
            
            if result.success and result.extension:
                # Register in local cache
                self._loaded_extensions[result.manifest.extension_id] = result.extension
                
                _log.info(
                    "Successfully loaded extension %s v%s",
                    result.manifest.extension_id,
                    result.manifest.version,
                )

            return result

        except Exception as e:
            _log.exception("Extension loading failed: %s", e)
            return LoadResult(success=False, error=str(e))

    def load_from_path(self, path: str | Path) -> LoadResult:
        """Load extension from local file system path."""
        source = ExtensionSource(source_type="local", location=str(path))
        return self.load(source)

    def load_from_market(
        self,
        extension_id: str,
        version: str = "latest",
        market_url: str | None = None,
    ) -> LoadResult:
        """
        Load extension from extension market.
        
        Args:
            extension_id: Extension identifier in the market
            version: Version to load (default: latest)
            market_url: Custom market URL (optional)
        """
        # This will be fully implemented in Phase 4
        # For now, use a placeholder market client
        _log.info("Loading %s@%s from market", extension_id, version)
        
        try:
            package_path = self._download_from_market(
                extension_id, version, market_url
            )
            if package_path:
                source = ExtensionSource(
                    source_type="market",
                    location=str(package_path),
                    version=version,
                )
                return self.load(source)
            else:
                return LoadResult(
                    success=False,
                    error=f"Extension {extension_id}@{version} not found in market",
                )
        except Exception as e:
            return LoadResult(success=False, error=str(e))

    def unload(self, extension_id: str) -> bool:
        """
        Unload an extension.

        Args:
            extension_id: ID of extension to unload

        Returns:
            True if unloaded successfully
        """
        if extension_id not in self._loaded_extensions:
            _log.warning("Extension %s not loaded", extension_id)
            return False

        try:
            extension = self._loaded_extensions[extension_id]
            
            # Deactivate if active
            if extension.is_active:
                extension.deactivate()
            
            # Remove from cache
            del self._loaded_extensions[extension_id]
            
            if extension_id in self._extension_modules:
                del self._extension_modules[extension_id]

            _log.info("Unloaded extension %s", extension_id)
            return True

        except Exception as e:
            _log.error("Failed to unload extension %s: %s", extension_id, e)
            return False

    def reload(self, extension_id: str) -> LoadResult:
        """Reload an extension (hot reload)."""
        if extension_id not in self._loaded_extensions:
            return LoadResult(
                success=False,
                error=f"Extension {extension_id} not loaded",
            )

        # Get original source (stored in extension metadata)
        extension = self._loaded_extensions[extension_id]
        
        # TODO: Store and retrieve original source
        # For now, require manual reload
        return LoadResult(
            success=False,
            error="Hot reload not yet implemented - use unload() + load()",
        )

    # =====================================================================
    # Discovery Methods
    # =====================================================================

    def discover_local(self) -> list[ExtensionManifest]:
        """Discover available extensions in local paths."""
        manifests = []
        
        for path in self.EXTENSION_SEARCH_PATHS:
            expanded = Path(path).expanduser()
            if not expanded.exists():
                continue
                
            for item in expanded.iterdir():
                if item.is_dir():
                    manifest = self._read_manifest(item)
                    if manifest:
                        manifests.append(manifest)

        return manifests

    def get_loaded_extensions(self) -> list[tuple[str, ExtensionManifest]]:
        """Get list of currently loaded extensions."""
        result = []
        for ext_id, ext in self._loaded_extensions.items():
            try:
                manifest = ext.get_manifest()
                result.append((ext_id, manifest))
            except Exception as e:
                _log.error("Failed to get manifest for %s: %s", ext_id, e)
        return result

    # =====================================================================
    # Private Implementation Methods
    # =====================================================================

    def _acquire_package(self, source: ExtensionSource) -> Path | None:
        """Acquire extension package from source."""
        if source.source_type == "local":
            path = Path(source.location).expanduser()
            return path if path.exists() else None
            
        elif source.source_type == "git":
            return self._clone_git_repo(source.location, source.version)
            
        elif source.source_type == "market":
            return Path(source.location) if Path(source.location).exists() else None
            
        elif source.source_type == "zip":
            return self._extract_zip(source.location)
            
        else:
            _log.error("Unknown source type: %s", source.source_type)
            return None

    def _load_from_path(self, path: Path) -> LoadResult:
        """Load extension from a local path."""
        path = Path(path)
        
        # Read manifest
        manifest = self._read_manifest(path)
        if not manifest:
            return LoadResult(
                success=False,
                error=f"No valid manifest found in {path}",
            )

        # Check if already loaded
        if manifest.extension_id in self._loaded_extensions:
            return LoadResult(
                success=False,
                error=f"Extension {manifest.extension_id} already loaded",
            )

        try:
            # Find and load the main module
            module = self._import_extension_module(path, manifest.extension_id)
            if not module:
                return LoadResult(
                    success=False,
                    error=f"Failed to import extension module from {path}",
                )

            # Find UnifiedExtension subclass
            extension_class = self._find_extension_class(module)
            if not extension_class:
                return LoadResult(
                    success=False,
                    error=f"No UnifiedExtension subclass found in {path}",
                )

            # Instantiate
            extension = extension_class()
            
            return LoadResult(
                success=True,
                extension=extension,
                manifest=manifest,
            )

        except Exception as e:
            _log.exception("Failed to load extension from %s: %s", path, e)
            return LoadResult(success=False, error=str(e))

    def _read_manifest(self, path: Path) -> ExtensionManifest | None:
        """Read extension.yaml manifest from path."""
        manifest_file = path / "extension.yaml"
        if not manifest_file.exists():
            manifest_file = path / "plugin.yaml"  # Backward compatibility
            if not manifest_file.exists():
                return None

        try:
            with open(manifest_file) as f:
                data = yaml.safe_load(f)

            return ExtensionManifest(
                extension_id=data.get("name", ""),
                version=data.get("version", "0.0.1"),
                name=data.get("name", ""),
                description=data.get("description", ""),
                author=data.get("author", ""),
                capabilities=data.get("capabilities", []),
                cost_class=data.get("cost_class", "medium"),
                mode=data.get("mode", "active"),
                max_eu_budget=data.get("max_eu_budget", 100.0),
                requires_network=data.get("requires_network", False),
            )

        except Exception as e:
            _log.error("Failed to read manifest from %s: %s", path, e)
            return None

    def _import_extension_module(self, path: Path, extension_id: str) -> Any:
        """Import extension module from path."""
        # Find the main module file
        module_file = path / "__init__.py"
        if not module_file.exists():
            # Look for a single Python file with matching name
            py_files = list(path.glob("*.py"))
            if len(py_files) == 1:
                module_file = py_files[0]
            else:
                _log.error("Cannot determine main module file in %s", path)
                return None

        try:
            # Create a unique module name
            module_name = f"_extension_{extension_id}_{hash(str(path))}"
            
            # Load the module
            spec = importlib.util.spec_from_file_location(module_name, module_file)
            if not spec or not spec.loader:
                return None
                
            module = importlib.util.module_from_spec(spec)
            sys.modules[module_name] = module
            spec.loader.exec_module(module)
            
            self._extension_modules[extension_id] = module
            return module

        except Exception as e:
            _log.error("Failed to import module from %s: %s", module_file, e)
            return None

    def _find_extension_class(self, module: Any) -> type[UnifiedExtension] | None:
        """Find UnifiedExtension subclass in module."""
        for name in dir(module):
            obj = getattr(module, name)
            if (
                isinstance(obj, type)
                and issubclass(obj, UnifiedExtension)
                and obj is not UnifiedExtension
            ):
                return obj
        return None

    def _verify_checksum(self, path: Path, expected: str) -> bool:
        """Verify SHA256 checksum of a file or directory."""
        try:
            if path.is_file():
                sha256 = hashlib.sha256(path.read_bytes()).hexdigest()
            else:
                # For directories, hash all files
                sha256 = hashlib.sha256()
                for file in sorted(path.rglob("*")):
                    if file.is_file():
                        sha256.update(file.read_bytes())
                sha256 = sha256.hexdigest()
                
            return sha256 == expected
        except Exception as e:
            _log.error("Checksum verification failed: %s", e)
            return False

    def _perform_security_scan(self, path: Path) -> SecurityReport:
        """Perform security scan on extension package."""
        # If a custom validator is set, use it
        if self._security_validator:
            return self._security_validator(path)

        # Basic security checks (Phase 1)
        issues = []
        permissions = []
        
        # Check for suspicious patterns
        suspicious_patterns = [
            b"__import__",
            b"exec(",
            b"eval(",
            b"os.system",
            b"subprocess.call",
        ]
        
        for file in path.rglob("*.py"):
            try:
                content = file.read_bytes()
                for pattern in suspicious_patterns:
                    if pattern in content:
                        issues.append({
                            "file": str(file),
                            "pattern": pattern.decode(),
                            "severity": "warning",
                        })
            except Exception as e:
                issues.append({
                    "file": str(file),
                    "error": str(e),
                    "severity": "error",
                })

        # Calculate score
        score = 100.0 - (len(issues) * 5.0)
        score = max(0.0, score)
        
        passed = score >= 80.0 and not any(
            i.get("severity") == "error" for i in issues
        )

        return SecurityReport(
            passed=passed,
            score=score,
            issues=issues,
            permissions=permissions,
        )

    def _clone_git_repo(self, url: str, ref: str) -> Path | None:
        """Clone a git repository to temp directory."""
        try:
            temp_dir = Path(tempfile.mkdtemp(prefix="ext_"))
            
            cmd = ["git", "clone", "--depth", "1"]
            if ref != "latest":
                cmd.extend(["--branch", ref])
            cmd.extend([url, str(temp_dir)])
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=120,
            )
            
            if result.returncode == 0:
                return temp_dir
            else:
                _log.error("Git clone failed: %s", result.stderr)
                shutil.rmtree(temp_dir, ignore_errors=True)
                return None
                
        except Exception as e:
            _log.error("Failed to clone git repo: %s", e)
            return None

    def _extract_zip(self, zip_path: str) -> Path | None:
        """Extract zip file to temp directory."""
        try:
            temp_dir = Path(tempfile.mkdtemp(prefix="ext_"))
            
            with zipfile.ZipFile(zip_path, 'r') as z:
                z.extractall(temp_dir)
                
            return temp_dir
            
        except Exception as e:
            _log.error("Failed to extract zip: %s", e)
            return None

    def _download_from_market(
        self,
        extension_id: str,
        version: str,
        market_url: str | None,
    ) -> Path | None:
        """Download extension from market (placeholder for Phase 4)."""
        # TODO: Implement market client
        _log.warning("Market download not yet implemented")
        return None


# Singleton instance
_loader_instance: ExtensionLoader | None = None


def get_extension_loader() -> ExtensionLoader:
    """Get the singleton ExtensionLoader instance."""
    global _loader_instance
    if _loader_instance is None:
        _loader_instance = ExtensionLoader()
    return _loader_instance
