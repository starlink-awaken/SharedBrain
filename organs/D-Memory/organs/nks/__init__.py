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
from .agent_file_system import (
    AgentFileSystem,
    FileNode,
    OperationLog,
    Snapshot
)

# Layer S: Structure Graph
from .graph_store import (
    GraphStore,
    Entity,
    Relation,
    CandidateEntity,
    CandidateRelation
)
from .graphusion_engine import (
    GraphusionEngine,
    FusionResult,
    EntityMatcher,
    ConflictResolution
)
from .impact_analyzer import (
    ImpactAnalyzer,
    ImpactReport
)
from .smart_test_selector import (
    SmartTestSelector,
    SelectionItem,
    SelectionReport,
    SelectionTestInfo,
    SelectionHistoryRecord,
)

# Layer P: Policy Engine
from .policy_parser import (
    PolicyEngine,
    SOULParser,
    AccessLevel,
    Role,
    PolicyRule,
    AccessRequest,
    AccessDecision
)

# Extractors
from .doc_extractor import DocExtractor, DocExtractionResult
from .code_extractor import CodeExtractor, CodeExtractionResult
from .tree_sitter_extractor import TreeSitterExtractor, TreeSitterExtractionResult
from .axiom_extractor import AxiomExtractor, AxiomExtractionResult
from .parallel_extractor import ParallelExtractor, BatchExtractionResult

# Incremental Indexer
from .incremental_indexer import (
    IncrementalIndexer,
    FileSignature,
    IndexingResult
)

# Semantic Search
from .semantic_search import (
    SemanticSearchEngine,
    EmbeddingManager,
    EmbeddingCache,
    SearchResult,
    create_semantic_search_engine,
    quick_search,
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
