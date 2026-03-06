"""
---
Type: Service
Status: ACTIVE
Version: 2.0.0
Owner: '@Architect'
Layer: Z-Microkernel
Summary: "Meta-Protocol Cognitive Enhancement Service - Provides reflexive, time-aware, multi-perspective reasoning capabilities for all B-OS organs"
---

Meta-Protocol Engine
====================

The Meta-Protocol Engine is a Z-Microkernel layer service providing cognitive
enhancement capabilities to all SharedBrain B-OS organs. It implements seven
core cognitive operations that enable reflexive, time-aware, and multi-perspective
decision-making.

Core Philosophy:
- Time Dimension: Evaluate decisions from future perspectives
- Perspective Switching: Analyze from multiple stakeholder viewpoints
- Possibility Space: Test robustness across counterfactual scenarios
- Reflexivity: Audit and improve thinking processes

Architecture:
- Singleton service pattern for direct organ access
- Optional ISynapseWorker wrapper for BOS-URI access
- Integration with existing D-Memory, D-Genesis, D-Execution components

Usage:
    from nucleus.Z_Microkernel.organs.meta_protocol import MetaProtocolService

    meta = MetaProtocolService.get_instance()
    result = meta.op1_future_lookback(
        decision="Adopt microservices architecture",
        timepoint="3 years from now"
    )
"""

from nucleus.Z_Microkernel.organs.meta_protocol.operations.base import (
    CognitiveResult,
    TransparencyAnnotation,
)
from nucleus.Z_Microkernel.organs.meta_protocol.service import MetaProtocolService

__all__ = [
    "CognitiveResult",
    "TransparencyAnnotation",
    "MetaProtocolService",
]

__version__ = "2.0.0"
__author__ = "@Architect"
__layer__ = "Z-Microkernel"
