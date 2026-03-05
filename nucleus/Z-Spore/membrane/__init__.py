# -*- coding: utf-8 -*-
"""
Membrane 模块初始化
"""

from .models import (
    Constraint,
    ConstraintType,
    Trigger,
    TriggerType,
    MembraneSpec,
    ValidationResult,
    Operation
)
from .exceptions import (
    MembraneException,
    MembraneViolationError,
    ConstraintViolationError,
    TriggerExecutionError,
    InvalidSpecError,
    AccessDeniedError,
    ResourceLimitExceededError
)
from .membrane_validator import MembraneValidator
from .trigger_engine import TriggerEngine, HookPhase
from .audit_logger import AuditLogger, AuditEvent, AuditEventType

__all__ = [
    # Models
    'Constraint',
    'ConstraintType',
    'Trigger',
    'TriggerType',
    'MembraneSpec',
    'ValidationResult',
    'Operation',
    # Exceptions
    'MembraneException',
    'MembraneViolationError',
    'ConstraintViolationError',
    'TriggerExecutionError',
    'InvalidSpecError',
    'AccessDeniedError',
    'ResourceLimitExceededError',
    # Core
    'MembraneValidator',
    'TriggerEngine',
    'HookPhase',
    'AuditLogger',
    'AuditEvent',
    'AuditEventType',
]
