"""
---
Type: Plugin
Status: ACTIVE
Version: 0.0.1
Owner: '@Forge'
Layer: L3
Domain: D-Execution
Summary: 'Formatter plugin — text transformations (upper, lower, title, slug, etc.)'
Tags: [plugin, example, text, formatter]
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
from __future__ import annotations

import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))

from organs.D_Execution.organs.plugin_base import BosPlugin


class FormatterPlugin(BosPlugin):
    """Text formatting transformations."""

    plugin_id = "formatter"
    plugin_version = "0.0.1"
    plugin_tags = ["text", "example", "formatter", "utility"]
    plugin_author = "Forge"
    plugin_description = "Apply text transformations: upper, lower, title, slug, truncate."

    def uppercase(self, text: str) -> str:
        return text.upper()

    def lowercase(self, text: str) -> str:
        return text.lower()

    def titlecase(self, text: str) -> str:
        return text.title()

    def slug(self, text: str) -> str:
        """Convert to URL-friendly slug."""
        text = text.lower().strip()
        text = re.sub(r"[^\w\s-]", "", text)
        return re.sub(r"[\s_-]+", "-", text).strip("-")

    def truncate(self, text: str, max_len: int = 100, suffix: str = "...") -> str:
        if len(text) <= max_len:
            return text
        return text[: max_len - len(suffix)] + suffix

    def format(self, text: str, mode: str = "lower") -> str:
        dispatch = {
            "upper": self.uppercase,
            "lower": self.lowercase,
            "title": self.titlecase,
            "slug": self.slug,
        }
        fn = dispatch.get(mode)
        if fn is None:
            raise ValueError(f"Unknown format mode: {mode!r}")
        return fn(text)

    def health_check(self) -> dict:
        base = super().health_check()
        base["modes"] = ["upper", "lower", "title", "slug", "truncate"]
        return base
