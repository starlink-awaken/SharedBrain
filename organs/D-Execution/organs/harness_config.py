"""
---
Type: Organ
Status: Active
Layer: L3
Summary: Harness configuration loader with dot-path access and 12-Factor compliance.
Owner: bos-core
Version: 1.0.0
Authority: nucleus/Z-Spore/dna/organ-contract-v1.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Harness Config ≡ Module
# 内涵 ≝ {Harness, Config}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, HarnessConfig)}
# 功能 ⊢ {Harness_Config, Init_Harness, Validate_Config}
# =============================================================================


from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

_log = logging.getLogger(__name__)


class HarnessConfig:
    """
    Harness configuration with dot-path ``get()`` access and YAML/JSON file loading.

    Default attribute values are populated on construction; the ``get(key, default)``
    method supports dotted-path lookup across the nested config dict.
    """

    # Convenience class-level defaults (read by harness_controller directly)
    version: str = "2.0.0"
    max_output_tokens: int = 2000
    snapshot_dir: str = "/tmp/bos_snapshots"
    enable_metrics: bool = True
    enable_logging: bool = True
    llm_provider: str = "openai"
    llm_model: str = "gpt-4"
    signature_verification: str = "strict"

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        self._data: dict[str, Any] = data or {
            "version": "2.0.0",
            "output_reshaper": {
                "token_threshold": 2000,
                "llm_provider": "ollama",
                "max_retries": 3,
                "timeout_seconds": 30,
            },
            "snapshot_manager": {
                "storage": {
                    "local_path": "/tmp/harness/snapshots",
                    "preferred_backend": "auto",
                },
                "auto_snapshot": False,
                "compression_enabled": True,
            },
            "ollama_base_url": "http://localhost:11434",
            "max_output_tokens": 2000,
            "enable_metrics": True,
            "enable_logging": True,
            "llm_provider": "openai",
            "llm_model": "gpt-4",
            "signature_verification": "strict",
        }

    # ------------------------------------------------------------------
    # Factory
    # ------------------------------------------------------------------

    @classmethod
    def load(cls, config_path: str) -> HarnessConfig:
        """Load config from a JSON or YAML file; fall back to defaults if not found."""
        if not config_path:
            return cls()

        path = Path(config_path)
        if not path.exists():
            _log.debug("Config file not found at %s, using defaults", config_path)
            return cls()

        try:
            text = path.read_text(encoding="utf-8")
            if path.suffix in (".yaml", ".yml"):
                try:
                    import yaml  # type: ignore

                    data = yaml.safe_load(text) or {}
                except ImportError:
                    _log.warning("PyYAML not installed; parsing YAML as JSON fallback")
                    data = {}
            else:
                data = json.loads(text)
            return cls(data=data)
        except Exception as exc:  # noqa: BLE001
            _log.warning("Failed to load config from %s: %s — using defaults", config_path, exc)
            return cls()

    # ------------------------------------------------------------------
    # Access helpers
    # ------------------------------------------------------------------

    def get(self, key: str, default: Any = None) -> Any:
        """
        Retrieve a value by dotted-path key.

        Example::

            config.get("snapshot_manager.storage.local_path", "/tmp")
        """
        parts = key.split(".")
        node: Any = self._data
        for part in parts:
            if not isinstance(node, dict):
                return default
            node = node.get(part)
            if node is None:
                return default
        return node if node is not None else default

    def to_dict(self) -> dict[str, Any]:
        """Return a copy of the underlying config dict."""
        return dict(self._data)

    def __repr__(self) -> str:  # pragma: no cover
        return f"HarnessConfig(version={self.get('version', '?')!r})"
