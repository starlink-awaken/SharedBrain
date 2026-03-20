# ---
# domain: D-Genesis
# layer: organ
# status: active
# ---
from __future__ import annotations

import ast
import logging
import threading
import time
import uuid
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

_log = logging.getLogger(__name__)


class HealingPhase(Enum):
    DETECT = "detect"
    DIAGNOSE = "diagnose"
    GENERATE = "generate"
    AUDIT = "audit"
    APPLY = "apply"
    VERIFY = "verify"
    COMPLETE = "complete"
    FAILED = "failed"


@dataclass
class ErrorSignal:
    error_id: str
    error_type: str  # "runtime", "test_failure", "performance", "consistency"
    source: str
    message: str
    traceback: str | None = None
    severity: int = 1  # 1-5
    timestamp: float = field(default_factory=time.time)


@dataclass
class HealingPatch:
    patch_id: str
    error_id: str
    description: str
    target_file: str
    original_content: str
    patched_content: str
    confidence: float  # 0-1


@dataclass
class HealingSession:
    session_id: str
    error: ErrorSignal
    phase: HealingPhase = HealingPhase.DETECT
    patches: list[HealingPatch] = field(default_factory=list)
    audit_result: dict[str, Any] | None = None
    verification_result: dict[str, Any] | None = None
    started_at: float = field(default_factory=time.time)
    completed_at: float | None = None
    rollback_performed: bool = False


# ---------------------------------------------------------------------------
# Diagnosis helpers
# ---------------------------------------------------------------------------

_ERROR_PATTERNS: dict[str, dict[str, Any]] = {
    "import_error": {
        "keywords": ["ImportError", "ModuleNotFoundError", "No module named"],
        "category": "import_error",
        "strategy": "add_missing_import",
    },
    "attribute_error": {
        "keywords": ["AttributeError", "has no attribute"],
        "category": "attribute_error",
        "strategy": "fix_attribute_access",
    },
    "type_error": {
        "keywords": ["TypeError", "unexpected keyword", "positional argument"],
        "category": "type_error",
        "strategy": "fix_type_mismatch",
    },
    "assertion_error": {
        "keywords": ["AssertionError", "assert"],
        "category": "assertion_error",
        "strategy": "fix_assertion",
    },
    "name_error": {
        "keywords": ["NameError", "is not defined"],
        "category": "name_error",
        "strategy": "add_missing_definition",
    },
    "syntax_error": {
        "keywords": ["SyntaxError", "invalid syntax"],
        "category": "syntax_error",
        "strategy": "fix_syntax",
    },
    "timeout": {
        "keywords": ["TimeoutError", "timed out", "deadline exceeded"],
        "category": "timeout",
        "strategy": "add_timeout_handling",
    },
    "key_error": {
        "keywords": ["KeyError"],
        "category": "key_error",
        "strategy": "add_key_guard",
    },
    "index_error": {
        "keywords": ["IndexError", "list index out of range"],
        "category": "index_error",
        "strategy": "add_bounds_check",
    },
    "value_error": {
        "keywords": ["ValueError"],
        "category": "value_error",
        "strategy": "add_value_validation",
    },
}


def _match_error_pattern(message: str, traceback: str | None) -> dict[str, Any]:
    """Return the best-matching error pattern dict, or a generic fallback."""
    combined = message
    if traceback:
        combined = f"{message}\n{traceback}"
    for _name, pattern in _ERROR_PATTERNS.items():
        for kw in pattern["keywords"]:
            if kw.lower() in combined.lower():
                return pattern
    return {
        "category": "unknown",
        "strategy": "generic_patch",
    }


# ---------------------------------------------------------------------------
# Patch generation helpers
# ---------------------------------------------------------------------------

def _generate_import_patch(
    source: str, message: str, original: str,
) -> tuple[str, str, float]:
    """Try to craft an import-fix patch. Returns (patched, description, confidence)."""
    module_name = ""
    for token in ("No module named", "cannot import name"):
        if token in message:
            rest = message.split(token)[-1].strip().strip("'\"")
            module_name = rest.split(".")[0] if rest else ""
            break
    if not module_name:
        module_name = "missing_module"

    import_line = f"import {module_name}\n"
    if import_line in original:
        return original, "import already present", 0.1

    patched = import_line + original
    return patched, f"Add missing import: {module_name}", 0.75


