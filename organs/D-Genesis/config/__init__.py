# ---
# domain: D-Genesis
# layer: organ
# status: active
# ---
"""
D-Genesis Configuration Module

Contains feature flags and system configuration for B-OS.
"""

from .feature_flags import FeatureFlags, require_flag

__all__ = ["FeatureFlags", "require_flag"]
