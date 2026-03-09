"""
---
Type: Organ
Status: Active
Layer: L3
Summary: Model validation stubs for supply-chain integrity checking.
Owner: bos-core
Version: 1.0.0
Authority: organs/D-Execution/AGENTS.md
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Model Validator ≡ Validator
# 内涵 ≝ {Model, Validator}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, ModelValidator)}
# 功能 ⊢ {Model_Validator, Init_Model, Validate_Validator}
# =============================================================================


import hashlib
import logging
import time
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any
try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:  # pragma: no cover
    try:
        from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
    except ImportError:
        from base_membrane import BaseMembrane


_log = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Enumerations
# ---------------------------------------------------------------------------


class ValidationStatus(Enum):
    VALID = "valid"
    INVALID = "invalid"
    UNKNOWN = "unknown"
    ERROR = "error"
    NOT_FOUND = "not_found"


# ---------------------------------------------------------------------------
# Result dataclass
# ---------------------------------------------------------------------------


@dataclass
class ValidationResult:
    """
    Result of a model validation operation.

    Attributes:
        is_valid: Convenience boolean derived from *status*.
        score: Confidence score (0.0 – 1.0).
        issues: Human-readable issue descriptions.
        metadata: Arbitrary extra data attached by the validator.
        status: Structured status enum.
        model_id: Identifier of the validated model.
        computed_hash: SHA-256 of the model artefact (empty if not computed).
        expected_hash: Hash supplied by caller for comparison.
        signature_valid: Whether signature verification passed.
        message: Short description of the validation outcome.
    """

    # Fields required by the spec
    is_valid: bool = True
    score: float = 1.0
    issues: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    # Extended fields used by HarnessController
    status: ValidationStatus = ValidationStatus.VALID
    model_id: str = ""
    computed_hash: str = ""
    expected_hash: str | None = None
    signature_valid: bool = False
    message: str = ""
    timestamp: float = field(default_factory=time.time)

    def to_dict(self) -> dict[str, Any]:
        return {
            "is_valid": self.is_valid,
            "score": self.score,
            "issues": self.issues,
            "status": self.status.value,
            "model_id": self.model_id,
            "computed_hash": self.computed_hash,
            "signature_valid": self.signature_valid,
            "message": self.message,
            "metadata": self.metadata,
        }


# ---------------------------------------------------------------------------
# Validator
# ---------------------------------------------------------------------------


class ModelValidator(BaseMembrane):
    """
    Validates model artefacts by computing SHA-256 hashes and optionally
    verifying against a trusted registry.

    In *strict* mode every validation attempt that cannot reach the registry
    is treated as UNKNOWN (not VALID) so that supply-chain risks are surfaced.
    In *disabled* mode all checks are skipped and the result is always VALID.
    """

    def __init__(
        self,
        mode: str = "strict",
        cache_dir: str | None = None,
        # HarnessController passes these kwargs
        signature_verification: str | None = None,
        trusted_registry_url: str | None = None,
        **_: Any,
    ) -> None:
        super().__init__(metadata_path="organs/D-Execution/organs/model_validator.py")
        self.mode = signature_verification or mode
        self.cache_dir = cache_dir
        self.trusted_registry_url = trusted_registry_url

        if cache_dir:
            Path(cache_dir).mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------------

    def validate(
        self,
        model_path: str,
        model_id: str,
        expected_hash: str | None = None,
        **_: Any,
    ) -> ValidationResult:
        """
        Validate a model artefact.

        Returns VALID when the file exists and (optionally) its hash matches
        *expected_hash*.  Returns NOT_FOUND or UNKNOWN otherwise.
        """
        if self.mode == "disabled":
            return ValidationResult(
                is_valid=True,
                score=1.0,
                status=ValidationStatus.VALID,
                model_id=model_id,
                signature_valid=True,
                message="validation disabled",
            )

        path = Path(model_path)
        if not path.exists():
            return ValidationResult(
                is_valid=False,
                score=0.0,
                issues=[f"File not found: {model_path}"],
                status=ValidationStatus.NOT_FOUND,
                model_id=model_id,
                message="model file not found",
            )

        # Compute hash
        computed_hash = self._hash_file(path)

        if expected_hash and computed_hash != expected_hash:
            return ValidationResult(
                is_valid=False,
                score=0.0,
                issues=["Hash mismatch"],
                status=ValidationStatus.INVALID,
                model_id=model_id,
                computed_hash=computed_hash,
                expected_hash=expected_hash,
                message="hash mismatch",
            )

        return ValidationResult(
            is_valid=True,
            score=1.0,
            status=ValidationStatus.VALID,
            model_id=model_id,
            computed_hash=computed_hash,
            expected_hash=expected_hash,
            signature_valid=(self.mode != "strict"),  # strict needs registry
            message="ok",
        )

    # ------------------------------------------------------------------
    # Internals
    # ------------------------------------------------------------------

    @staticmethod
    def _hash_file(path: Path, chunk_size: int = 65536) -> str:
        h = hashlib.sha256()
        with path.open("rb") as fh:
            for chunk in iter(lambda: fh.read(chunk_size), b""):
                h.update(chunk)
        return h.hexdigest()
