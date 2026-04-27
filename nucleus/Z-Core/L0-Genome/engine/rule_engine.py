# ---
# domain: Z-Core
# layer: L0-Genome
# status: active
# authority: 4
# ---
"""
---
Type: Engine
Status: ACTIVE
Version: 0.1.0
Owner: '@Prime'
Layer: L0 (Z-Core)
Domain: Genome-Rule-Engine
Summary: 'L0-Genome RuleEngine — interprets constitutional axioms as enforceable rules'
Tags: [engine, rule, axiom, genome, constitution]
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-LG01-01_meta_rules.md
---
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import yaml

_log = logging.getLogger(__name__)


class RuleEngine:
    """L0-Genome constitutional rule engine.

    Loads ``.rule.yaml`` definitions from ``nucleus/Z-Core/L0-Genome/rules/``
    and evaluates BOS operations against the genome axioms.

    This is a skeleton (AD-005) — the full engine will support:
    - axiom precedence resolution
    - rule chaining
    - violation telemetry
    - Z-Microkernel interceptor integration
    """

    _RULES_DIR = Path(__file__).parent.parent / "rules"

    def __init__(self) -> None:
        self._rules: list[dict[str, Any]] = []
        self._loaded = False

    def load_rules(self) -> None:
        """Load all ``*.rule.yaml`` files from the rules directory."""
        if self._loaded:
            return
        if not self._RULES_DIR.exists():
            _log.warning("[RuleEngine] Rules directory not found: %s", self._RULES_DIR)
            return
        for path in sorted(self._RULES_DIR.glob("*.rule.yaml")):
            try:
                with open(path, encoding="utf-8") as f:
                    rule = yaml.safe_load(f)
                if isinstance(rule, dict):
                    self._rules.append(rule)
                    _log.info("[RuleEngine] Loaded rule: %s", path.name)
            except Exception as exc:  # noqa: BLE001
                _log.warning("[RuleEngine] Failed to load %s: %s", path.name, exc)
        self._loaded = True

    def evaluate(self, context: dict[str, Any]) -> dict[str, Any]:
        """Evaluate a runtime context against loaded genome rules.

        Returns:
            Evaluation result with ``allowed`` (bool) and ``violations`` (list).
        """
        if not self._loaded:
            self.load_rules()
        violations: list[dict[str, Any]] = []
        for rule in self._rules:
            if not rule.get("enabled", True):
                continue
            # Skeleton: always pass; full implementation will evaluate conditions
            _log.debug("[RuleEngine] Evaluating rule %s", rule.get("id", "unknown"))
        return {
            "allowed": len(violations) == 0,
            "violations": violations,
            "rules_evaluated": len(self._rules),
        }

    def get_loaded_rules(self) -> list[dict[str, Any]]:
        """Return a shallow copy of loaded rules."""
        return list(self._rules)
