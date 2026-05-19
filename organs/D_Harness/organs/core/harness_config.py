from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Layer: L3
Authority: organs/D-Harness/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Harness Config ≡ Module
# 内涵 ≝ {Harness, Config}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, HarnessConfig)}
# 功能 ⊢ {Harness_Config, Init_Harness, Validate_Config}
# =============================================================================



import os
from pathlib import Path
from typing import Any

import yaml

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):
    BaseMembrane = object  # type: ignore[misc,assignment]


class HarnessConfig(BaseMembrane):
    """Harness controller configuration — loaded from YAML or constructed with defaults."""

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        super().__init__()
        self._data: dict[str, Any] = data or {}
        self._apply_env_overrides()

    @classmethod
    def load(cls, config_path: str | Path) -> HarnessConfig:
        """Load config from a YAML file; fall back to defaults on any error."""
        try:
            path = Path(config_path)
            with path.open("r", encoding="utf-8") as fh:
                data = yaml.safe_load(fh) or {}
            if isinstance(data.get("harness"), dict):
                data = data["harness"]
            return cls(data)
        except (yaml.YAMLError, ValueError, OSError):
            return cls()

    def get(self, key: str, default: object | None = None) -> object | None:
        """Dot-notation get: 'a.b.c' → data['a']['b']['c']."""
        parts = key.split(".")
        node: Any = self._data
        for part in parts:
            if not isinstance(node, dict):
                return default
            node = node.get(part, default)
        return node if node is not None else default

    def to_dict(self) -> dict[str, Any]:
        """返回配置数据的字典副本。"""
        return self._data.copy()

    def _apply_env_overrides(self) -> None:
        output_reshaper = self._data.setdefault("output_reshaper", {})
        llm_provider = os.environ.get("LLM_PROVIDER")
        token_threshold = os.environ.get("TOKEN_THRESHOLD")

        if llm_provider:
            output_reshaper["llm_provider"] = llm_provider
        if token_threshold:
            try:
                output_reshaper["token_threshold"] = int(token_threshold)
            except ValueError:
                pass
