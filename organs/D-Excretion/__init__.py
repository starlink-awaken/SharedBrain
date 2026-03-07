"""
---
Type: Domain
Status: Active
Layer: D-Excretion
Summary: Waste elimination domain — archive management, knowledge distillation, garbage collection, lysosome protocol
---
"""
from organs.D_Excretion.organs.archive_manager import ArchiveManager
from organs.D_Excretion.organs.garbage_collector import GarbageCollector
from organs.D_Excretion.organs.knowledge_distiller import KnowledgeDistiller
from organs.D_Excretion.organs.lysosome_protocol import LysosomeProtocol

__all__ = [
    "ArchiveManager",
    "GarbageCollector",
    "KnowledgeDistiller",
    "LysosomeProtocol",
]
