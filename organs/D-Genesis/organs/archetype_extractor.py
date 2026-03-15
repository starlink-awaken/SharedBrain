"""
---
Type: Organ
Status: ACTIVE
Version: 2.0.0
Owner: '@Architect'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-16_archetype_library_axiom.md
Layer: L3
Constraint: "[!!] ARCHETYPE_EXTRACTION_AUTHENTIC"
Summary: 'ArchetypeExtractor — distils reusable Z-Spore gene archetypes from
  heterogeneous execution logic.  Implements ISynapseWorker (describe/accept/
  heartbeat) and exposes health_check() + operation metrics.'
Tags:
- archetype
- extractor
- genesis
- synapse
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Archetype Extractor ≡ Module
# 内涵 ≝ {Archetype, Extractor}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, ArchetypeExtractor)}
# 功能 ⊢ {Archetype_Extractor, Init_Archetype, Validate_Extractor}
# =============================================================================
import json
import logging
import os
import re
import time
from pathlib import Path
from typing import Any

_log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Security constants
# ---------------------------------------------------------------------------
# Only alphanumerics, underscores, and hyphens are allowed in archetype names.
# This prevents path-traversal attacks when constructing output file paths.
_SAFE_NAME_RE = re.compile(r"^[A-Za-z0-9_\-]{1,128}$")

# Allowed output directory (relative to BOS_ROOT / repo root)
_ARCHETYPE_CELLS_DIR = "nucleus/Z-Spore/archetypes/cells"

try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except ImportError:  # pragma: no cover
    BaseMembrane = object  # type: ignore[misc,assignment]


class ArchetypeExtractor(BaseMembrane if BaseMembrane is not object else object):
    """Archetype extraction engine — the self-abstraction and gene-sedimentation
    centre of SharedBrain.

    Responsibilities
    ----------------
    1. **Distil** shared logic patterns from heterogeneous code samples into a
       reusable Z-Spore gene archetype.
    2. **Commit** distilled archetypes to the physical store under
       ``nucleus/Z-Spore/archetypes/cells/``, with path-traversal prevention.
    3. **Generate fix patches** for broken components via the cognitive gateway.
    4. **Expose ISynapseWorker** contract: ``describe()``, ``accept()``,
       ``heartbeat()``.
    5. **Track operation metrics** and expose them via ``health_check()``.

    Example
    -------
    >>> extractor = ArchetypeExtractor()
    >>> code = extractor.distill_archetype(["def a(): pass"], "Pattern", gateway=gw)
    >>> extractor.commit_archetype(code, "my_pattern")
    True
    >>> extractor.health_check()
    {'status': 'ok', 'distillation_count': 1, 'commit_count': 1, 'error_count': 0, ...}
    """

    # ── Prompt axioms ────────────────────────────────────────────────────────

    DISTILLATION_AXIOM = """
    [DISTILLATION_AXIOM]
    As SharedBrain's chief geneticist, analyse the following heterogeneous code
    samples and distil a universal, abstract code archetype.

    Requirements:
    1. Extract common logic patterns.
    2. Names must comply with B-OS aesthetic standards.
    3. Output must be highly reusable and conform to L3 abstraction standards.

    Output MUST contain only Python code — no explanations.
    """

    FIX_AXIOM = """
    [FIX_AXIOM]
    As SharedBrain's immune-repair expert, analyse the Trace and source code
    and produce a precise Python code patch.

    Requirements:
    1. Resolve the root cause of the error.
    2. Maintain architectural aesthetic Rule-A.
    3. Output MUST be JSON: {"added_functions": [], "modified_functions": {"func_name": "new_code_body"}}
    """

    # ── BOS-URI and version ──────────────────────────────────────────────────
    BOS_URI = "bos://D-Genesis/organs/archetype_extractor"
    VERSION = "2.0.0"

    def __init__(self) -> None:
        if BaseMembrane is not object:
            super().__init__(  # type: ignore[call-arg]
                metadata_path="organs/D-Genesis/organs/archetype_extractor.py"
            )
        # Operation metrics counters
        self._metrics: dict[str, int] = {
            "distillation_count": 0,
            "commit_count": 0,
            "error_count": 0,
            "fix_patch_count": 0,
        }
        self._started_at: float = time.time()

    # ── ISynapseWorker contract ──────────────────────────────────────────────

    def describe(self) -> dict[str, Any]:
        """Return a machine-readable capability descriptor for this organ.

        Returns:
            Dict with ``name``, ``version``, ``capabilities``, and ``bos_uri``.
        """
        return {
            "name": "ArchetypeExtractor",
            "version": self.VERSION,
            "capabilities": [
                "distill_archetype",
                "commit_archetype",
                "generate_fix_patch",
                "health_check",
            ],
            "bos_uri": self.BOS_URI,
        }

    def accept(self, intent_particle: dict[str, Any]) -> dict[str, Any]:
        """Dispatch an intent particle to the appropriate handler.

        Supported intents
        -----------------
        ``distill``
            Expects ``sample_codes`` (list[str]) and ``component_name`` (str).
        ``commit``
            Expects ``archetype_code`` (str) and ``archetype_name`` (str).
        ``fix``
            Expects ``error_context`` (str) and ``source_code`` (str).
        ``health``
            No additional fields required.

        Args:
            intent_particle: Dict with at minimum an ``"intent"`` key.

        Returns:
            Result dict.  Always includes a ``"status"`` key.
        """
        intent = intent_particle.get("intent", "")

        if intent == "distill":
            try:
                result = self.distill_archetype(
                    sample_codes=intent_particle.get("sample_codes", []),
                    component_name=intent_particle.get("component_name", ""),
                    gateway=intent_particle.get("gateway"),
                )
                return {"status": "ok", "result": result}
            except (ValueError, TypeError) as exc:
                return {"status": "error", "message": str(exc)}

        if intent == "commit":
            try:
                ok = self.commit_archetype(
                    archetype_code=intent_particle.get("archetype_code", ""),
                    archetype_name=intent_particle.get("archetype_name", ""),
                )
                return {"status": "ok" if ok else "error", "committed": ok}
            except (ValueError, PermissionError) as exc:
                return {"status": "error", "message": str(exc)}

        if intent == "fix":
            patch = self.generate_fix_patch(
                error_context=intent_particle.get("error_context", ""),
                source_code=intent_particle.get("source_code", ""),
                gateway=intent_particle.get("gateway"),
            )
            return {"status": "ok", "patch": patch}

        if intent == "health":
            return self.health_check()

        return {"status": "error", "message": f"Unknown intent: '{intent}'"}

    def heartbeat(self) -> dict[str, Any]:
        """Return a liveness signal with current metrics.

        Returns:
            Dict with ``status``, ``ts`` (epoch float), ``uptime_s``,
            and ``metrics``.
        """
        return {
            "status": "alive",
            "ts": time.time(),
            "uptime_s": round(time.time() - self._started_at, 2),
            "metrics": dict(self._metrics),
        }

    # ── Observability ────────────────────────────────────────────────────────

    def health_check(self) -> dict[str, Any]:
        """Return the operational health of this organ.

        Returns:
            Dict with ``status`` (``"ok"`` or ``"degraded"``), operation
            counters, and ``archetype_cells_dir_writable`` boolean.
        """
        root = Path(os.environ.get("BOS_ROOT", "."))
        cells_dir = root / _ARCHETYPE_CELLS_DIR
        parent = cells_dir.parent
        dir_writable = os.access(str(parent), os.W_OK) if parent.exists() else True

        status = "ok" if self._metrics["error_count"] == 0 else "degraded"
        return {
            "status": status,
            "archetype_cells_dir": str(cells_dir),
            "archetype_cells_dir_writable": dir_writable,
            **self._metrics,
        }

    # ── Core domain logic ────────────────────────────────────────────────────

    def generate_fix_patch(
        self, error_context: str, source_code: str, gateway: Any = None
    ) -> dict[str, Any]:
        """Generate a code fix patch for a broken component.

        Uses the cognitive gateway (LLM immunologist prompt) to analyse the
        error trace and source code, returning a structured JSON patch.

        Args:
            error_context: Traceback or error description string.
            source_code:   Source code containing the defect.
            gateway:       Optional cognitive gateway.  Falls back to the
                           project gateway when ``None``.

        Returns:
            Patch dict on success, or ``{"status": "error", "message": ...}``
            on failure.
        """
        self._metrics["fix_patch_count"] += 1
        if not gateway:
            try:
                from nucleus.Z_Microkernel.gateways.cognitive_gateway import Gateway

                gateway = Gateway
            except ImportError:
                self._metrics["error_count"] += 1
                return {"status": "error", "message": "Gateway unavailable"}

        _log.info("🔧 [Genesis] Analysing fault and generating fix patch...")
        prompt = (
            f"{self.FIX_AXIOM}\n\nError Trace:\n{error_context}"
            f"\n\nSource Code:\n{source_code}"
        )

        response = gateway.call(prompt, iq_req=8.0, spec="immunologist")

        if response.get("status") == "success":
            try:
                return json.loads(response["content"])
            except (json.JSONDecodeError, KeyError, ValueError):
                self._metrics["error_count"] += 1
                return {"status": "error", "message": "Invalid patch format from LLM"}

        self._metrics["error_count"] += 1
        return {"status": "error", "message": response.get("message")}

    def distill_archetype(
        self, sample_codes: list[str], component_name: str, gateway: Any = None
    ) -> str:
        """Distil a reusable archetype from multiple heterogeneous code samples.

        Args:
            sample_codes:   List of raw code samples.  Must not be empty.
            component_name: Logical name for the component being distilled.
            gateway:        Optional cognitive gateway instance.

        Returns:
            Distilled archetype code string.

        Raises:
            ValueError: If ``sample_codes`` is empty.
        """
        if not sample_codes:
            raise ValueError(
                f"sample_codes cannot be empty for component '{component_name}'"
            )

        if not gateway:
            try:
                from nucleus.Z_Microkernel.gateways.cognitive_gateway import Gateway

                gateway = Gateway
            except ImportError:
                return "# [!] Gateway unavailable for distillation"

        _log.info("🧬 [Genesis] Executing gene distillation for '%s'...", component_name)
        samples_combined = "\n---\n".join(sample_codes)
        prompt = (
            f"{self.DISTILLATION_AXIOM}\n\nComponent: {component_name}"
            f"\nSamples:\n{samples_combined}"
        )

        seeds = ["nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-16_archetype_library_axiom.md"]
        response = gateway.call(prompt, iq_req=9.0, spec="geneticist", seed_node_ids=seeds)

        if response.get("status") == "success":
            self._metrics["distillation_count"] += 1
            return response["content"]

        self._metrics["error_count"] += 1
        return f"# [!] Distillation failed: {response.get('message')}"

    def commit_archetype(self, archetype_code: str, archetype_name: str) -> bool:
        """Commit a distilled archetype to the Z-Spore physical store.

        Security
        --------
        ``archetype_name`` is strictly validated against
        ``[A-Za-z0-9_-]{1,128}`` to prevent path-traversal attacks.  The
        resolved output path is also checked to confirm it sits inside the
        allowed ``nucleus/Z-Spore/archetypes/cells/`` directory.

        Args:
            archetype_code: Archetype source code text.
            archetype_name: Logical name (filename stem).  Must match
                            ``[A-Za-z0-9_-]{1,128}``.

        Returns:
            ``True`` if the archetype was written successfully, ``False``
            otherwise.

        Raises:
            ValueError:      If ``archetype_name`` contains unsafe characters.
            PermissionError: If the resolved path escapes the allowed directory.
        """
        # ── Input validation (security gate) ─────────────────────────────────
        if not archetype_name or not _SAFE_NAME_RE.match(archetype_name):
            raise ValueError(
                f"archetype_name '{archetype_name}' contains unsafe characters. "
                "Only [A-Za-z0-9_-] are allowed."
            )

        root = Path(os.environ.get("BOS_ROOT", ".")).resolve()
        allowed_dir = (root / _ARCHETYPE_CELLS_DIR).resolve()
        filename = f"law_{archetype_name.lower()}.py"
        target_path = (allowed_dir / filename).resolve()

        # ── Path-traversal prevention ─────────────────────────────────────────
        if not str(target_path).startswith(str(allowed_dir)):
            raise PermissionError(
                f"Resolved target path '{target_path}' escapes the allowed "
                f"archetypes directory '{allowed_dir}'."
            )

        try:
            target_path.parent.mkdir(parents=True, exist_ok=True)
            target_path.write_text(archetype_code, encoding="utf-8")
            _log.info("✅ [Genesis] New gene archetype committed: %s", target_path)
            self._metrics["commit_count"] += 1
            return True
        except OSError as exc:
            _log.error("❌ [Genesis] Archetype commit failed: %s", exc, exc_info=True)
            self._metrics["error_count"] += 1
            return False

    def validate_internal_state(self) -> bool:
        """Validate the internal state of this extractor.

        Returns:
            ``True`` if the organ is healthy (no errors recorded).
        """
        return self._metrics["error_count"] == 0
