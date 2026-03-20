# ---
# domain: D-Harvest
# layer: organ
# status: active
# ---
from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 2.0.0
Owner: '@Builder'
Authority: docs/25-implementation/knowledge-harvest-architecture-2026.md
Layer: L3
Summary: '知识收割系统 v2.0 - 统一的外部数据获取与记忆整合层'
"""

from .extractors.base import IContentExtractor
from .integration.auto_patch import auto_patch_cognitive_loop
from .orchestrator import HarvestOrchestrator
from .quality.gate import QualityGate
from .sources.registry import SourceRegistry

__all__ = [
    "HarvestOrchestrator",
    "SourceRegistry",
    "IContentExtractor",
    "QualityGate",
    "auto_patch_cognitive_loop",
]
