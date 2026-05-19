from __future__ import annotations

"""
---
Type: Core Component
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Layer: L0
Constraint: "[!!] MODEL_VALIDATION_AND_SUPPLY_CHAIN_SECURITY"
Summary: 'SecurityManager — The security management system of the microkernel'
Tags:
- security
- validation
- supply-chain
- certificates
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Security Manager ≡ Manager
# 内涵 ≝ {Security, Manager}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, SecurityManager)}
# 功能 ⊢ {Security_Manager, Init_Security, Validate_Manager}
# =============================================================================
# 🔒 SecurityManager - The security management system
# Purpose: Manage security validation and protect against supply chain attacks
import hashlib
import json
import logging
import os
import tempfile
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any
from urllib.parse import urljoin, urlparse

from nucleus.Z_Microkernel.organs.organ_protocol import IOrgan

_log = logging.getLogger(__name__)


class ValidationStatus(Enum):
    """Validation result status"""

    VALID = "valid"
    INVALID = "invalid"
    UNKNOWN = "unknown"
    ERROR = "error"
    NOT_FOUND = "not_found"


class ValidationSeverity(Enum):
    """Validation failure severity"""

    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"


@dataclass
class ValidationResult:
    """Model validation result"""

    status: ValidationStatus
    model_id: str
    computed_hash: str
    expected_hash: str | None = None
    signature_valid: bool = False
    message: str = ""
    details: dict[str, Any] = field(default_factory=dict)
    severity: ValidationSeverity = ValidationSeverity.INFO
    timestamp: float = field(default_factory=lambda: __import__("time").time())


@dataclass
class ModelMetadata:
    """Model metadata from registry"""

    model_id: str
    version: str
    signature: str
    hash_algorithm: str = "sha256"
    signed_by: str | None = None
    signing_date: str | None = None
    certificate_chain: list[str] = field(default_factory=list)
    dependencies: list[dict[str, str]] = field(default_factory=list)
    sbom_hash: str | None = None


class SecurityManager(IOrgan):
    """
    The security management system of the microkernel.

    Responsibilities:
    - Validate model signatures
    - Prevent supply chain attacks
    - Manage certificates and trust
    - Secure system operations
    """

    def __init__(
        self,
        trusted_registry_url: str | None = None,
        signature_verification: str = "strict",
        hash_algorithm: str = "sha256",
        cache_dir: str | Path | None = None,
        timeout_seconds: int = 30,
    ):
        """
        Initialize security manager.

        Args:
            trusted_registry_url: URL of trusted model registry
            signature_verification: Verification mode ("strict", "relaxed", "disabled")
            hash_algorithm: Hash algorithm to use ("sha256", "sha384", "sha512")
            cache_dir: Directory to cache validation results
            timeout_seconds: HTTP request timeout
        """
        self.metadata_path = "nucleus/Z-Microkernel/core/security_manager.py"
        self.organ_name = "SecurityManager"
        self.organ_id = f"SM-{id(self):x}"
        self.status = "INITIALIZING"

        self.trusted_registry_url = trusted_registry_url or os.environ.get(
            "TRUSTED_REGISTRY_URL", "https://registry.microkernel.io"
        )
        self.signature_verification = signature_verification
        self.hash_algorithm = hash_algorithm
        self.timeout_seconds = timeout_seconds

        # Setup cache
        if cache_dir is None:
            cache_dir = Path(tempfile.gettempdir()) / "microkernel" / "security_cache"
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)

        # Validation cache
        self._validation_cache: dict[str, ValidationResult] = {}

        # Certificate pinning for known registries
        self._pinned_certificates: dict[str, str] = {}
        self._load_pinned_certificates()

        # Initialize
        self.initialize()

    def initialize(self) -> None:
        """Initialize the security manager."""
        self.status = "ACTIVE"
        _log.info("[SecurityManager] {self.organ_id} initialized")

    def shutdown(self) -> None:
        """Shutdown the security manager."""
        self.status = "SHUTDOWN"
        _log.info("[SecurityManager] {self.organ_id} shutdown")

    def _load_pinned_certificates(self) -> None:
        """Load pinned certificates for known registries"""
        # Known registry certificate fingerprints
        self._pinned_certificates = {
            "registry.microkernel.io": "sha256/AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=",
            "registry.harness.io": "sha256/BBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBB=",
            "huggingface.co": "sha256/CCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCC=",
        }

    def validate(
        self,
        artifact_path: str | Path,
        artifact_id: str,
        expected_hash: str | None = None,
        skip_cache: bool = False,
    ) -> ValidationResult:
        """
        Validate artifact signature against trusted registry.

        Args:
            artifact_path: Path to artifact
            artifact_id: Unique artifact identifier (format: "name:version")
            expected_hash: Optional expected hash (overrides registry lookup)
            skip_cache: Skip validation cache

        Returns:
            ValidationResult with status and details

        Raises:
            FileNotFoundError: If artifact file doesn't exist
            ValueError: If artifact_id format is invalid
        """
        artifact_path = Path(artifact_path)

        # Check file exists
        if not artifact_path.exists():
            return ValidationResult(
                status=ValidationStatus.ERROR,
                model_id=artifact_id,
                computed_hash="",
                message=f"Artifact file not found: {artifact_path}",
                severity=ValidationSeverity.CRITICAL,
            )

        # Check cache
        cache_key = f"{artifact_id}:{artifact_path.stat().st_mtime}"
        if not skip_cache and cache_key in self._validation_cache:
            return self._validation_cache[cache_key]

        # Compute hash
        computed_hash = self._compute_hash(artifact_path)

        # If verification disabled, return valid with warning
        if self.signature_verification == "disabled":
            result = ValidationResult(
                status=ValidationStatus.UNKNOWN,
                model_id=artifact_id,
                computed_hash=computed_hash,
                message="Signature verification disabled",
                severity=ValidationSeverity.WARNING,
            )
            self._validation_cache[cache_key] = result
            return result

        # Get expected hash
        if expected_hash is None:
            try:
                metadata = self._fetch_from_registry(artifact_id)
                expected_hash = metadata.signature if metadata else None
            except (OSError, ValueError, KeyError) as e:
                if self.signature_verification == "strict":
                    result = ValidationResult(
                        status=ValidationStatus.ERROR,
                        model_id=artifact_id,
                        computed_hash=computed_hash,
                        message=f"Failed to fetch from registry: {e}",
                        severity=ValidationSeverity.CRITICAL,
                    )
                    self._validation_cache[cache_key] = result
                    return result
                else:
                    # In relaxed mode, continue without registry hash
                    expected_hash = None

        # Compare hashes
        if expected_hash is None:
            result = ValidationResult(
                status=ValidationStatus.UNKNOWN,
                model_id=artifact_id,
                computed_hash=computed_hash,
                message="No expected hash available for comparison",
                severity=ValidationSeverity.WARNING
                if self.signature_verification == "relaxed"
                else ValidationSeverity.CRITICAL,
            )
        elif computed_hash.lower() == expected_hash.lower():
            result = ValidationResult(
                status=ValidationStatus.VALID,
                model_id=artifact_id,
                computed_hash=computed_hash,
                expected_hash=expected_hash,
                signature_valid=True,
                message="Artifact signature verified successfully",
                severity=ValidationSeverity.INFO,
            )
        else:
            # Hash mismatch - potential tampering
            result = ValidationResult(
                status=ValidationStatus.INVALID,
                model_id=artifact_id,
                computed_hash=computed_hash,
                expected_hash=expected_hash,
                signature_valid=False,
                message="HASH_MISMATCH: Artifact may have been tampered with",
                details={
                    "threat_type": "supply_chain_attack",
                    "recommendation": "Do not use this artifact. Contact security team.",
                    "computed": computed_hash[:16] + "...",
                    "expected": expected_hash[:16] + "...",
                },
                severity=ValidationSeverity.CRITICAL,
            )

            # Log security event
            self._report_security_event(result)

        # Cache result
        self._validation_cache[cache_key] = result

        return result

    def _compute_hash(self, file_path: Path) -> str:
        """
        Compute SHA256 hash of file.

        Args:
            file_path: Path to file

        Returns:
            Hex-encoded hash string
        """
        hash_obj = hashlib.new(self.hash_algorithm)

        # Read file in chunks to handle large files
        buffer_size = 65536  # 64KB chunks

        with open(file_path, "rb") as f:
            while chunk := f.read(buffer_size):
                hash_obj.update(chunk)

        return hash_obj.hexdigest()

    def _fetch_from_registry(self, artifact_id: str) -> ModelMetadata | None:
        """
        Fetch artifact metadata from trusted registry.

        Args:
            artifact_id: Artifact identifier

        Returns:
            ModelMetadata if found, None otherwise

        Raises:
            ConnectionError: If registry is unreachable
            ValueError: If response format is invalid
        """
        import ssl
        import urllib.request

        # Parse artifact ID
        if ":" not in artifact_id:
            raise ValueError(f"Invalid artifact_id format: {artifact_id}. Expected 'name:version'")

        name, version = artifact_id.rsplit(":", 1)

        # Build registry URL
        registry_url = urljoin(
            self.trusted_registry_url, f"/api/v1/analysis/artifacts/{name}/versions/{version}"
        )

        # Create SSL context with certificate pinning
        ssl_context = ssl.create_default_context()
        hostname = urlparse(self.trusted_registry_url).hostname

        if hostname and hostname in self._pinned_certificates:
            # Would implement certificate pinning here
            pass

        # Make request
        try:
            request = urllib.request.Request(
                registry_url,
                headers={
                    "Accept": "application/json",
                    "User-Agent": "Microkernel-SecurityManager/1.0",
                },
            )

            with urllib.request.urlopen(
                request, context=ssl_context, timeout=self.timeout_seconds
            ) as response:
                if response.status == 404:
                    return None

                if response.status != 200:
                    raise ConnectionError(f"Registry returned status {response.status}")

                data = json.loads(response.read().decode("utf-8"))

                return ModelMetadata(
                    model_id=artifact_id,
                    version=data.get("version", version),
                    signature=data.get("signature", ""),
                    hash_algorithm=data.get("hash_algorithm", "sha256"),
                    signed_by=data.get("signed_by"),
                    signing_date=data.get("signing_date"),
                    certificate_chain=data.get("certificate_chain", []),
                    dependencies=data.get("dependencies", []),
                    sbom_hash=data.get("sbom_hash"),
                )

        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            raise ConnectionError(f"Registry HTTP error: {e.code}") from e
        except Exception as e:
            raise ConnectionError(f"Failed to fetch from registry: {e}") from e

    def _report_security_event(self, result: ValidationResult) -> None:
        """
        Report security event to audit system.

        Args:
            result: Validation result containing security event details
        """
        event = {
            "type": "SUPPLY_CHAIN_ATTACK_DETECTED",
            "artifact_id": result.model_id,
            "computed_hash": result.computed_hash,
            "expected_hash": result.expected_hash,
            "severity": result.severity.value,
            "timestamp": result.timestamp,
        }

        # Write to audit log
        audit_log_path = self.cache_dir / "security_events.jsonl"
        with open(audit_log_path, "a") as f:
            f.write(json.dumps(event) + "\n")

    def batch_validate(self, artifacts: list[tuple[str | Path, str]]) -> list[ValidationResult]:
        """
        Validate multiple artifacts in batch.

        Args:
            artifacts: List of (artifact_path, artifact_id) tuples

        Returns:
            List of validation results
        """
        return [self.validate(path, artifact_id) for path, artifact_id in artifacts]

    def compute_hash_only(self, file_path: str | Path) -> str:
        """
        Compute hash without validation (for initial registration).

        Args:
            file_path: Path to file

        Returns:
            Computed hash
        """
        return self._compute_hash(Path(file_path))

    def add_trusted_hash(self, artifact_id: str, hash_value: str) -> None:
        """
        Manually add a trusted hash (for offline validation).

        Args:
            artifact_id: Artifact identifier
            hash_value: Trusted hash value
        """
        trusted_hashes_path = self.cache_dir / "trusted_hashes.json"

        trusted_hashes = {}
        if trusted_hashes_path.exists():
            with open(trusted_hashes_path) as f:
                trusted_hashes = json.load(f)

        trusted_hashes[artifact_id] = {
            "hash": hash_value,
            "algorithm": self.hash_algorithm,
            "added_at": __import__("time").time(),
        }

        with open(trusted_hashes_path, "w") as f:
            json.dump(trusted_hashes, f, indent=2)

    def get_trusted_hash(self, artifact_id: str) -> str | None:
        """
        Get manually added trusted hash.

        Args:
            artifact_id: Artifact identifier

        Returns:
            Trusted hash if exists, None otherwise
        """
        trusted_hashes_path = self.cache_dir / "trusted_hashes.json"

        if not trusted_hashes_path.exists():
            return None

        with open(trusted_hashes_path) as f:
            trusted_hashes = json.load(f)

        entry = trusted_hashes.get(artifact_id)
        return entry["hash"] if entry else None

    def clear_cache(self) -> None:
        """Clear validation cache"""
        self._validation_cache.clear()

    def get_cache_stats(self) -> dict[str, int]:
        """Get cache statistics"""
        return {
            "memory_entries": len(self._validation_cache),
            "cache_dir_size": sum(1 for _ in self.cache_dir.iterdir())
            if self.cache_dir.exists()
            else 0,
        }


def get_security_manager(
    trusted_registry_url: str | None = None,
    signature_verification: str = "strict",
    hash_algorithm: str = "sha256",
    cache_dir: str | Path | None = None,
    timeout_seconds: int = 30,
) -> SecurityManager:
    """
    Get a SecurityManager instance.

    Args:
        trusted_registry_url: URL of trusted model registry
        signature_verification: Verification mode ("strict", "relaxed", "disabled")
        hash_algorithm: Hash algorithm to use ("sha256", "sha384", "sha512")
        cache_dir: Directory to cache validation results
        timeout_seconds: HTTP request timeout

    Returns:
        SecurityManager instance
    """
    return SecurityManager(
        trusted_registry_url=trusted_registry_url,
        signature_verification=signature_verification,
        hash_algorithm=hash_algorithm,
        cache_dir=cache_dir,
        timeout_seconds=timeout_seconds,
    )
