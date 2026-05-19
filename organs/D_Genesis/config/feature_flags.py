from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Feature Flags ≡ Module
# 内涵 ≝ {Feature, Flags}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, FeatureFlags)}
# 功能 ⊢ {Feature_Flags, Init_Feature, Validate_Flags}
# =============================================================================

# ---
# domain: D-Genesis
# layer: organ
# status: active
# ---
"""
Feature Flags System for B-OS

Centralized feature flag registry with visible degradation.
Controls rollout of experimental or risky features.

Type: Module
Layer: L3
Domain: D-Genesis
Maturity: 99
Author: @Builder
"""


import os
from typing import ClassVar


class FeatureFlags:
    """
    Centralized feature flag registry with visible degradation.

    Flags are controlled via environment variables: BOS_FLAG_{FLAG_NAME}=1

    Why: Makes degradation explicit and controllable when removing
    technical debt (e.g., no_strict_optional, experimental PQC).
    """

    # Flag definitions - add new flags here
    # Format: FLAG_NAME = "flag_name" (environment variable: BOS_FLAG_FLAG_NAME)

    # Phase 0b: Quantum Crypto Migration
    EXPERIMENTAL_PQC: ClassVar[str] = "experimental_pqc"
    """Enable real pycryptodome PQC implementation (vs simulation)"""

    # Phase 1: Type Safety Migration
    STRICT_TYPE_CHECKS: ClassVar[str] = "strict_type_checks"
    """Enable strict mypy checks without no_strict_optional"""

    # Phase 0a: AES Migration
    AES_GCM_MIGRATION: ClassVar[str] = "aes_gcm_migration"
    """Enable AES-GCM cipher (vs legacy XOR cipher)"""

    # Additional flags can be added here as needed

    _cache: dict[str, bool] = {}

    @classmethod
    def is_enabled(cls, flag: str) -> bool:
        """
        Check if a feature flag is enabled.

        Args:
            flag: The flag name (e.g., "experimental_pqc")

        Returns:
            True if enabled (BOS_FLAG_{FLAG}=1), False otherwise
        """
        if flag not in cls._cache:
            env_var = f"BOS_FLAG_{flag.upper()}"
            cls._cache[flag] = os.environ.get(env_var) == "1"

        return cls._cache[flag]

    @classmethod
    def set_enabled(cls, flag: str, enabled: bool) -> None:
        """
        Set a feature flag value (for testing).

        Args:
            flag: The flag name
            enabled: Whether to enable the flag
        """
        cls._cache[flag] = enabled

    @classmethod
    def clear_cache(cls) -> None:
        """Clear the flag cache (for testing)."""
        cls._cache.clear()

    @classmethod
    def all_flags(cls) -> dict[str, str]:
        """
        Get all defined flags with their descriptions.

        Returns:
            Dictionary mapping flag names to descriptions
        """
        return {
            cls.EXPERIMENTAL_PQC: "Enable real pycryptodome PQC implementation",
            cls.STRICT_TYPE_CHECKS: "Enable strict mypy checks",
            cls.AES_GCM_MIGRATION: "Enable AES-GCM cipher",
        }

    @classmethod
    def get_status(cls) -> dict[str, bool]:
        """
        Get current status of all defined flags.

        Returns:
            Dictionary mapping flag names to enabled/disabled status
        """
        flags = {
            cls.EXPERIMENTAL_PQC,
            cls.STRICT_TYPE_CHECKS,
            cls.AES_GCM_MIGRATION,
        }
        return {flag: cls.is_enabled(flag) for flag in flags}


def require_flag(flag: str) -> bool:
    """
    Decorator/factory to require a feature flag for a function.

    Usage:
        @require_flag(FeatureFlags.EXPERIMENTAL_PQC)
        def my_function():
            # Only runs if flag is enabled
            pass

    Args:
        flag: The flag name to check

    Returns:
        True if function should run, False otherwise (raises RuntimeError)
    """
    if not FeatureFlags.is_enabled(flag):
        raise RuntimeError(
            f"Feature flag '{flag}' is not enabled. "
            f"Set BOS_FLAG_{flag.upper()}=1 to enable."
        )
    return True


# Convenience exports
__all__ = [
    "FeatureFlags",
    "require_flag",
]
