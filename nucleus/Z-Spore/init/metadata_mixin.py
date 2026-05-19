from __future__ import annotations

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-ST01-04_membrane_specification.md
Layer: L3
Summary: "MetadataLoaderMixin — extracted from BaseMembrane god class (decomposition step 2)"
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Metadata Mixin ≡ Module
# 内涵 ≝ {Metadata, Mixin}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, MetadataMixin)}
# 功能 ⊢ {Metadata_Mixin, Init_Metadata, Validate_Mixin}
# =============================================================================

# 🧱 B-OS Metadata Loader Mixin
# 目的: 提供从器官文件解析 YAML Frontmatter 元数据的能力。
# 从 BaseMembrane 提取以分离关注点。


import logging
import re
from typing import Any

_log = logging.getLogger(__name__)

# YAML frontmatter block: docstring-embedded or file-level ---...---
_FRONTMATTER_RE = re.compile(
    r'(?:"""|\'\'\')\s*\n---\s*\n(.*?)\n---',
    re.DOTALL,
)
_BARE_FRONTMATTER_RE = re.compile(
    r"^---\s*\n(.*?)\n---",
    re.DOTALL | re.MULTILINE,
)


class MetadataLoaderMixin:
    """YAML frontmatter metadata loading for B-OS organs.

    Organs embed metadata as a YAML block inside their module docstring:

        \"\"\"
        ---
        Type: Infrastructure
        Status: ACTIVE
        ...
        ---
        \"\"\"

    This mixin provides helpers to load and parse that metadata, enabling
    registry-aware introspection without coupling to the file-system at
    import time.

    Expects:
        - self.metadata_path (str) — path used as fallback when load_metadata
          is called without an explicit path argument.
    """

    def _load_metadata(self, path: str | None = None) -> dict[str, Any]:
        """Load organ metadata from the YAML frontmatter in *path*.

        Args:
            path: Absolute or relative path to the organ .py file.
                  Falls back to ``self.metadata_path`` when omitted.

        Returns:
            Parsed metadata dict, or an empty dict on any failure.
        """
        target = path or getattr(self, "metadata_path", "unknown")
        if target == "unknown":
            return {}
        try:
            with open(target, encoding="utf-8") as fh:
                content = fh.read()
            return self._parse_frontmatter(content)
        except (OSError, FileNotFoundError):
            return {}

    def _parse_frontmatter(self, content: str) -> dict[str, Any]:
        """Parse YAML frontmatter from *content*.

        Handles two layouts:
        1. Embedded inside a triple-quoted docstring (preferred B-OS style).
        2. Bare ``--- ... ---`` block at the top of the file.

        Args:
            content: Raw text content of an organ source file.

        Returns:
            Parsed dict, or an empty dict if no frontmatter is found or
            parsing fails.
        """
        raw: str | None = None

        m = _FRONTMATTER_RE.search(content)
        if m:
            raw = m.group(1)
        else:
            m = _BARE_FRONTMATTER_RE.search(content)
            if m:
                raw = m.group(1)

        if raw is None:
            return {}

        # Try PyYAML first (available in the B-OS environment)
        try:
            import yaml  # type: ignore[import-untyped]

            result = yaml.safe_load(raw)
            return result if isinstance(result, dict) else {}
        except Exception:  # noqa: BLE001 — yaml may not be installed; degrade gracefully
            pass

        # Fallback: naive key: value parser (no nesting / lists)
        result: dict[str, Any] = {}
        for line in raw.splitlines():
            if ":" in line and not line.strip().startswith("-"):
                key, _, value = line.partition(":")
                result[key.strip()] = value.strip().strip('"').strip("'")
        return result
