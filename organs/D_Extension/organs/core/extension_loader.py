from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L3
Domain: D-Extension
Summary: 'Extension Loader - Dynamic loading and lifecycle management for unified extensions'
Tags: [extension, loader, dynamic, lifecycle, sandbox]
Authority: organs/D-Extension/AGENTS.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# D_Execution_Component ≡ Extension_Loader
# 内涵 ≝ {Load, Validate, Instantiate, Lifecycle}
# 外延 ≝ {e | e ∈ D-Extension ∧ loads(e, UnifiedExtension)}
# 功能 ⊢ {Dynamic_Loading, Security_Validation, Sandbox_Execution}
# =============================================================================
import hashlib
import importlib
import importlib.util
import logging
import shutil
import subprocess
import sys
import tempfile
import zipfile
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from types import ModuleType
from typing import Any, Protocol

import yaml

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from organs.D_Extension.organs.core.extension_interface import (
    ExtensionManifest,
    UnifiedExtension,
)

_log = logging.getLogger(__name__)


def _load_extension_sandbox_components() -> tuple[type[Any], type[Any]]:
    try:
        extension_sandbox_mod = importlib.import_module(
            "organs.D_Immunity.organs.extension_sandbox"
        )
    except (ImportError, ModuleNotFoundError, AttributeError):
        raise
    return (
        extension_sandbox_mod.ExtensionSandbox,
        extension_sandbox_mod.SandboxConfig,
    )


def _load_security_validator_components() -> tuple[type[Any], type[Any], Callable[[], Any]]:
    try:
        extension_security_validator_mod = importlib.import_module(
            "organs.D_Immunity.organs.extension_security_validator"
        )
    except (ImportError, ModuleNotFoundError, AttributeError):
        raise
    return (
        extension_security_validator_mod.ExtensionSecurityValidator,
        extension_security_validator_mod.SecurityReport,
        extension_security_validator_mod.get_extension_security_validator,
    )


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
    security_report: Any | None = None  # Phase 2


@dataclass
class _FallbackSecurityFinding:
    severity: str
    category: str
    rule_id: str
    message: str
    file_path: str
    line_number: int
    column: int
    snippet: str
    remediation: str | None = None


@dataclass
class _FallbackSecurityReport:
    passed: bool
    score: float
    threat_level: int
    findings: list[_FallbackSecurityFinding] = field(default_factory=list)
    permissions: list[str] = field(default_factory=list)
    capabilities: list[str] = field(default_factory=list)
    manifest_issues: list[str] = field(default_factory=list)
    checksum_valid: bool = True
    signature_valid: bool | None = None


class _SecurityReportLike(Protocol):
    passed: bool
    score: float
    threat_level: int


_FALLBACK_SECURITY_PATTERN_SPECS = [
    ("__import__(", "code_injection", "high", "Dynamic import pattern"),
    ("compile(", "code_injection", "high", "Dynamic code compilation"),
    ("eval(", "code_injection", "critical", "Use of eval() detected"),
    ("exec(", "code_injection", "critical", "Use of exec() detected"),
    ("os.system", "privilege", "critical", "System command execution"),
    ("subprocess.call", "privilege", "high", "Subprocess execution"),
    ("subprocess.Popen", "privilege", "high", "Subprocess creation"),
]
_FALLBACK_SEVERITY_SCORES = {
    "critical": 25,
    "high": 15,
    "medium": 8,
    "low": 3,
}


