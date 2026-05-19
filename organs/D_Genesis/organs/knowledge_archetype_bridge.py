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
# Knowledge Archetype Bridge ≡ Module
# 内涵 ≝ {Knowledge, Archetype, Bridge}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, KnowledgeArchetypeBridge)}
# 功能 ⊢ {Knowledge_Archetype, Archetype_Bridge, Bridge_Init}
# =============================================================================

# ---
# domain: D-Genesis
# layer: organ
# status: active
# ---

import importlib
import json
import logging
import re
from typing import Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

logger = logging.getLogger(__name__)

_SANITIZE_RE = re.compile(r"[^A-Za-z0-9_]")


def _knowledge_distiller_mod() -> object | None:
    """Lazy-load D-Excretion KnowledgeDistiller to comply with cross-organ import rules."""
    try:
        return importlib.import_module("organs.D_Excretion.organs.knowledge_distiller")
    except (ImportError, ModuleNotFoundError, AttributeError, OSError) as exc:
        logger.debug("KnowledgeDistiller unavailable: %s", exc)
        return None


class KnowledgeArchetypeBridge(BaseMembrane):
    """Bridge between KnowledgeDistiller (D-Excretion) and ArchetypeExtractor (D-Genesis).

    Recalls stored patterns from D-Excretion, transforms them into Python code
    templates, and feeds them to ArchetypeExtractor for distillation and commitment
    to Z-Spore archetypes.
    """

    def __init__(self) -> None:
        super().__init__(
            metadata_path="organs/D-Genesis/organs/knowledge_archetype_bridge.py",
        )
        self._extractor: Any = None
        self._distiller: Any = None

    # ------------------------------------------------------------------
    # Lazy accessors
    # ------------------------------------------------------------------

    def _get_distiller(self) -> object:
        """Lazily instantiate KnowledgeDistiller via importlib."""
        if self._distiller is None:
            mod = _knowledge_distiller_mod()
            if mod is None or not hasattr(mod, "KnowledgeDistiller"):
                raise RuntimeError("KnowledgeDistiller unavailable")
            self._distiller = mod.KnowledgeDistiller()
        return self._distiller

    def _get_extractor(self) -> object:
        """Lazily instantiate ArchetypeExtractor (same organ — direct import)."""
        if self._extractor is None:
            try:
                from organs.D_Genesis.organs.archetype_extractor import ArchetypeExtractor
            except (ImportError, ModuleNotFoundError, AttributeError) as exc:
                logger.debug("ArchetypeExtractor unavailable: %s", exc)
                raise RuntimeError("ArchetypeExtractor unavailable") from exc

            self._extractor = ArchetypeExtractor()
        return self._extractor

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def distill_from_knowledge(
        self,
        pattern_key: str,
        component_name: str,
        min_confidence: float = 0.6,
    ) -> dict:
        """Recall patterns from D-Excretion, distil an archetype, and commit it.

        Args:
            pattern_key:    Key passed to ``KnowledgeDistiller.recall_patterns``.
            component_name: Logical name forwarded to ``ArchetypeExtractor``.
            min_confidence: Minimum confidence threshold; patterns below this
                            value are discarded.

        Returns:
            Dict with ``status``, ``archetype_name``, ``patterns_used``, and
            ``committed`` keys.
        """
        try:
            distiller = self._get_distiller()
        except Exception:  # noqa: BLE001
            logger.exception("Failed to import KnowledgeDistiller from D-Excretion")
            return {
                "status": "error",
                "archetype_name": component_name,
                "patterns_used": 0,
                "committed": False,
            }

        patterns = distiller.recall_patterns(pattern_key)

        filtered = [
            p for p in patterns if p.get("metadata", {}).get("confidence", 0.0) >= min_confidence
        ]

        if not filtered:
            logger.info(
                "No patterns above confidence %.2f for key '%s' — skipping",
                min_confidence,
                pattern_key,
            )
            return {
                "status": "skipped",
                "archetype_name": component_name,
                "patterns_used": 0,
                "committed": False,
            }

        code_samples = self._patterns_to_code_samples(filtered)

        try:
            extractor = self._get_extractor()
        except Exception:  # noqa: BLE001
            logger.exception("Failed to import ArchetypeExtractor from D-Genesis")
            return {
                "status": "error",
                "archetype_name": component_name,
                "patterns_used": len(filtered),
                "committed": False,
            }
        try:
            archetype_code = extractor.distill_archetype(
                sample_codes=code_samples,
                component_name=component_name,
            )
        except Exception:  # noqa: BLE001
            logger.exception("ArchetypeExtractor.distill_archetype failed")
            return {
                "status": "error",
                "archetype_name": component_name,
                "patterns_used": len(filtered),
                "committed": False,
            }

        if archetype_code.startswith("# [!]"):
            logger.warning("Distillation returned error stub: %s", archetype_code)
            return {
                "status": "error",
                "archetype_name": component_name,
                "patterns_used": len(filtered),
                "committed": False,
            }

        committed = extractor.commit_archetype(archetype_code, component_name)
        logger.info(
            "Distillation complete for '%s' — %d patterns, committed=%s",
            component_name,
            len(filtered),
            committed,
        )

        return {
            "status": "success",
            "archetype_name": component_name,
            "patterns_used": len(filtered),
            "committed": committed,
        }

    def batch_distill(
        self,
        pattern_keys: list[str],
        min_confidence: float = 0.6,
    ) -> list[dict]:
        """Run :meth:`distill_from_knowledge` for each pattern key.

        Args:
            pattern_keys:   List of pattern key strings.
            min_confidence: Forwarded to each distillation call.

        Returns:
            List of result dicts, one per pattern key.
        """
        results: list[dict] = []
        for key in pattern_keys:
            component_name = _SANITIZE_RE.sub("_", key)
            result = self.distill_from_knowledge(key, component_name, min_confidence)
            results.append(result)
        return results

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _patterns_to_code_samples(patterns: list[dict]) -> list[str]:
        """Convert pattern dicts into minimal Python code strings.

        Each pattern dict is expected to have at least ``pattern_key``,
        ``data``, and optionally ``metadata`` with ``confidence``.
        """
        samples: list[str] = []
        for pat in patterns:
            key = pat.get("pattern_key", "unknown")
            data = pat.get("data", {})
            confidence = pat.get("metadata", {}).get("confidence", 0.0)
            count = pat.get("metadata", {}).get("count", 1)
            sanitized = _SANITIZE_RE.sub("_", key).upper()

            snippet = (
                f"# Pattern: {key}\n"
                f"# Frequency: {count}, Confidence: {confidence}\n"
                f"PATTERN_{sanitized} = {json.dumps(data)}\n"
                f"\n"
                f"\n"
                f"def apply_{sanitized.lower()}(context: dict) -> dict:\n"
                f'    """Apply pattern {key} to the given context."""\n'
                f'    return {{**context, "pattern": PATTERN_{sanitized}}}\n'
            )
            samples.append(snippet)
        return samples