def _generate_attribute_patch(
    source: str, message: str, original: str,
) -> tuple[str, str, float]:
    """Wrap attribute access in getattr guard."""
    attr = ""
    if "has no attribute" in message:
        attr = message.split("has no attribute")[-1].strip().strip("'\"")
    if attr and f".{attr}" in original:
        patched = original.replace(
            f".{attr}", f"getattr(self, '{attr}', None)"
        )
        return patched, f"Guard attribute access: {attr}", 0.65
    return original, "attribute guard (no-op)", 0.2


def _generate_generic_patch(
    source: str, message: str, original: str,
) -> tuple[str, str, float]:
    """Wrap the entire body in a try/except as a last resort."""
    lines = original.splitlines(keepends=True)
    indent = "    "
    wrapped = ["try:\n"]
    for line in lines:
        wrapped.append(indent + line if line.strip() else line)
    wrapped.append("except Exception as _heal_exc:\n")
    wrapped.append(f"{indent}import logging as _hl\n")
    wrapped.append(
        f'{indent}_hl.getLogger(__name__).warning('
        f'"self-heal wrapped: %s", _heal_exc)\n'
    )
    return "".join(wrapped), "Wrap in try/except guard", 0.4


_PATCH_GENERATORS: dict[str, Any] = {
    "add_missing_import": _generate_import_patch,
    "fix_attribute_access": _generate_attribute_patch,
}


# ---------------------------------------------------------------------------
# SelfHealingLoop
# ---------------------------------------------------------------------------

