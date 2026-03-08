"""
---
Type: Plugin
Status: ACTIVE
Version: 0.0.1
Owner: '@Forge'
Layer: L3
Domain: D-Execution
Summary: 'Validator plugin — reusable input validation rules'
Tags: [plugin, example, validation, rules]
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
from __future__ import annotations

import os
import re
import sys
from typing import Any

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))

from organs.D_Execution.organs.plugin_base import BosPlugin


class ValidatorPlugin(BosPlugin):
    """Reusable input validation rules."""

    plugin_id = "validator"
    plugin_version = "0.0.1"
    plugin_tags = ["validation", "example", "rules", "utility"]
    plugin_author = "Forge"
    plugin_description = "Input validation: email, URL, range, non-empty, regex."

    _EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
    _URL_RE = re.compile(r"^https?://[^\s/$.?#].[^\s]*$", re.IGNORECASE)

    def is_email(self, value: str) -> bool:
        return bool(self._EMAIL_RE.match(value))

    def is_url(self, value: str) -> bool:
        return bool(self._URL_RE.match(value))

    def is_non_empty(self, value: Any) -> bool:
        if isinstance(value, str):
            return len(value.strip()) > 0
        return value is not None

    def in_range(self, value: float, min_val: float, max_val: float) -> bool:
        return min_val <= value <= max_val

    def matches_regex(self, value: str, pattern: str) -> bool:
        return bool(re.match(pattern, value))

    def min_length(self, value: str, min_len: int) -> bool:
        return len(value) >= min_len

    def max_length(self, value: str, max_len: int) -> bool:
        return len(value) <= max_len

    def validate(self, value: Any, rule: str, **kwargs: Any) -> bool:
        """Apply a named rule to value."""
        dispatch = {
            "email": lambda v: self.is_email(v),
            "url": lambda v: self.is_url(v),
            "non_empty": lambda v: self.is_non_empty(v),
            "in_range": lambda v: self.in_range(v, kwargs["min"], kwargs["max"]),
            "regex": lambda v: self.matches_regex(v, kwargs["pattern"]),
        }
        fn = dispatch.get(rule)
        if fn is None:
            raise ValueError(f"Unknown validation rule: {rule!r}")
        return fn(value)

    def health_check(self) -> dict:
        base = super().health_check()
        base["rules"] = ["email", "url", "non_empty", "in_range", "regex", "min_length", "max_length"]
        return base
