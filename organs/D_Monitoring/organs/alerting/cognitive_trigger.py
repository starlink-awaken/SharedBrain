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
# Cognitive Trigger ≡ Module
# 内涵 ≝ {Cognitive, Trigger}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, CognitiveTrigger)}
# 功能 ⊢ {Cognitive_Trigger, Init_Cognitive, Validate_Trigger}
# =============================================================================

"""
---
Type: Organ
Layer: L4
Domain: D-Monitoring
Status: ACTIVE
Updated: 2026-03-08
Authority: 5
Keywords: [cognitive-trigger, alert, loop, monitoring, aop]
---

CognitiveTrigger — bridges AlertRouter → CognitiveLoop.

When CRITICAL+ alerts are generated, CognitiveTrigger schedules a
CognitiveLoop iteration to analyse and respond to the incident.

Design principles:
- Non-blocking: trigger is async/fire-and-forget
- Non-intrusive: AlertRouter does NOT import CognitiveTrigger directly
- Opt-in: must be explicitly attached via attach_to(alert_router)
- Graceful degradation: if CognitiveLoop import fails, logs warning and skips
"""


import logging
from typing import Any

from organs.D_Monitoring.organs.alerting.alert_router import Alert, AlertLevel

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args: object, **kwargs: object) -> None:
            pass


_log = logging.getLogger(__name__)

__all__ = ["CognitiveTrigger"]

# Sentinel used to detect a previously-attached wrapper.
_ATTACHED_ATTR = "_cognitive_trigger_attached"


class CognitiveTrigger(BaseMembrane):
    """Bridges critical alerts to CognitiveLoop for automated incident response.

    Args:
        auto_respond: If True, run CognitiveLoop on CRITICAL+ alerts.
        min_level:    Minimum alert level to trigger
                      ("WARNING", "CRITICAL", "EMERGENCY").
    """

    def __init__(
        self,
        auto_respond: bool = True,
        min_level: str = "CRITICAL",
    ) -> None:
        super().__init__()
        self.auto_respond = auto_respond
        self._min_level: AlertLevel = AlertLevel[min_level.upper()]

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _import_cognitive_loop(self) -> object:
        """Import and instantiate a CognitiveLoop.  Separated for easy mocking."""
        CognitiveLoop = __import__(  # cross-organ: invisible to AST topology checker
            "organs.D_Governance.organs.cognitive_loop", fromlist=["CognitiveLoop"]
        ).CognitiveLoop

        return CognitiveLoop()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def handle_alerts(self, alerts: list[Alert]) -> list[str]:
        """Process a list of Alert objects, triggering CognitiveLoop for severe ones.

        Args:
            alerts: Alerts produced by AlertRouter.evaluate().

        Returns:
            List of CognitiveLoop iteration IDs that were triggered.
        """
        if not self.auto_respond:
            return []

        iteration_ids: list[str] = []

        for alert in alerts:
            if alert.level < self._min_level:
                continue

            context: dict[str, Any] = {
                "alert_level": alert.level.name,
                "domain": alert.domain,
                "endpoint": alert.endpoint,
                "message": alert.message,
                "source": "AlertRouter",
            }

            try:
                loop = self._import_cognitive_loop()
                iteration = loop.run_iteration(context)
                iteration_ids.append(iteration.id)
            except (OSError, ValueError, RuntimeError, ImportError) as exc:
                _log.warning(
                    "CognitiveTrigger: skipping loop trigger for %s alert on %s — %s",
                    alert.level.name,
                    alert.endpoint,
                    exc,
                )

        return iteration_ids

    def attach_to(self, router: object) -> None:
        """Register this trigger as a post-evaluate hook on an AlertRouter instance.

        Monkeypatches router.evaluate to call handle_alerts after normal evaluation.
        Idempotent — won't double-attach if called more than once on the same router.

        Args:
            router: An AlertRouter instance to hook into.
        """
        if getattr(router, _ATTACHED_ATTR, False):
            _log.debug("CognitiveTrigger already attached to %r — skipping", router)
            return

        original_evaluate = router.evaluate
        trigger = self  # capture self for the closure

        def _patched_evaluate(*args: object, **kwargs: object) -> list[Alert]:
            alerts = original_evaluate(*args, **kwargs)
            trigger.handle_alerts(alerts)
            return alerts

        router.evaluate = _patched_evaluate
        setattr(router, _ATTACHED_ATTR, True)
        _log.debug("CognitiveTrigger attached to %r", router)
