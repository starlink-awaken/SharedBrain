---
Type: Technical Design
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Updated: '2026-03-14'
Date: 2026-03-05
Authority: docs/AGENTS.md
Layer: L3
Constraint: Must support complex graph traversal on SQLite
Summary: GraphQueryEngine - Advanced graph queries on relational storage
Tags:
- nks
- query-engine
- graph-traversal
---

# Enhanced NKS 技术设计方案

## 1. 设计目标

将 B-OS NKS 从当前的 Regex-based 基础系统升级为 AST-aware 智能知识图谱，达到与 GitNexus 同等能力水平，同时保持架构一致性和 B-OS 原生特性。
Type: Organ
Status: PLANNED
Version: 1.0.0
Owner: '@Builder'
Layer: L3
Constraint: "Must maintain backward compatibility with existing GraphStore"
Summary: "TreeSitterExtractor - AST-based code extraction with multi-language support"
Tags:
- nks
- tree-sitter
- ast
- multi-language## 3. Query Engine 设计

```python
""""""

from dataclasses import dataclass
from typing import Any, Optional
from collections import deque

from .graph_store import GraphStore, Entity, Relation


@dataclass
class PathResult:
    """Result of a path query."""
    nodes: list[Entity]
    edges: list[Relation]
    total_weight: float


@dataclass
class ImpactReport:
    """Impact analysis report."""
    changed_entities: list[Entity]
    direct_impacts: list[Entity]
    transitive_impacts: list[Entity]
    risk_score: float
    suggested_tests: list[str]
    dependency_chains: list[list[str]]


class GraphQueryEngine:
    """
    Advanced query engine for knowledge graph.
    
    Implements graph algorithms on top of relational storage:
    - BFS/DFS traversal
    - Shortest path
    - Connected components
    - Impact analysis
    """
    
    def __init__(self, graph_store: GraphStore):
        self.store = graph_store
    
    def find_paths(
        self,
        source_id: str,
        target_id: str,
        max_depth: int = 5,
        relation_types: Optional[list[str]] = None
    ) -> list[PathResult]:
        """
        Find all paths between two entities.
        
        Uses BFS with depth limit.
        """
        paths = []
        queue = deque([(source_id, [], [])])  # (current, path_nodes, path_edges)
        visited = {source_id}
        
        while queue:
            current, nodes, edges = queue.popleft()
            
            if len(nodes) > max_depth:
                continue
            
            if current == target_id and nodes:
                # Found a path
                path_entities = [self.store.get_entity(eid) for eid in nodes]
                path_relations = [self.store.get_relation(rid) for rid in edges]
                paths.append(PathResult(
                    nodes=[e for e in path_entities if e],
                    edges=[r for r in path_relations if r],
                    total_weight=sum(r.confidence for r in path_relations if r)
                ))
                continue
            
            # Get outgoing relations
            relations = self.store.get_relations_for_entity(current, direction="outgoing")
            
            for rel in relations:
                if relation_types and rel.relation_type not in relation_types:
                    continue
                
                next_id = rel.target_id
                if next_id not in visited or len(nodes) < max_depth:
                    queue.append((
                        next_id,
                        nodes + [current],
                        edges + [rel.relation_id]
                    ))
                    visited.add(next_id)
        
        return paths
    
    def get_call_graph(
        self,
        function_id: str,
        depth: int = 3,
        direction: str = "downstream"
    ) -> dict:
        """
        Get call graph for a function.
        
        Args:
            direction: 'downstream' (calls), 'upstream' (callers), 'both'
        """
        graph = {
            'root': function_id,
            'nodes': {},
            'edges': []
        }
        
        visited = set()
        queue = deque([(function_id, 0)])
        
        while queue:
            entity_id, current_depth = queue.popleft()
            
            if entity_id in visited or current_depth > depth:
                continue
            
            visited.add(entity_id)
            entity = self.store.get_entity(entity_id)
            
            if entity:
                graph['nodes'][entity_id] = {
                    'name': entity.name,
                    'type': entity.properties.get('type'),
                    'depth': current_depth
                }
            
            # Get relations based on direction
            if direction in ('downstream', 'both'):
                rels = self.store.get_relations_for_entity(entity_id, 'outgoing')
                for rel in rels:
                    if rel.relation_type == 'calls':
                        graph['edges'].append({
                            'source': rel.source_id,
                            'target': rel.target_id,
                            'type': rel.relation_type
                        })
                        queue.append((rel.target_id, current_depth + 1))
            
            if direction in ('upstream', 'both'):
                rels = self.store.get_relations_for_entity(entity_id, 'incoming')
                for rel in rels:
                    if rel.relation_type == 'calls':
                        graph['edges'].append({
                            'source': rel.source_id,
                            'target': rel.target_id,
                            'type': rel.relation_type
                        })
                        queue.append((rel.source_id, current_depth + 1))
        
        return graph
    
    def analyze_impact(
        self,
        changed_entity_ids: list[str],
        change_type: str = "modify"
    ) -> ImpactReport:
        """
        Analyze impact of changes.
        
        Considers:
        - Direct callers/callees
        - Inheritance hierarchy
        - Transitive dependencies
        """
        changed = [self.store.get_entity(eid) for eid in changed_entity_ids]
        changed = [e for e in changed if e]
        
        direct_impacts = set()
        transitive_impacts = set()
        dependency_chains = []
        
        # Risk scoring
        risk_factors = {
            'change_type': 0.3 if change_type == 'modify' else 0.5,
            'entity_count': len(changed) * 0.1,
            'depth': 0
        }
        
        for entity in changed:
            # Find direct impacts
            relations = self.store.get_relations_for_entity(entity.entity_id, 'both')
            
            for rel in relations:
                if rel.relation_type in ('calls', 'inherits_from'):
                    other_id = rel.target_id if rel.source_id == entity.entity_id else rel.source_id
                    other = self.store.get_entity(other_id)
                    
                    if other and other not in changed:
                        direct_impacts.add(other)
                        
                        # Find transitive impacts (BFS)
                        chain = self._find_transitive_impacts(other, changed_entity_ids)
                        transitive_impacts.update(chain)
                        if chain:
                            dependency_chains.append([entity.name] + [c.name for c in chain])
        
        # Calculate risk score
        risk_score = min(1.0, sum(risk_factors.values()) + len(direct_impacts) * 0.05)
        
        # Suggest tests
        suggested_tests = self._suggest_tests(changed, direct_impacts)
        
        return ImpactReport(
            changed_entities=changed,
            direct_impacts=list(direct_impacts),
            transitive_impacts=list(transitive_impacts),
            risk_score=risk_score,
            suggested_tests=suggested_tests,
            dependency_chains=dependency_chains
        )
    
    def _find_transitive_impacts(
        self,
        start_entity: Entity,
        exclude_ids: list[str],
        max_depth: int = 3
    ) -> list[Entity]:
        """Find transitive impacts via BFS."""
        impacts = []
        visited = set(exclude_ids)
        queue = deque([(start_entity, 0)])
        
        while queue:
            entity, depth = queue.popleft()
            
            if depth >= max_depth or entity.entity_id in visited:
                continue
            
            visited.add(entity.entity_id)
            
            relations = self.store.get_relations_for_entity(entity.entity_id, 'outgoing')
            for rel in relations:
                if rel.relation_type == 'calls':
                    target = self.store.get_entity(rel.target_id)
                    if target and target.entity_id not in visited:
                        impacts.append(target)
                        queue.append((target, depth + 1))
        
        return impacts
    
    def _suggest_tests(
        self,
        changed: list[Entity],
        impacted: set[Entity]
    ) -> list[str]:
        """Suggest test files to run."""
        suggestions = []
        
        # Find test entities
        all_affected = changed + list(impacted)
        
        for entity in all_affected:
            # Look for test files in same directory
            source_file = entity.source_files[0] if entity.source_files else None
            if source_file:
                test_file = source_file.replace('.py', '_test.py')
                test_file_alt = 'test_' + source_file
                suggestions.extend([test_file, test_file_alt])
        
        return list(set(suggestions))
    
    def find_orphans(self) -> list[Entity]:
        """Find entities with no relations (potential dead code)."""
        # Get all entities
        all_entities = self.store.search_entities(limit=10000)
        
        orphans = []
        for entity in all_entities:
            rels = self.store.get_relations_for_entity(entity.entity_id, 'both')
            if not rels:
                orphans.append(entity)
        
        return orphans
    
    def get_centrality_scores(self, top_n: int = 10) -> list[tuple[Entity, int]]:
        """
        Get most connected entities (simple degree centrality).
        
        High centrality = high impact potential if changed.
        """
        all_entities = self.store.search_entities(limit=10000)
        
        scores = []
        for entity in all_entities:
            rels = self.store.get_relations_for_entity(entity.entity_id, 'both')
            scores.append((entity, len(rels)))
        
        scores.sort(key=lambda x: x[1], reverse=True)
        return scores[:top_n]
```
Type: Organ
Status: PLANNED
Version: 1.0.0
Owner: '@Builder'
Layer: L3
Constraint: "Must expose NKS capabilities via MCP protocol"
Summary: "NKSMCPBridge - MCP protocol bridge for NKS"
Tags:
- nks
- mcp
- gateway## 5. BOS-URI 规范

