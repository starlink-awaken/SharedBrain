"""
---
Type: Module
Status: Active
Layer: D-Immunity/Static
Summary: Static architecture validation module for D-Immunity organ
---

Static Architecture Validation Module

This module extends D-Immunity with static architecture analysis capabilities,
validating code structure against Microkernel Fractal Axioms at commit-time.

Components:
- ArchitectureValidator: Core validation engine
- ComplianceMonitor: Metrics tracking and reporting
- GovernanceRules: Codified architecture rules
- ViolationMapper: Maps violations to threat levels
"""

from __future__ import annotations

__all__ = [
    "ArchitectureValidator",
    "ArchitectureViolation",
    "ComplianceMonitor",
    "GovernanceRules",
    "ViolationMapper",
]

# Lazy imports to avoid circular dependencies
def __getattr__(name: str):
    if name == "ArchitectureValidator":
        from organs.D_Immunity.organs.static.architecture_validator import ArchitectureValidator
        return ArchitectureValidator
    elif name == "ArchitectureViolation":
        from organs.D_Immunity.organs.static.violation_mapper import ArchitectureViolation
        return ArchitectureViolation
    elif name == "ComplianceMonitor":
        from organs.D_Immunity.organs.static.compliance_monitor import ComplianceMonitor
        return ComplianceMonitor
    elif name == "GovernanceRules":
        from organs.D_Immunity.organs.static.governance_rules import GovernanceRules
        return GovernanceRules
    elif name == "ViolationMapper":
        from organs.D_Immunity.organs.static.violation_mapper import ViolationMapper
        return ViolationMapper
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
