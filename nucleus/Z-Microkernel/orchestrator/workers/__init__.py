"""
---
Type: Module
Status: ACTIVE
Version: 2.0.0
Owner: '@Architect'
Layer: Z-Microkernel
Summary: "Worker Implementations - Worker具体实现"
---

Worker Implementations Module

提供各种Agent Worker的具体实现。
"""

# All worker files are symlinks that may be broken - handle gracefully
try:
    from nucleus.Z_Microkernel.orchestrator.workers.copilot_worker import CopilotWorker
except ImportError:
    CopilotWorker = None  # type: ignore

try:
    from nucleus.Z_Microkernel.orchestrator.workers.gemini_worker import GeminiWorker
except ImportError:
    GeminiWorker = None  # type: ignore

try:
    from nucleus.Z_Microkernel.orchestrator.workers.opencode_worker import OpenCodeWorker
except ImportError:
    OpenCodeWorker = None  # type: ignore

try:
    from nucleus.Z_Microkernel.orchestrator.workers.kiro_adapter import KiroAdapter
except ImportError:
    KiroAdapter = None  # type: ignore

__all__ = [
    "CopilotWorker",
    "GeminiWorker",
    "OpenCodeWorker",
    "KiroAdapter",
]