```
# Entity Query
bos://memory/nks/query?name_pattern=extract_&type=function&limit=10

# Call Graph
bos://memory/nks/call_graph?entity_id=abc123&depth=3&direction=both

# Impact Analysis
bos://memory/nks/impact?changed_files=file1.py,file2.py

# File Architecture
bos://memory/nks/file_arch?path=organs/D-Memory/organs/nks/graph_store.py

# Graph Statistics
bos://memory/nks/stats

# Index Repository
bos://memory/nks/index?path=/path/to/repo&incremental=true
```
## 7. 测试策略

```python
# tests/unit/organs/D-Memory/nks/test_tree_sitter_extractor.py

class TestTreeSitterExtractor:
    """Test TreeSitterExtractor with various code patterns."""
    
    def test_extract_simple_class(self):
        code = """
class MyClass:
    def method(self):
        pass
"""
        extractor = TreeSitterExtractor()
        result = extractor.extract_from_file(code, "test.py", "python")
        
        assert len(result.entities) == 2  # class + method
        assert result.entities[0].properties['type'] == 'class'
    
    def test_extract_decorated_function(self):
        code = """
@property
def my_property(self):
    return self._value
"""
        result = extractor.extract_from_file(code, "test.py", "python")
        
        func = result.entities[0]
        assert 'decorators' in func.properties
        assert '@property' in func.properties['decorators']
    
    def test_extract_inheritance(self):
        code = """
class Child(BaseClass, Mixin):
    pass
"""
        result = extractor.extract_from_file(code, "test.py", "python")
        
        cls = result.entities[0]
        assert cls.properties['bases'] == ['BaseClass', 'Mixin']
        
        # Check inheritance relation
        inherits_rel = [r for r in result.relations if r.relation_type == 'inherits_from']
        assert len(inherits_rel) == 2

# tests/unit/organs/D-Memory/nks/test_graph_query_engine.py

class TestGraphQueryEngine:
    """Test graph query capabilities."""
    
    def test_find_paths(self):
        # Setup test graph
        store = GraphStore(":memory:")
        engine = GraphQueryEngine(store)
        
        # Create entities and relations
        # ... setup code ...
        
        paths = engine.find_paths("A", "D", max_depth=3)
        assert len(paths) > 0
    
    def test_analyze_impact(self):
        store = GraphStore(":memory:")
        engine = GraphQueryEngine(store)
        
        # Setup: A -> B -> C (call chain)
        # ... setup code ...
        
        report = engine.analyze_impact(["A"])
        assert len(report.direct_impacts) == 1  # B
        assert len(report.transitive_impacts) == 1  # C
```

---

**设计完成时间**: 2026-03-05
**评审状态**: 待评审
**下一步**: 实现 Phase 1 - Tree-sitter 集成
