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

from .semantic_search import (

from .smart_test_selector import (

from .tree_sitter_extractor import TreeSitterExtractionResult, TreeSitterExtractor


"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Layer: L3
Constraint: "NKS - Neural Knowledge System"
Summary: "Neural Knowledge System - Subtractive 3-layer architecture"
Tags:
- nks
- knowledge-graph
- memory-fabric
---

# NKS - Neural Knowledge System

A simplified, orthogonal 3-layer architecture for knowledge management:

## Layer M: Memory Fabric (AgentFS)
- Unified file storage with ACID transaction support
- Operation logging (audit trail)
- Snapshot management

## Layer S: Structure Graph (GraphStore + GraphusionEngine)
- Global knowledge graph generation and fusion
- Seed entity generation, candidate triplet extraction
- Conflict resolution, entity merging

## Layer P: Policy Engine (PolicyParser)
- Access control and constraint enforcement
- Parses SOUL.md to generate executable rules
- RBAC and physical law enforcement

## Usage

```python
from nks.agent_file_system import AgentFileSystem
from nks.graph_store import GraphStore
from nks.graphusion_engine import GraphusionEngine
from nks.policy_parser import PolicyEngine
from nks.doc_extractor import DocExtractor
from nks.code_extractor import CodeExtractor
from nks.axiom_extractor import AxiomExtractor

_log = logging.getLogger(__name__)
agentfs = AgentFileSystem(root_dir="/tmp/nks_store")

# Initialize layers
agentfs = AgentFileSystem(root_dir="/tmp/nks_store")
graph_store = GraphStore(db_path="/tmp/nks_store/graph.db")
graphusion = GraphusionEngine(graph_store)
policy = PolicyEngine()

# Extract knowledge
doc_extractor = DocExtractor()
code_extractor = CodeExtractor()
axiom_extractor = AxiomExtractor()

# Full workflow
result = doc_extractor.extract_from_markdown(content, "doc.md")
for entity in result.entities:
    graph_store.add_candidate_entity(entity)
for relation in result.relations:
    graph_store.add_candidate_relation(relation)

# Fuse into canonical graph
fusion_result = graphusion.fuse()

# Authorize access
decision = policy.check_file_access("@Builder", "read", "bos://organs/**")
```
"""
# Layer M: Memory Fabric
_log = logging.getLogger(__name__)

# Extractors
_log = logging.getLogger(__name__)

# Layer S: Structure Graph
_log = logging.getLogger(__name__)

# Incremental Indexer
_log = logging.getLogger(__name__)

# Layer P: Policy Engine
_log = logging.getLogger(__name__)
    AccessDecision,
    AccessLevel,
    AccessRequest,
    PolicyEngine,
    PolicyRule,
    Role,
    SOULParser,
)

# Semantic Search
_log = logging.getLogger(__name__)
    EmbeddingCache,
    EmbeddingManager,
    SearchResult,
    SemanticSearchEngine,
    create_semantic_search_engine,
    quick_search,
)
_log = logging.getLogger(__name__)
    SelectionHistoryRecord,
    SelectionItem,
    SelectionReport,
    SelectionTestInfo,
    SmartTestSelector,
)
_log = logging.getLogger(__name__)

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
