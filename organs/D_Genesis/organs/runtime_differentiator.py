from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Architect'
Authority: organs/D-Genesis/AGENTS.md
Layer: L3
Constraint: "[!!] RUNTIME_DIFFERENTIATOR"
Summary: 'RuntimeDifferentiator — dynamic organ specialization based on runtime context signals.'
Tags:
- genesis
- differentiation
- runtime
- specialization
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Runtime Differentiator ≡ Module
# 内涵 ≝ {Runtime, Differentiator}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, RuntimeDifferentiator)}
# 功能 ⊢ {Runtime_Differentiator, Init_Runtime, Validate_Differentiator}
# =============================================================================



import logging
import operator
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

_OPS: dict[str, Any] = {
    ">": operator.gt,
    "<": operator.lt,
    ">=": operator.ge,
    "<=": operator.le,
    "==": operator.eq,
    "!=": operator.ne,
}


@dataclass
class RuntimeContext:
    """Signals from the execution environment."""

    organ_id: str
    load_factor: float = 0.0
    error_rate: float = 0.0
    domain_focus: str = ""
    throughput_rps: float = 0.0
    memory_usage_mb: float = 0.0
    active_tasks: int = 0
    custom_signals: dict[str, Any] = field(default_factory=dict)


@dataclass
class SpecializationRule:
    """Condition → Specialization mapping.

    ``condition`` format::

        {"load_factor": {">": 0.8}, "error_rate": {"<": 0.1}}

    All sub-conditions are ANDed together.
    """

    name: str
    priority: int = 0
    condition: dict[str, dict[str, Any]] = field(default_factory=dict)
    specialization_name: str = ""
    config_overrides: dict[str, Any] = field(default_factory=dict)


@dataclass
class OrganSpecialization:
    """Applied specialization state."""

    name: str
    organ_id: str
    config_overrides: dict[str, Any] = field(default_factory=dict)
    original_config: dict[str, Any] = field(default_factory=dict)
    applied_at: float = field(default_factory=time.time)
    fitness_score: float = 1.0


def _check_condition(context: RuntimeContext, condition: dict[str, dict[str, Any]]) -> bool:
    """Return *True* when every sub-condition in *condition* is satisfied."""
    for attr, checks in condition.items():
        if attr == "custom_signals":
            continue
        value = getattr(context, attr, context.custom_signals.get(attr))
        if value is None:
            return False
        for op_str, threshold in checks.items():
            op_fn = _OPS.get(op_str)
            if op_fn is None:
                logger.warning("Unknown operator %r in condition", op_str)
                return False
            if not op_fn(value, threshold):
                return False
    return True


class RuntimeDifferentiator:
    """Dynamic organ specialization based on runtime context.

    Monitors execution patterns and environmental signals, then applies
    specialization profiles to organs at runtime without requiring restart.
    Specializations are reversible.

    Flow:
        1. Collect context signals (load, error rate, domain focus)
        2. Match signals against specialization rules
        3. Apply specialization: inject config overrides, swap handlers, adjust thresholds
        4. Monitor effectiveness, revert if fitness drops
    """

    def __init__(self, db_path: str | Path | None = None) -> None:
        self._specializations: dict[str, OrganSpecialization] = {}
        self._rules: list[SpecializationRule] = []
        self._history: list[dict[str, Any]] = []
        self._lock = threading.Lock()
        self._db_path = Path(db_path) if db_path else None

    # ------------------------------------------------------------------
    # Rule management
    # ------------------------------------------------------------------

    def register_rule(self, rule: SpecializationRule) -> None:
        """Register a specialization rule."""
        with self._lock:
            self._rules.append(rule)
            self._rules.sort(key=lambda r: r.priority, reverse=True)

    # ------------------------------------------------------------------
    # Evaluation
    # ------------------------------------------------------------------

    def evaluate(self, organ_id: str, context: RuntimeContext) -> OrganSpecialization | None:
        """Evaluate *context* against rules, return the highest-priority match."""
        with self._lock:
            rules_snapshot = list(self._rules)

        for rule in rules_snapshot:
            if _check_condition(context, rule.condition):
                return OrganSpecialization(
                    name=rule.specialization_name or rule.name,
                    organ_id=organ_id,
                    config_overrides=dict(rule.config_overrides),
                )
        return None

    # ------------------------------------------------------------------
    # Apply / Rollback
    # ------------------------------------------------------------------

    def apply_specialization(
        self,
        organ_id: str,
        spec: OrganSpecialization,
        organ_instance: object | None = None,
    ) -> bool:
        """Apply *spec* to an organ, storing original config for rollback.

        If the organ is already specialized, the call is rejected to prevent
        cascading overwrites.
        """
        with self._lock:
            if organ_id in self._specializations:
                logger.info("Organ %s already specialized — skipping", organ_id)
                return False

            original: dict[str, Any] = {}
            if organ_instance is not None:
                for key in spec.config_overrides:
                    original[key] = getattr(organ_instance, key, None)
                for key, value in spec.config_overrides.items():
                    setattr(organ_instance, key, value)

            spec.organ_id = organ_id
            spec.original_config = original
            spec.applied_at = time.time()
            self._specializations[organ_id] = spec

            self._history.append(
                {
                    "event": "specialized",
                    "organ_id": organ_id,
                    "spec_name": spec.name,
                    "config_overrides": dict(spec.config_overrides),
                    "timestamp": spec.applied_at,
                }
            )
            logger.info("Applied specialization %r to organ %s", spec.name, organ_id)
            return True

    def rollback(self, organ_id: str, organ_instance: object | None = None) -> bool:
        """Revert *organ_id* to its pre-specialization state."""
        with self._lock:
            spec = self._specializations.pop(organ_id, None)
            if spec is None:
                return False

            if organ_instance is not None:
                for key, value in spec.original_config.items():
                    setattr(organ_instance, key, value)

            self._history.append(
                {
                    "event": "rolled_back",
                    "organ_id": organ_id,
                    "spec_name": spec.name,
                    "timestamp": time.time(),
                }
            )
            logger.info("Rolled back specialization %r on organ %s", spec.name, organ_id)
            return True

    # ------------------------------------------------------------------
    # Query helpers
    # ------------------------------------------------------------------

    def get_active_specializations(self) -> dict[str, OrganSpecialization]:
        """Return currently active specializations keyed by organ id."""
        with self._lock:
            return dict(self._specializations)

    def get_differentiation_history(
        self,
        organ_id: str | None = None,
    ) -> list[dict[str, Any]]:
        """Return history, optionally filtered by *organ_id*."""
        with self._lock:
            if organ_id is None:
                return list(self._history)
            return [h for h in self._history if h.get("organ_id") == organ_id]

    # ------------------------------------------------------------------
    # Full-cycle convenience
    # ------------------------------------------------------------------

    def auto_differentiate(
        self,
        organ_id: str,
        context: RuntimeContext,
        organ_instance: object | None = None,
    ) -> dict[str, Any]:
        """Evaluate → apply (if triggered) → return summary."""
        spec = self.evaluate(organ_id, context)
        if spec is None:
            return {"action": "none", "organ_id": organ_id}
        applied = self.apply_specialization(organ_id, spec, organ_instance)
        return {
            "action": "specialized",
            "organ_id": organ_id,
            "spec": spec.name,
            "applied": applied,
        }