class ExtensionLoader(BaseMembrane):
    """
    Extension Loader - Dynamic loading and lifecycle management.

    Architecture Compliance:
    - Located in D-Extension (L3) ✅
    - Uses BaseMembrane for security integration ✅
    - Communicates via BOS-URI (no direct D-* imports) ✅
    - Integrates with D-Immunity security (Phase 2) ✅
    - Supports sandbox isolation (Phase 2) ✅

    Features:
    - Load from local path, git repo, or extension market
    - Security scanning and validation (D-Immunity integration)
    - Sandbox isolation (container-level)
    - Hot reload support
    """

    # Standard extension installation paths
    EXTENSION_SEARCH_PATHS = [
        "config/extensions",  # Project-local extensions
        "~/.sharedbrain/extensions",  # User extensions
        "/usr/local/lib/sharedbrain/extensions",  # System extensions
    ]

    # Security policy levels
    SECURITY_STRICT = "strict"      # Reject any findings above low
    SECURITY_MODERATE = "moderate"  # Reject critical/high findings
    SECURITY_PERMISSIVE = "permissive"  # Reject only critical

    def __init__(self, security_policy: str = SECURITY_MODERATE) -> None:
        super().__init__(metadata_path="organs/D-Extension/organs/core/extension_loader.py")

        self._loaded_extensions: dict[str, UnifiedExtension] = {}
        self._extension_modules: dict[str, Any] = {}
        self._security_validator: Any | None = None
        self._sandbox: Any | None = None
        self._security_policy = security_policy

        # Phase 2: Initialize security components
        self._init_security_components()

        # Create extension directories if needed
        self._ensure_extension_paths()

    def _init_security_components(self) -> None:
        """Initialize Phase 2 security components."""
        try:
            _, _, get_security_validator = _load_security_validator_components()
            self._security_validator = get_security_validator()
            _log.info("ExtensionSecurityValidator initialized")
        except (
            AttributeError,
            ImportError,
            ModuleNotFoundError,
            OSError,
            RuntimeError,
            TypeError,
            ValueError,
        ) as e:
            _log.warning("Failed to initialize security validator: %s", e)

        try:
            extension_sandbox_cls, _ = _load_extension_sandbox_components()
            self._sandbox = extension_sandbox_cls()
            _log.info("ExtensionSandbox initialized (level: %s)",
                     self._sandbox._isolation_level)
        except (
            AttributeError,
            ImportError,
            ModuleNotFoundError,
            OSError,
            RuntimeError,
            TypeError,
            ValueError,
        ) as e:
            _log.warning("Failed to initialize sandbox: %s", e)

    def _ensure_extension_paths(self) -> None:
        """Ensure extension directories exist."""
        for path in self.EXTENSION_SEARCH_PATHS:
            try:
                expanded = Path(path).expanduser()
                # Only create user-writable paths, skip system paths
                if "/usr/" not in str(expanded) and "/opt/" not in str(expanded):
                    expanded.mkdir(parents=True, exist_ok=True)
            except PermissionError:
                # Skip paths we don't have permission to create
                pass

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

    def load(self, source: ExtensionSource, use_sandbox: bool = False) -> LoadResult:
        """
        Load an extension from a source.

        Args:
            source: ExtensionSource describing where to load from
            use_sandbox: Whether to load extension in sandbox (Phase 2)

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

            # Phase 3: Security validation (Phase 2 enhanced)
            security_report = self._perform_security_validation(package_path)
            if not self._check_security_policy(security_report):
                return LoadResult(
                    success=False,
                    error=f"Security validation failed (score: {security_report.score}, TL: {security_report.threat_level})",
                    security_report=security_report,
                )

            # Phase 4: Load and instantiate
            if use_sandbox and self._sandbox:
                # Phase 2: Sandbox execution
                result = self._load_in_sandbox(package_path, security_report)
            else:
                # Phase 1: Direct loading
                result = self._load_from_path(package_path)

            if result.success and result.extension:
                # Register in local cache
                self._loaded_extensions[result.manifest.extension_id] = result.extension

                _log.info(
                    "Successfully loaded extension %s v%s (security score: %.1f)",
                    result.manifest.extension_id,
                    result.manifest.version,
                    security_report.score if security_report else 100.0,
                )

            return result

        except (AttributeError, ImportError, OSError, RuntimeError, SyntaxError, TypeError, ValueError) as e:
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
        except (AttributeError, OSError, RuntimeError, TypeError, ValueError) as e:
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

        except (AttributeError, KeyError, OSError, RuntimeError, TypeError, ValueError) as e:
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
        # Stub: source storage deferred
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
            except (AttributeError, OSError, RuntimeError, TypeError, ValueError) as e:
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

        except (AttributeError, ImportError, OSError, RuntimeError, SyntaxError, TypeError, ValueError) as e:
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
            with open(manifest_file, encoding="utf-8") as f:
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

        except (OSError, TypeError, ValueError, yaml.YAMLError) as e:
            _log.error("Failed to read manifest from %s: %s", path, e)
            return None

    def _import_extension_module(self, path: Path, extension_id: str) -> ModuleType | None:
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

        except (AttributeError, ImportError, OSError, RuntimeError, SyntaxError, TypeError, ValueError) as e:
            _log.error("Failed to import module from %s: %s", module_file, e)
            return None

    def _find_extension_class(self, module: ModuleType) -> type[UnifiedExtension] | None:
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
        except OSError as e:
            _log.error("Checksum verification failed: %s", e)
            return False

    def _perform_security_scan(self, path: Path) -> _FallbackSecurityReport:
        """Perform security scan on extension package."""
        # If a custom validator is set, use it
        if self._security_validator:
            return self._security_validator(path)

        findings: list[_FallbackSecurityFinding] = []
        for file in path.rglob("*.py"):
            try:
                content = file.read_text(encoding="utf-8")
                for line_num, line in enumerate(content.splitlines(), 1):
                    stripped = line.strip()
                    if stripped.startswith("#"):
                        continue
                    for pattern, category, severity, message in _FALLBACK_SECURITY_PATTERN_SPECS:
                        if pattern not in line:
                            continue
                        findings.append(
                            _FallbackSecurityFinding(
                                severity=severity,
                                category=category,
                                rule_id=f"FALLBACK_{pattern.upper().replace('(', '').replace('.', '_')}",
                                message=message,
                                file_path=str(file),
                                line_number=line_num,
                                column=line.find(pattern),
                                snippet=stripped[:100],
                            )
                        )
            except OSError as e:
                findings.append(
                    _FallbackSecurityFinding(
                        severity="high",
                        category="scan_error",
                        rule_id="FALLBACK_SCAN_ERROR",
                        message=f"Failed to read file during fallback security scan: {e}",
                        file_path=str(file),
                        line_number=0,
                        column=0,
                        snippet="",
                    )
                )

        score = 100.0 - sum(
            _FALLBACK_SEVERITY_SCORES.get(finding.severity, 0) for finding in findings
        )
        score = max(0.0, score)
        critical_count = sum(1 for finding in findings if finding.severity == "critical")
        high_count = sum(1 for finding in findings if finding.severity == "high")
        if critical_count > 0:
            threat_level = 4
        elif high_count > 0 or score < 70:
            threat_level = 2
        elif findings:
            threat_level = 1
        else:
            threat_level = 0

        return _FallbackSecurityReport(
            passed=not findings,
            score=score,
            threat_level=threat_level,
            findings=findings,
            permissions=[],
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

        except (OSError, RuntimeError, subprocess.SubprocessError, ValueError) as e:
            _log.error("Failed to clone git repo: %s", e)
            return None

    def _extract_zip(self, zip_path: str) -> Path | None:
        """Extract zip file to temp directory."""
        try:
            temp_dir = Path(tempfile.mkdtemp(prefix="ext_"))

            with zipfile.ZipFile(zip_path, "r") as z:
                z.extractall(temp_dir)

            return temp_dir

        except (OSError, ValueError, zipfile.BadZipFile, zipfile.LargeZipFile) as e:
            _log.error("Failed to extract zip: %s", e)
            return None

    # =================================================================
    # Phase 2: Security Methods
    # =================================================================

    def _perform_security_validation(self, package_path: Path) -> _SecurityReportLike:
        """
        Perform comprehensive security validation (Phase 2).

        Args:
            package_path: Path to extension package

        Returns:
            SecurityReport with validation results
        """
        if self._security_validator:
            return self._security_validator.validate(package_path)
        else:
            # Fallback to basic validation
            return self._perform_security_scan(package_path)

    def _check_security_policy(self, report: _SecurityReportLike | None) -> bool:
        """
        Check if security report passes current policy.

        Args:
            report: Security validation report

        Returns:
            True if passes policy
        """
        if not report:
            return False

        # Critical findings always reject
        if report.threat_level >= 4:
            return False

        if self._security_policy == self.SECURITY_STRICT:
            # Strict: Only accept high scores and low threat levels
            return report.score >= 90 and report.threat_level <= 1

        elif self._security_policy == self.SECURITY_MODERATE:
            # Moderate: Accept medium scores, reject high TL
            return report.score >= 70 and report.threat_level <= 2

        elif self._security_policy == self.SECURITY_PERMISSIVE:
            # Permissive: Accept unless critical findings
            return report.threat_level <= 3

        return report.passed

    def _load_in_sandbox(
        self,
        package_path: Path,
        security_report: _SecurityReportLike,
    ) -> LoadResult:
        """
        Load extension in sandbox (Phase 2).

        Args:
            package_path: Path to extension
            security_report: Security validation report

        Returns:
            LoadResult
        """
        if not self._sandbox:
            return LoadResult(
                success=False,
                error="Sandbox not available",
            )

        try:
            # Configure sandbox based on security report
            _, sandbox_config_cls = _load_extension_sandbox_components()
            config = sandbox_config_cls(
                max_memory_mb=256,
                max_cpu_percent=50.0,
                max_wall_time_seconds=30.0,
                network_mode="none" if security_report.threat_level > 0 else "restricted",
            )

            # Execute extension in sandbox
            result = self._sandbox.execute_extension(
                package_path,
                task_payload={"action": "initialize"},
                config=config,
            )

            if result.success:
                # For sandboxed execution, we need to load differently
                # The extension runs in subprocess, not in-process
                _log.info("Extension loaded in sandbox mode (subprocess isolation)")

                # Read manifest for metadata
                manifest = self._read_manifest(package_path)

                # Create a proxy extension (for sandboxed mode)
                # In full implementation, this would create a proxy that
                # communicates with the sandboxed subprocess
                return LoadResult(
                    success=True,
                    manifest=manifest,
                    error=None,
                    warnings=["Running in sandbox mode - limited functionality"],
                )
            else:
                return LoadResult(
                    success=False,
                    error=f"Sandbox execution failed: {result.stderr}",
                )

        except (
            AttributeError,
            ImportError,
            ModuleNotFoundError,
            OSError,
            RuntimeError,
            TypeError,
            ValueError,
        ) as e:
            _log.exception("Sandbox loading failed: %s", e)
            return LoadResult(success=False, error=str(e))

    def get_security_policy(self) -> str:
        """Get current security policy."""
        return self._security_policy

    def set_security_policy(self, policy: str) -> None:
        """
        Set security policy.

        Args:
            policy: One of SECURITY_STRICT, SECURITY_MODERATE, SECURITY_PERMISSIVE
        """
        valid_policies = [
            self.SECURITY_STRICT,
            self.SECURITY_MODERATE,
            self.SECURITY_PERMISSIVE,
        ]
        if policy in valid_policies:
            self._security_policy = policy
            _log.info("Security policy set to: %s", policy)
        else:
            raise ValueError(f"Invalid security policy: {policy}")

    def get_security_status(self) -> dict[str, Any]:
        """Get security component status."""
        return {
            "security_policy": self._security_policy,
            "validator_available": self._security_validator is not None,
            "sandbox_available": self._sandbox is not None,
            "sandbox_level": self._sandbox._isolation_level if self._sandbox else None,
        }

    def _download_from_market(
        self,
        extension_id: str,
        version: str,
        market_url: str | None,
    ) -> Path | None:
        """Download extension from market (placeholder for Phase 4)."""
        # Stub: market client integration deferred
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
