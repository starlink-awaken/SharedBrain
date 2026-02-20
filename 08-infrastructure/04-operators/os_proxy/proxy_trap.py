import builtins
import os
import sys
from typing import Any, Dict, List, Optional


class SecurityViolationError(PermissionError):
    """Raised when an Agent attempts to bypass the In-situ Governor."""

    pass


class ProxyTrap:
    """
    RFC-005 Implementation: Kernel-like Trap Controller.
    Intercepts physical IO calls to enforce L0 Constitution.
    """

    def __init__(self, governor=None):
        self.governor = governor
        self._original_open = builtins.open
        self._in_trap = False  # Recursion Guard

    def _get_caller_identity(self) -> str:
        """Dynamically extracts the worker_id from the current call stack."""
        try:
            import traceback

            stack = traceback.extract_stack()
            # Walk up the stack to find the first module outside of governance/operators
            for frame in reversed(stack):
                filename = frame.filename
                if "proxy_trap.py" in filename or "ils-core.py" in filename:
                    continue
                # If we find a worker script, return its name
                if "05-actors/03-workers" in filename:
                    return f"@Worker-{os.path.basename(filename).replace('.py', '')}"

            # Fallback to CURRENT_SESSION.md if stack trace is ambiguous
            session_path = (
                "/Volumes/Model/Workspace/SharedBrain/00-origin/04-identity/CURRENT_SESSION.md"
            )
            if os.path.exists(session_path):
                with self._original_open(session_path, "r") as f:
                    content = f.read()
                    import re

                    match = re.search(r"Current Possession\*\*: `(.*?)`", content)
                    if match:
                        return match.group(1)
        except Exception:
            pass

        return "@Unknown-Carrier"

    def open_trap(self, file, mode="r", *args, **kwargs):
        """Intercepted builtins.open call."""
        if self._in_trap:
            return self._original_open(file, mode, *args, **kwargs)

        self._in_trap = True
        try:
            caller = self._get_caller_identity()
            # Critical path protection: skip check for read-only governance files
            if "governance" in str(file) and "r" in mode:
                return self._original_open(file, mode, *args, **kwargs)

            # Enforce Layer Alignment via Governor
            if self.governor and not getattr(self, "_in_trap_active", False):
                setattr(self, "_in_trap_active", True)
                try:
                    target_layer = self._detect_layer(str(file))
                    from unified_models import ActionIntent

                    intent = ActionIntent(
                        actor=caller,
                        operation="write" if any(m in mode for m in "wax+") else "read",
                        target_path=str(file),
                        target_layer=target_layer,
                        actor_layer=4,  # Defaulting to infrastructure layer for system IO
                    )

                    # Unified check: try pre_action_intercept or validate
                    if hasattr(self.governor, "pre_action_intercept"):
                        permitted = self.governor.pre_action_intercept(intent, actor_layer=4)
                    elif hasattr(self.governor, "validate"):
                        permitted = self.governor.validate(intent)
                    else:
                        permitted = True

                    # Audit to Event Log with Intent ID
                    try:
                        from event_log import EventLogManager

                        logger = EventLogManager()
                        logger.append_event(
                            "audit_access",
                            payload={
                                "actor": caller,
                                "path": str(file),
                                "mode": mode,
                                "permitted": permitted,
                                "layer": target_layer,
                            },
                            intent_id=getattr(intent, "intent_id", "governance_audit"),
                        )
                    except Exception:
                        pass
                finally:
                    setattr(self, "_in_trap_active", False)

                if not permitted:
                    raise SecurityViolationError(
                        f"Constitution Violation: {caller} cannot access Layer {target_layer}"
                    )

            return self._original_open(file, mode, *args, **kwargs)
        finally:
            self._in_trap = False

    def _detect_layer(self, path: str) -> int:
        """Heuristic layer detection based on file prefix."""
        if path.startswith("00-") or path.startswith("01-") or path.startswith("02-"):
            return 0
        if path.startswith("03-") or path.startswith("04-"):
            return 2
        return 4

    def activate(self):
        """Engage the Monkey Patch."""
        builtins.open = self.open_trap

    def deactivate(self):
        """Restore original builtins."""
        builtins.open = self._original_open


# Singleton instance
trap_controller = ProxyTrap()