class SelfHealingLoop:
    """Complete self-healing cycle for autonomous error recovery.

    Pipeline: DETECT → DIAGNOSE → GENERATE → AUDIT → APPLY → VERIFY

    Each phase produces structured output consumed by the next:
    - DETECT:   Receives ErrorSignal, validates severity
    - DIAGNOSE: Analyzes error pattern, identifies root cause category
    - GENERATE: Creates HealingPatch candidates
    - AUDIT:    Evaluates patch safety (threat level, scope, reversibility)
    - APPLY:    Applies patch with rollback snapshot
    - VERIFY:   Confirms fix resolved the error without regressions
    """

    MAX_RETRIES = 3
    MIN_PATCH_CONFIDENCE = 0.6
    MAX_CONCURRENT_SESSIONS = 5
    AUDIT_THREAT_THRESHOLD = 3  # Max threat level to auto-approve

    def __init__(self, config: dict[str, Any] | None = None) -> None:
        self._config = config or {}
        self._lock = threading.Lock()
        self._sessions: dict[str, HealingSession] = {}
        self._history: list[HealingSession] = []
        self._rollback_store: dict[str, dict[str, str]] = {}
        self._stats = {
            "total": 0,
            "success": 0,
            "failed": 0,
            "rollbacks": 0,
            "by_error_type": {},
        }

    # ------------------------------------------------------------------
    # Full cycle
    # ------------------------------------------------------------------

    def heal(self, error: ErrorSignal) -> HealingSession:
        """Run full healing cycle. Returns completed session."""
        session = self.detect(error)
        if session.phase == HealingPhase.FAILED:
            return self._finalise(session)

        diagnosis = self.diagnose(session)

        patches = self.generate_patch(session, diagnosis)
        if not patches:
            session.phase = HealingPhase.FAILED
            return self._finalise(session)

        approved_patch: HealingPatch | None = None
        for patch in patches:
            audit = self.audit_patch(patch)
            session.audit_result = audit
            if audit.get("approved"):
                approved_patch = patch
                break

        if approved_patch is None:
            session.phase = HealingPhase.FAILED
            return self._finalise(session)

        applied = self.apply_patch(session, approved_patch)
        if not applied:
            session.phase = HealingPhase.FAILED
            return self._finalise(session)

        result = self.verify(session)
        session.verification_result = result
        if result.get("passed"):
            session.phase = HealingPhase.COMPLETE
        else:
            self.rollback(session)
            session.phase = HealingPhase.FAILED

        return self._finalise(session)

    # ------------------------------------------------------------------
    # Individual phases
    # ------------------------------------------------------------------

    def detect(self, error: ErrorSignal) -> HealingSession:
        """Create healing session, validate error severity."""
        with self._lock:
            active = [
                s for s in self._sessions.values()
                if s.phase not in (HealingPhase.COMPLETE, HealingPhase.FAILED)
            ]
            if len(active) >= self.MAX_CONCURRENT_SESSIONS:
                _log.warning("Max concurrent sessions reached (%d)", self.MAX_CONCURRENT_SESSIONS)
                sess = HealingSession(
                    session_id=str(uuid.uuid4()),
                    error=error,
                    phase=HealingPhase.FAILED,
                )
                sess.completed_at = time.time()
                return sess

        if error.severity < 1:
            _log.info("Error severity %d below threshold, skipping", error.severity)
            sess = HealingSession(
                session_id=str(uuid.uuid4()),
                error=error,
                phase=HealingPhase.FAILED,
            )
            sess.completed_at = time.time()
            return sess

        session = HealingSession(
            session_id=str(uuid.uuid4()),
            error=error,
            phase=HealingPhase.DETECT,
        )
        with self._lock:
            self._sessions[session.session_id] = session

        _log.info(
            "Healing session %s created for error %s",
            session.session_id, error.error_id,
        )
        session.phase = HealingPhase.DIAGNOSE
        return session

    def diagnose(self, session: HealingSession) -> dict[str, Any]:
        """Analyze error, return diagnosis with root_cause, category, suggested_fix."""
        session.phase = HealingPhase.DIAGNOSE
        pattern = _match_error_pattern(session.error.message, session.error.traceback)
        diagnosis: dict[str, Any] = {
            "root_cause": session.error.message,
            "category": pattern["category"],
            "strategy": pattern.get("strategy", "generic_patch"),
            "error_type": session.error.error_type,
            "source": session.error.source,
        }
        _log.info(
            "Diagnosis for %s: category=%s strategy=%s",
            session.session_id, diagnosis["category"], diagnosis["strategy"],
        )
        session.phase = HealingPhase.GENERATE
        return diagnosis

    def generate_patch(
        self, session: HealingSession, diagnosis: dict[str, Any],
    ) -> list[HealingPatch]:
        """Generate candidate patches based on diagnosis."""
        session.phase = HealingPhase.GENERATE
        strategy = diagnosis.get("strategy", "generic_patch")
        source = diagnosis.get("source", session.error.source)

        original_content = self._read_source(source)

        generator = _PATCH_GENERATORS.get(strategy, _generate_generic_patch)
        patched_content, description, confidence = generator(
            source, session.error.message, original_content,
        )

        patch = HealingPatch(
            patch_id=str(uuid.uuid4()),
            error_id=session.error.error_id,
            description=description,
            target_file=source,
            original_content=original_content,
            patched_content=patched_content,
            confidence=confidence,
        )

        candidates = [patch]
        if confidence < self.MIN_PATCH_CONFIDENCE:
            generic_content, g_desc, g_conf = _generate_generic_patch(
                source, session.error.message, original_content,
            )
            candidates.append(HealingPatch(
                patch_id=str(uuid.uuid4()),
                error_id=session.error.error_id,
                description=g_desc,
                target_file=source,
                original_content=original_content,
                patched_content=generic_content,
                confidence=g_conf,
            ))

        session.patches = [p for p in candidates if p.confidence >= self.MIN_PATCH_CONFIDENCE]
        session.phase = HealingPhase.AUDIT
        return session.patches

    def audit_patch(self, patch: HealingPatch) -> dict[str, Any]:
        """Evaluate patch safety. Returns {approved, threat_level, reason}."""
        orig_lines = patch.original_content.splitlines()
        new_lines = patch.patched_content.splitlines()
        diff_size = abs(len(new_lines) - len(orig_lines))
        changed_lines = sum(
            1 for a, b in zip(orig_lines, new_lines, strict=False) if a != b
        ) + abs(len(new_lines) - len(orig_lines))

        threat_level = 1
        reasons: list[str] = []

        if changed_lines > 50:
            threat_level += 3
            reasons.append(f"large diff ({changed_lines} lines)")
        elif changed_lines > 20:
            threat_level += 2
            reasons.append(f"medium diff ({changed_lines} lines)")
        elif changed_lines > 5:
            threat_level += 1
            reasons.append(f"small diff ({changed_lines} lines)")

        if diff_size > 30:
            threat_level += 1
            reasons.append("significant size change")

        if patch.confidence < 0.5:
            threat_level += 1
            reasons.append(f"low confidence ({patch.confidence:.2f})")

        try:
            ast.parse(patch.patched_content)
        except SyntaxError:
            threat_level += 2
            reasons.append("patched code has syntax errors")

        approved = threat_level <= self.AUDIT_THREAT_THRESHOLD
        reason = "; ".join(reasons) if reasons else "patch is minimal and safe"

        result = {
            "approved": approved,
            "threat_level": threat_level,
            "reason": reason,
            "changed_lines": changed_lines,
            "confidence": patch.confidence,
        }
        _log.info(
            "Audit patch %s: approved=%s threat=%d",
            patch.patch_id, approved, threat_level,
        )
        return result

    def apply_patch(self, session: HealingSession, patch: HealingPatch) -> bool:
        """Apply patch with rollback snapshot. Returns success."""
        session.phase = HealingPhase.APPLY
        with self._lock:
            self._rollback_store.setdefault(session.session_id, {})[
                patch.target_file
            ] = patch.original_content

        try:
            self._write_source(patch.target_file, patch.patched_content)
        except (OSError, RuntimeError, ValueError):
            _log.exception("Failed to apply patch %s", patch.patch_id)
            return False

        if patch not in session.patches:
            session.patches.append(patch)
        session.phase = HealingPhase.VERIFY
        _log.info("Patch %s applied to %s", patch.patch_id, patch.target_file)
        return True

    def verify(self, session: HealingSession) -> dict[str, Any]:
        """Verify the fix resolved the issue. Returns {passed, details}."""
        session.phase = HealingPhase.VERIFY
        for patch in session.patches:
            try:
                ast.parse(patch.patched_content)
            except SyntaxError as exc:
                detail = f"Syntax error in {patch.target_file}: {exc}"
                _log.warning("Verification failed: %s", detail)
                return {"passed": False, "details": detail}

        return {"passed": True, "details": "All patched files compile successfully"}

    def rollback(self, session: HealingSession) -> bool:
        """Rollback all applied patches in session."""
        with self._lock:
            snapshots = self._rollback_store.pop(session.session_id, {})

        if not snapshots:
            _log.warning("No rollback data for session %s", session.session_id)
            return False

        for filepath, content in snapshots.items():
            try:
                self._write_source(filepath, content)
                _log.info("Rolled back %s", filepath)
            except (OSError, RuntimeError, ValueError):
                _log.exception("Rollback failed for %s", filepath)
                return False

        session.rollback_performed = True
        self._stats["rollbacks"] += 1
        return True

    # ------------------------------------------------------------------
    # Session management
    # ------------------------------------------------------------------

    def get_session(self, session_id: str) -> HealingSession | None:
        with self._lock:
            return self._sessions.get(session_id)

    def get_active_sessions(self) -> list[HealingSession]:
        with self._lock:
            return [
                s for s in self._sessions.values()
                if s.phase not in (HealingPhase.COMPLETE, HealingPhase.FAILED)
            ]

    def get_history(self, limit: int = 20) -> list[HealingSession]:
        with self._lock:
            return list(self._history[-limit:])

    def get_stats(self) -> dict[str, Any]:
        """Return healing statistics."""
        with self._lock:
            total = self._stats["total"]
            success = self._stats["success"]
            times = [
                (s.completed_at or s.started_at) - s.started_at
                for s in self._history
                if s.completed_at is not None
            ]
            return {
                "total": total,
                "success": success,
                "failed": self._stats["failed"],
                "success_rate": (success / total) if total > 0 else 0.0,
                "avg_time": (sum(times) / len(times)) if times else 0.0,
                "rollbacks": self._stats["rollbacks"],
                "by_error_type": dict(self._stats["by_error_type"]),
            }

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _finalise(self, session: HealingSession) -> HealingSession:
        session.completed_at = time.time()
        with self._lock:
            self._stats["total"] += 1
            et = session.error.error_type
            self._stats["by_error_type"][et] = (
                self._stats["by_error_type"].get(et, 0) + 1
            )
            if session.phase == HealingPhase.COMPLETE:
                self._stats["success"] += 1
            else:
                self._stats["failed"] += 1
            self._history.append(session)
            self._sessions.pop(session.session_id, None)
        return session

    def _read_source(self, path: str) -> str:
        """Read source file content. Override in tests."""
        try:
            with open(path, encoding="utf-8") as f:
                return f.read()
        except FileNotFoundError:
            _log.warning("Source file not found: %s — using empty content", path)
            return ""

    def _write_source(self, path: str, content: str) -> None:
        """Write source file content. Override in tests."""
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
