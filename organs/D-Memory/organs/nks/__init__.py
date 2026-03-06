import logging

from .agent_file_system import AgentFileSystem, FileNode, OperationLog, Snapshot
from .axiom_extractor import AxiomExtractionResult, AxiomExtractor
from .code_extractor import CodeExtractionResult, CodeExtractor
from .doc_extractor import DocExtractionResult, DocExtractor
from .graph_store import CandidateEntity, CandidateRelation, Entity, GraphStore, Relation
from .graphusion_engine import ConflictResolution, EntityMatcher, FusionResult, GraphusionEngine
from .impact_analyzer import ImpactAnalyzer, ImpactReport
from .incremental_indexer import FileSignature, IncrementalIndexer, IndexingResult
from .parallel_extractor import BatchExtractionResult, ParallelExtractor
from .policy_parser import (
    AccessDecision,
    AccessLevel,
    AccessRequest,
    PolicyEngine,
    PolicyRule,
    Role,
    SOULParser,
)
from .semantic_search import (
    EmbeddingCache,
    EmbeddingManager,
    SearchResult,
    SemanticSearchEngine,
    create_semantic_search_engine,
    quick_search,
)
from .smart_test_selector import (
    SelectionHistoryRecord,
    SelectionItem,
    SelectionReport,
    SelectionTestInfo,
    SmartTestSelector,
)

__all__ = [
    # Layer M
    "AgentFileSystem",
    "FileNode",
    "OperationLog",
    "Snapshot",
    # Layer S
    "GraphStore",
    "Entity",
    "Relation",
    "CandidateEntity",
    "CandidateRelation",
    "GraphusionEngine",
    "FusionResult",
    "EntityMatcher",
    "ConflictResolution",
    "ImpactAnalyzer",
    "ImpactReport",
    # Smart Test Selector
    # Layer 2
    "SmartTestSelector",
    "SelectionItem",
    "SelectionReport",
    "SelectionTestInfo",
    "SelectionHistoryRecord",
    # Layer P
    "PolicyEngine",
    "SOULParser",
    "AccessLevel",
    "Role",
    "PolicyRule",
    "AccessRequest",
    "AccessDecision",
    # Extractors
    "DocExtractor",
    "DocExtractionResult",
    "CodeExtractor",
    "CodeExtractionResult",
    "TreeSitterExtractor",
    "TreeSitterExtractionResult",
    "AxiomExtractor",
    "AxiomExtractionResult",
    # Parallel Processing
    "ParallelExtractor",
    "BatchExtractionResult",
    # Incremental Indexer
    "IncrementalIndexer",
    "FileSignature",
    "IndexingResult",
    # Semantic Search
    "SemanticSearchEngine",
    "EmbeddingManager",
    "EmbeddingCache",
    "SearchResult",
    "create_semantic_search_engine",
    "quick_search",
]
