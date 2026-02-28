"""
AGE Main Engine
Orchestrates all AGE components.
"""

import logging
from pathlib import Path
from typing import Any

from .capability_manager import CapabilityManager
from .execution_engine import ExecutionEngine
from .governor import PolicyGovernor
from .models import GovernorAction, Policy, Trigger, TriggerType
from .policy_engine import PolicyEngine
from .scheduler import Scheduler

logger = logging.getLogger(__name__)


class AGEEngine:
    """
    Main AGE Engine that orchestrates all components.
    """

    def __init__(self, root_dir: Path, event_bus: Any | None = None, governor: PolicyGovernor | None = None):
        self.root_dir = root_dir
        self.bus = event_bus

        # Governor: safety-boundary enforcer (injectable for tests)
        self.governor = governor if governor is not None else PolicyGovernor()

        # Initialize components
        policy_config = root_dir / "04-governance" / "04-policies" / "age-policies.yaml"
        self.policy_engine = PolicyEngine(policy_config, event_bus)
        self.capability_manager = CapabilityManager(event_bus)
        self.execution_engine = ExecutionEngine(self.capability_manager, event_bus)
        self.scheduler = Scheduler(event_bus)

        self._running = False

        # Subscribe to events early if bus available
        if self.bus:
            self._subscribe_to_events()

        logger.info("AGE Engine initialized")

    def start(self) -> None:
        """Start AGE Engine"""
        if self._running:
            logger.warning("AGE Engine already running")
            return

        # Load policies
        self.policy_engine.load_policies()

        # Start scheduler
        self.scheduler.start(self.execution_engine)

        self._running = True
        logger.info("AGE Engine started")

    def stop(self) -> None:
        """Stop AGE Engine"""
        if not self._running:
            return

        self.scheduler.stop()
        self.execution_engine.shutdown()

        self._running = False
        logger.info("AGE Engine stopped")

    def trigger_manual(self, policy_name: str) -> str | None:
        """
        Manually trigger a policy execution.

        Args:
            policy_name: Name of policy to execute

        Returns:
            Execution ID if scheduled, None otherwise
        """
        policy = self.policy_engine.get_policy(policy_name)
        if not policy:
            logger.error(f"Policy not found: {policy_name}")
            return None

        # Governor check before scheduling
        allowed = self._govern_policies([policy])
        if not allowed:
            return None

        # Create manual trigger
        trigger = Trigger(type=TriggerType.MANUAL, command=f"manual:{policy_name}")

        # Schedule execution
        execution_ids = self.scheduler.schedule(allowed, trigger)

        if execution_ids:
            logger.info(f"Manually triggered policy: {policy_name}, execution: {execution_ids[0]}")
            return execution_ids[0]

        return None

    def trigger_pulse(self, interval: int) -> int:
        """
        Trigger policies based on pulse interval.

        Args:
            interval: Pulse interval (ring number)

        Returns:
            Number of policies scheduled
        """
        trigger = Trigger(type=TriggerType.PULSE, interval=interval)
        policies = self.policy_engine.match_policies(trigger)

        if policies:
            allowed = self._govern_policies(policies)
            if allowed:
                execution_ids = self.scheduler.schedule(allowed, trigger)
                logger.info(f"Pulse {interval} triggered {len(execution_ids)} policies")
                return len(execution_ids)

        return 0

    def trigger_event(self, event_pattern: str) -> int:
        """
        Trigger policies based on event pattern.

        Args:
            event_pattern: Event pattern (e.g., "file.edited:*.md")

        Returns:
            Number of policies scheduled
        """
        trigger = Trigger(type=TriggerType.EVENT, pattern=event_pattern)
        policies = self.policy_engine.match_policies(trigger)

        if policies:
            allowed = self._govern_policies(policies)
            if allowed:
                execution_ids = self.scheduler.schedule(allowed, trigger)
                logger.info(f"Event '{event_pattern}' triggered {len(execution_ids)} policies")
                return len(execution_ids)

        return 0

    def get_status(self) -> dict:
        """Get AGE Engine status"""
        return {
            'running': self._running,
            'policies_loaded': len(self.policy_engine.get_all_policies()),
            'capabilities_registered': len(self.capability_manager.capabilities),
            'scheduler': self.scheduler.get_status(),
            'capability_health': self.capability_manager.health_check()
        }

    def _govern_policies(self, policies: list[Policy]) -> list[Policy]:
        """Run every policy through the governor and return those that are ALLOWED.

        REJECTED and SOFT_MODE policies are audit-logged but never scheduled.
        """
        allowed: list[Policy] = []
        for policy in policies:
            decision = self.governor.evaluate(policy)
            if decision.action == GovernorAction.ALLOW:
                allowed.append(policy)
            elif decision.action == GovernorAction.SOFT_MODE:
                logger.info(
                    "Governor SOFT_MODE — policy %r demoted to observation-only: %s",
                    policy.name,
                    decision.reason,
                )
            else:  # REJECT
                logger.warning(
                    "Governor REJECT — policy %r blocked: %s",
                    policy.name,
                    decision.reason,
                )
        return allowed

    def _subscribe_to_events(self) -> None:
        """Subscribe to system events"""
        if not self.bus:
            return

        # Subscribe to pulse events
        self.bus.subscribe('system_pulse', self._on_pulse)

        # Subscribe to file events
        self.bus.subscribe('file.edited', self._on_file_event)
        self.bus.subscribe('file.committed', self._on_file_event)

        logger.info("Subscribed to system events")

    def _on_pulse(self, event: dict) -> None:
        """Handle pulse events — extract level and trigger matching policies"""
        level = event.get('level', 0)
        self.trigger_pulse(level)

    def _on_file_event(self, event: dict) -> None:
        """Handle file events — extract path and trigger matching policies"""
        path = event.get('path', '')
        if path:
            self.trigger_event(f"file.edited:{path}")
