from __future__ import annotations

"""
---
Type: Core Component
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Layer: L0
Constraint: "[!!] RULE_INTERCEPTION_AND_SECURITY_SHIELD"
Summary: 'SovereignShield — The security shield and rule interceptor of the microkernel'
Tags:
- security
- shield
- interception
- rules
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Sovereign Shield ≡ Module
# 内涵 ≝ {Sovereign, Shield}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, SovereignShield)}
# 功能 ⊢ {Sovereign_Shield, Init_Sovereign, Validate_Shield}
# =============================================================================
# 🛡️ SovereignShield - The security shield and rule interceptor
# Purpose: Intercept operations and enforce security policies
import functools
import logging
from collections.abc import Callable
from typing import Any

from nucleus.Z_Microkernel.organs.organ_protocol import IOrgan
from nucleus.Z_Microkernel.organs.sovereign_shield.rule_interceptor import (
    RuleInterceptor as _RuleInterceptor,
)
from nucleus.Z_Microkernel.organs.sovereign_shield.rule_interceptor import (
    interceptor_instance,
)

_log = logging.getLogger(__name__)
RuleInterceptor = _RuleInterceptor


class SovereignShield(IOrgan):
    """
    The security shield and rule interceptor of the microkernel.

    Responsibilities:
    - Intercept operations for security validation
    - Enforce rule-based policies
    - Protect against unauthorized actions
    - Audit system operations
    """

    def __init__(self, config: dict[str, Any] | None = None):
        """
        Initialize the SovereignShield.

        Args:
            config: Optional configuration dictionary
        """
        self.metadata_path = "nucleus/Z-Microkernel/core/sovereign_shield.py"
        self.organ_name = "SovereignShield"
        self.organ_id = f"SS-{id(self):x}"
        self.status = "INITIALIZING"

        # Initialize the interceptor
        self.interceptor = interceptor_instance

        # Initialize
        self.initialize()

    def initialize(self) -> None:
        """Initialize the security shield."""
        self.status = "ACTIVE"
        _log.info("[SovereignShield] {self.organ_id} initialized")

    def shutdown(self) -> None:
        """Shutdown the security shield."""
        self.status = "SHUTDOWN"
        _log.info("[SovereignShield] {self.organ_id} shutdown")

    def verify_code_integrity(self, source_code: str) -> bool:
        """
        [TRK-032] 验证源代码的安全性与完整性。

        使用 SecuritySanitizer 进行静态分析。
        """
        try:
            from nucleus.Z_Microkernel.infrastructure.security_sanitizer import SecuritySanitizer
            sanitizer = SecuritySanitizer()
            return sanitizer.analyze(source_code)
        except Exception as e:  # noqa: BLE001
            _log.error("❌ [SovereignShield] Code integrity check failed: %s", e)
            return False

    def intercept(self, action_name: str):
        """Decorator to intercept actions."""

        def decorator(func: Callable) -> Callable:
            @functools.wraps(func)
            def wrapper(self_inner, *args, **kwargs):
                worker_id = getattr(self_inner, "agent_id", "Unknown-Worker")
                context = {"args": args, "kwargs": kwargs}
                if not self.interceptor.audit_pre_action(worker_id, action_name, context):
                    return {"status": "blocked", "reason": "Pre-Audit Failed"}
                result = func(self_inner, *args, **kwargs)
                self.interceptor.audit_post_action(
                    worker_id,
                    action_name,
                    {"status": "success" if result else "failed", "data": result},
                )
                return result

            return wrapper

        return decorator


def sovereign_audit(action_name: str):
    """Helper function to apply sovereign audit to a function."""

    def decorator(func):
        @functools.wraps(func)
        def wrapper(self, *args, **kwargs):
            worker_id = getattr(self, "agent_id", "Unknown-Worker")
            context = {"args": args, "kwargs": kwargs}
            if not interceptor_instance.audit_pre_action(worker_id, action_name, context):
                return {"status": "blocked", "reason": "Pre-Audit Failed"}
            result = func(self, *args, **kwargs)
            interceptor_instance.audit_post_action(
                worker_id,
                action_name,
                {"status": "success" if result else "failed", "data": result},
            )
            return result

        return wrapper

    return decorator


def get_sovereign_shield(config: dict[str, Any] | None = None) -> SovereignShield:
    """Get a SovereignShield instance."""
    return SovereignShield(config)
