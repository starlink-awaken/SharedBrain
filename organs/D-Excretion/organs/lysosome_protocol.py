"""
---
Type: Organ
Status: Active
Layer: D-Excretion
Owner: '@Prime'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Constraint: '[!!] REALIZED_SUBSTANCE'
Summary: LysosomeProtocol — data digestion, toxin neutralization, capacity reclaim
Tags:
- lysosome
- digest
- excretion
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Lysosome Protocol ≡ Module
# 内涵 ≝ {Lysosome, Protocol}
# 外延 ≝ {e | e ∈ D-Excretion ∧ implements(e, LysosomeProtocol)}
# 功能 ⊢ {Lysosome_Protocol, Init_Lysosome, Validate_Protocol}
# =============================================================================

import hashlib
import json
import logging
import sys
import uuid
from pathlib import Path
from typing import Any

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ModuleNotFoundError, ImportError):
    class BaseMembrane:  # type: ignore[no-redef]
        """Minimal stub used when the nucleus is not present."""
        def __init__(self, metadata_path: str = "unknown"):
            self.metadata_path = metadata_path
            self.organ_name = metadata_path.split("/")[-1].replace(".py", "")

        def __init__(self, metadata_path: str = "unknown"):
            self.metadata_path = metadata_path
            self.organ_name = metadata_path.split("/")[-1].replace(".py", "")
            self.organ_id = str(uuid.uuid4())
            self.status = "INITIALIZING"
            self.energy_consumed = 0.0
            self._security_gateway = None

        def initialize(self) -> None:
            self.status = "ACTIVE"

        def shutdown(self) -> None:
            self.status = "SHUTDOWN"

        def call(self, action: str, params=None):
            return {"status": "ok", "action": action}



_log = logging.getLogger(__name__)

# Patterns that are considered "toxic" / harmful — keys that should be
# stripped or masked during neutralization.
_TOXIC_KEYS: frozenset[str] = frozenset(
    {
        "password", "passwd", "secret", "token", "api_key", "apikey",
        "private_key", "credit_card", "ssn", "cvv", "auth",
    }
)

_CAPACITY_REGISTRY: dict[str, int] = {}  # in-process registry for tests


class LysosomeProtocol(BaseMembrane):
    """B-OS溶酶体协议：数据消化、毒素中和与容量回收。

    Mirrors the biological lysosome — breaks down macromolecules, neutralises
    harmful agents, and signals freed capacity back to the system.
    """

    def __init__(self, capacity_registry: dict[str, int] | None = None) -> None:
        super().__init__(metadata_path="organs/D-Excretion/organs/lysosome_protocol.py")
        self._registry = capacity_registry if capacity_registry is not None else _CAPACITY_REGISTRY

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def digest(self, data: bytes | str, encoding: str = "utf-8") -> dict:
        """Break *data* down into structural components.

        Returns::

            {
                "size_bytes": int,
                "chunks": int,          # 64-byte chunk count (≥1)
                "hash": str,            # SHA-256 hex digest
                "schema": dict,         # inferred type / structure hints
            }
        """
        if isinstance(data, str):
            raw: bytes = data.encode(encoding)
        else:
            raw = bytes(data)

        size = len(raw)
        chunk_size = 64
        chunks = max(1, (size + chunk_size - 1) // chunk_size)
        digest_hex = hashlib.sha256(raw).hexdigest()

        # Best-effort schema inference
        schema: dict[str, Any] = {"type": "binary", "encoding": encoding}
        try:
            text = raw.decode(encoding)
            parsed = json.loads(text)
            schema = {
                "type": "json",
                "root_type": type(parsed).__name__,
                "keys": list(parsed.keys()) if isinstance(parsed, dict) else None,
                "length": len(parsed) if isinstance(parsed, (list, dict)) else None,
            }
        except (UnicodeDecodeError, ValueError):
            try:
                raw.decode(encoding)
                schema = {"type": "text", "encoding": encoding, "lines": raw.count(b"\n") + 1}
            except UnicodeDecodeError:
                pass  # remains binary

        return {
            "size_bytes": size,
            "chunks": chunks,
            "hash": digest_hex,
            "schema": schema,
        }

    def neutralize(self, toxins: list[dict]) -> list[dict]:
        """Filter and clean potentially harmful data patterns.

        Each item in *toxins* is a dict.  Any value whose key matches a
        known toxic key pattern is replaced with ``"[REDACTED]"``.

        Returns the cleaned list (new dicts, originals unchanged).
        """
        cleaned: list[dict] = []
        for item in toxins:
            if not isinstance(item, dict):
                cleaned.append(item)
                continue
            safe: dict = {}
            for k, v in item.items():
                if k.lower() in _TOXIC_KEYS:
                    safe[k] = "[REDACTED]"
                    _log.debug("Neutralized toxic key: %r", k)
                else:
                    safe[k] = v
            cleaned.append(safe)
        return cleaned

    def reclaim_capacity(self, released_bytes: int) -> dict:
        """Signal that *released_bytes* bytes of capacity have been freed.

        Updates the in-process capacity registry and returns a summary::

            {
                "released_bytes": int,
                "total_reclaimed": int,
                "status": "ok" | "error",
            }
        """
        if released_bytes < 0:
            return {
                "released_bytes": released_bytes,
                "total_reclaimed": self._registry.get("total", 0),
                "status": "error",
            }
        self._registry["total"] = self._registry.get("total", 0) + released_bytes
        _log.info("Reclaimed %d bytes (total=%d)", released_bytes, self._registry["total"])
        return {
            "released_bytes": released_bytes,
            "total_reclaimed": self._registry["total"],
            "status": "ok",
        }
