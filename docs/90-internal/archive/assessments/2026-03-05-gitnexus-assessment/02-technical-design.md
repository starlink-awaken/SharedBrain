---
Type: Technical Design
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Date: 2026-03-05
Authority: docs/AGENTS.md
---

# Enhanced NKS 技术设计方案

## 1. 设计目标

将 B-OS NKS 从当前的 Regex-based 基础系统升级为 AST-aware 智能知识图谱，达到与 GitNexus 同等能力水平，同时保持架构一致性和 B-OS 原生特性。

---

## 2. 核心组件设计

### 2.1 TreeSitterExtractor

```python
"""
---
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
- multi-language
---
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from typing import Any, Optional

# Tree-sitter imports (optional dependency)
try:
    from tree_sitter import Language, Parser, Tree, Node
    TREE_SITTER_AVAILABLE = True
except ImportError:
    TREE_SITTER_AVAILABLE = False

# Inject nucleus paths
import sys
from pathlib import Path as P
sys.path.insert(0, str(P(__file__).parent.parent.parent.parent.parent / "nucleus" / "Z-Microkernel" / "organs"))

from base_membrane import BaseMembrane
from .graph_store import CandidateEntity, CandidateRelation
from .code_extractor import CodeExtractor  # Fallback


@dataclass
class ASTNode:
    """Represents an AST node with semantic information."""
    node_type: str
    name: str
    start_line: int
    end_line: int
    properties: dict[str, Any] = field(default_factory=dict)
    children: list[ASTNode] = field(default_factory=list)


@dataclass
class ExtractionContext:
    """Context for extraction operations."""
    language: str
    source_file: str
    imports: dict[str, str] = field(default_factory=dict)  # alias -> module
    current_scope: list[str] = field(default_factory=list)


class TreeSitterExtractor(BaseMembrane):
    """
    AST-based code extraction using Tree-sitter.
    
    Features:
    - 100% syntactically accurate parsing
    - Multi-language support (Python, JS/TS, Rust, Go)
    - Incremental parsing for large files
    - Graceful fallback to regex for unsupported languages
    
    Architecture:
    - Parser pool for performance
    - Lazy language loading
    - Caching for repeated extractions
    """
    
    # Language bindings (loaded on demand)
    _LANGUAGE_BINDINGS: dict[str, Any] = {}
    _PARSER_POOL: dict[str, Parser] = {}
    
    SUPPORTED_LANGUAGES = {
        'python': {
            'module': 'tree_sitter_python',
            'extensions': ['.py'],
            'entity_types': {
                'class_definition': 'class',
                'function_definition': 'function',
                'import_statement': 'import',
                'import_from_statement': 'import_from',
            }
        },
        'javascript': {
            'module': 'tree_sitter_javascript',
            'extensions': ['.js', '.jsx'],
            'entity_types': {
                'class_declaration': 'class',
                'function_declaration': 'function',
                'arrow_function': 'function',
                'method_definition': 'method',
                'import_statement': 'import',
            }
        },
        'typescript': {
            'module': 'tree_sitter_typescript',
            'extensions': ['.ts', '.tsx'],
            'entity_types': {
                'class_declaration': 'class',
                'function_declaration': 'function',
                'interface_declaration': 'interface',
                'type_alias_declaration': 'type',
                'import_statement': 'import',
            }
        },
    }
    
    def __init__(self):
        """Initialize TreeSitterExtractor."""
        metadata_path = "organs/D-Memory/organs/nks/tree_sitter_extractor.py"
        super().__init__(metadata_path=metadata_path)
        
        self._regex_fallback = CodeExtractor()
        self._deduct_metabolic_tax(amount=5.0)
    
    def _get_parser(self, language: str) -> Optional[Parser]:
        """Get or create parser for language."""
        if not TREE_SITTER_AVAILABLE:
            return None
            
        if language in self._PARSER_POOL:
            return self._PARSER_POOL[language]
        
        if language not in self.SUPPORTED_LANGUAGES:
            return None
        
        try:
            lang_config = self.SUPPORTED_LANGUAGES[language]
            module_name = lang_config['module']
            
            # Dynamic import
            lang_module = __import__(module_name)
            language_obj = Language(lang_module.language(), language)
            
            parser = Parser()
            parser.set_language(language_obj)
            
            self._PARSER_POOL[language] = parser
            return parser
            
        except Exception as e:
            self.logger.warning(f"Failed to load parser for {language}: {e}")
            return None
    
    def extract_from_file(
        self,
        content: str,
        source_file: str,
        language: Optional[str] = None
    ) -> CodeExtractionResult:
        """
        Extract entities from source file.
        
        Strategy:
        1. Detect language from extension if not provided
        2. Try Tree-sitter if available
        3. Fall back to regex extractor
        """
        # Language detection
        if language is None:
            language = self._detect_language(source_file)
        
        # Try Tree-sitter
        parser = self._get_parser(language)
        if parser and TREE_SITTER_AVAILABLE:
            try:
                return self._extract_with_treesitter(content, source_file, language, parser)
            except Exception as e:
                self.logger.warning(f"Tree-sitter extraction failed, falling back to regex: {e}")
        
        # Fallback to regex
        return self._regex_fallback.extract_from_python(content, source_file)
    
    def _detect_language(self, source_file: str) -> str:
        """Detect language from file extension."""
        ext = P(source_file).suffix.lower()
        
        for lang, config in self.SUPPORTED_LANGUAGES.items():
            if ext in config['extensions']:
                return lang
        
        return 'python'  # Default
    
    def _extract_with_treesitter(
        self,
        content: str,
        source_file: str,
        language: str,
        parser: Parser
    ) -> CodeExtractionResult:
        """Extract using Tree-sitter AST."""
        tree = parser.parse(content.encode('utf-8'))
        context = ExtractionContext(language=language, source_file=source_file)
        
        result = CodeExtractionResult()
        entities: dict[str, CandidateEntity] = {}
        
        # Walk AST
        self._walk_ast(tree.root_node, context, entities, result)
        
        result.entities = list(entities.values())
        return result
    
    def _walk_ast(
        self,
        node: Node,
        context: ExtractionContext,
        entities: dict[str, CandidateEntity],
        result: CodeExtractionResult,
        depth: int = 0
    ) -> None:
        """Recursively walk AST and extract entities."""
        lang_config = self.SUPPORTED_LANGUAGES.get(context.language, {})
        entity_types = lang_config.get('entity_types', {})
        
        # Check if this node is an entity
        if node.type in entity_types:
            entity_type = entity_types[node.type]
            entity = self._extract_entity(node, entity_type, context)
            
            if entity:
                entities[entity.entity_id] = entity
                
                # Extract relations
                relations = self._extract_relations(node, entity, entities, context)
                result.relations.extend(relations)
        
        # Process imports for cross-file resolution
        if node.type in ('import_statement', 'import_from_statement'):
            self._process_import(node, context)
        
        # Recurse into children
        for child in node.children:
            self._walk_ast(child, context, entities, result, depth + 1)
    
    def _extract_entity(
        self,
        node: Node,
        entity_type: str,
        context: ExtractionContext
    ) -> Optional[CandidateEntity]:
        """Extract entity from AST node."""
        # Get name
        name_node = self._find_child_by_field(node, 'name')
        if not name_node:
            return None
        
        name = name_node.text.decode('utf-8')
        qualified_name = '.'.join(context.current_scope + [name])
        
        # Generate entity ID
        entity_id = self._generate_entity_id(qualified_name, context.source_file)
        
        # Extract properties
        properties = {
            'type': entity_type,
            'start_line': node.start_point[0],
            'end_line': node.end_point[0],
        }
        
        # Type-specific extraction
        if entity_type == 'class':
            properties['bases'] = self._extract_bases(node)
            properties['methods'] = self._extract_methods(node)
            properties['decorators'] = self._extract_decorators(node)
        
        elif entity_type == 'function':
            properties['parameters'] = self._extract_parameters(node)
            properties['return_type'] = self._extract_return_type(node)
            properties['decorators'] = self._extract_decorators(node)
            properties['is_async'] = self._is_async_function(node)
        
        # Extract docstring
        properties['docstring'] = self._extract_docstring(node)
        
        return CandidateEntity(
            entity_id=entity_id,
            name=qualified_name,
            properties=properties,
            source_file=context.source_file
        )
    
    def _extract_relations(
        self,
        node: Node,
        entity: CandidateEntity,
        entities: dict[str, CandidateEntity],
        context: ExtractionContext
    ) -> list[CandidateRelation]:
        """Extract relations for an entity."""
        relations = []
        
        # Inheritance relations
        if entity.properties.get('type') == 'class':
            for base in entity.properties.get('bases', []):
                base_id = self._generate_entity_id(base, context.source_file)
                relations.append(CandidateRelation(
                    source_id=entity.entity_id,
                    target_id=base_id,
                    relation_type='inherits_from',
                    properties={},
                    source_file=context.source_file
                ))
        
        # Call relations (from function body)
        if entity.properties.get('type') == 'function':
            calls = self._extract_function_calls(node)
            for called_name in calls:
                called_id = self._generate_entity_id(called_name, context.source_file)
                if called_id in entities:
                    relations.append(CandidateRelation(
                        source_id=entity.entity_id,
                        target_id=called_id,
                        relation_type='calls',
                        properties={},
                        source_file=context.source_file
                    ))
        
        return relations
    
    # Helper methods
    def _find_child_by_field(self, node: Node, field: str) -> Optional[Node]:
        """Find child node by field name."""
        for child in node.children:
            if child.type == field or child.type == 'identifier':
                return child
        return None
    
    def _generate_entity_id(self, name: str, source_file: str) -> str:
        """Generate unique entity ID."""
        input_str = f"{source_file}:{name}"
        return hashlib.sha256(input_str.encode()).hexdigest()[:16]
    
    def _extract_bases(self, node: Node) -> list[str]:
        """Extract base classes."""
        bases = []
        for child in node.children:
            if child.type == 'argument_list' or child.type == 'base_list':
                for base in child.children:
                    if base.type in ('identifier', 'attribute'):
                        bases.append(base.text.decode('utf-8'))
        return bases
    
    def _extract_methods(self, node: Node) -> list[str]:
        """Extract method names from class."""
        methods = []
        for child in node.children:
            if child.type == 'block' or child.type == 'suite':
                for sub in child.children:
                    if sub.type == 'function_definition':
                        name_node = self._find_child_by_field(sub, 'name')
                        if name_node:
                            methods.append(name_node.text.decode('utf-8'))
        return methods
    
    def _extract_decorators(self, node: Node) -> list[str]:
        """Extract decorator names."""
        decorators = []
        for child in node.children:
            if child.type == 'decorator':
                dec_text = child.text.decode('utf-8').strip()
                decorators.append(dec_text)
        return decorators
    
    def _extract_parameters(self, node: Node) -> list[dict]:
        """Extract function parameters."""
        params = []
        for child in node.children:
            if child.type == 'parameters':
                for param in child.children:
                    if param.type in ('identifier', 'typed_parameter', 'default_parameter'):
                        params.append({
                            'name': param.text.decode('utf-8'),
                            'type': param.type
                        })
        return params
    
    def _extract_return_type(self, node: Node) -> Optional[str]:
        """Extract return type annotation."""
        for child in node.children:
            if child.type == 'type':
                return child.text.decode('utf-8')
        return None
    
    def _is_async_function(self, node: Node) -> bool:
        """Check if function is async."""
        for child in node.children:
            if child.type == 'async':
                return True
        return False
    
    def _extract_docstring(self, node: Node) -> Optional[str]:
        """Extract docstring from entity."""
        for child in node.children:
            if child.type == 'block' or child.type == 'suite':
                for sub in child.children:
                    if sub.type == 'expression_statement':
                        for ssub in sub.children:
                            if ssub.type == 'string':
                                return ssub.text.decode('utf-8').strip('"\'')
        return None
    
    def _extract_function_calls(self, node: Node) -> list[str]:
        """Extract function calls from function body."""
        calls = []
        
        def visit(n: Node):
            if n.type == 'call':
                func_node = n.child_by_field_name('function')
                if func_node:
                    calls.append(func_node.text.decode('utf-8'))
            for child in n.children:
                visit(child)
        
        visit(node)
        return list(set(calls))  # Deduplicate
    
    def _process_import(self, node: Node, context: ExtractionContext) -> None:
        """Process import statement for cross-file resolution."""
        # Store import mapping for later resolution
        pass  # Implementation depends on module resolution strategy
    
    def ping(self) -> bool:
        """Health check."""
        return TREE_SITTER_AVAILABLE
```

---

## 3. Query Engine 设计

```python
"""
---
Type: Organ
Status: PLANNED
Version: 1.0.0
Owner: '@Builder'
Layer: L3
Constraint: "Must support complex graph traversal on SQLite"
Summary: "GraphQueryEngine - Advanced graph queries on relational storage"
Tags:
- nks
- query-engine
- graph-traversal
---
"""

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

---

## 4. MCP 桥接设计

```python
"""
---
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
- gateway
---
"""

import json
from typing import Any

# Inject nucleus paths
import sys
from pathlib import Path as P
sys.path.insert(0, str(P(__file__).parent.parent.parent.parent / "nucleus" / "Z-Microkernel" / "organs"))

from base_membrane import BaseMembrane


class NKSMCPBridge(BaseMembrane):
    """
    Bridge NKS to MCP protocol.
    
    Exposes NKS capabilities as MCP tools for Agent consumption.
    """
    
    TOOLS = [
        {
            "name": "nks_query_entity",
            "description": "Search for entities in the knowledge graph by name or properties",
            "parameters": {
                "name_pattern": {
                    "type": "string",
                    "description": "SQL LIKE pattern for entity name search"
                },
                "entity_type": {
                    "type": "string",
                    "description": "Filter by entity type (class, function, etc.)",
                    "optional": True
                },
                "limit": {
                    "type": "integer",
                    "description": "Maximum number of results",
                    "default": 10
                }
            }
        },
        {
            "name": "nks_get_call_graph",
            "description": "Get the call graph for a function (what it calls and what calls it)",
            "parameters": {
                "function_name": {
                    "type": "string",
                    "description": "Name of the function to analyze"
                },
                "depth": {
                    "type": "integer",
                    "description": "How deep to traverse the call chain",
                    "default": 3
                },
                "direction": {
                    "type": "string",
                    "description": "Which direction to traverse: 'downstream' (calls), 'upstream' (callers), 'both'",
                    "default": "both"
                }
            }
        },
        {
            "name": "nks_analyze_change_impact",
            "description": "Analyze the impact of proposed code changes on the codebase",
            "parameters": {
                "changed_files": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "List of file paths that will be changed"
                },
                "change_description": {
                    "type": "string",
                    "description": "Description of the planned changes"
                }
            }
        },
        {
            "name": "nks_get_file_architecture",
            "description": "Get a summary of a file's architecture (classes, functions, imports)",
            "parameters": {
                "file_path": {
                    "type": "string",
                    "description": "Path to the source file"
                }
            }
        },
        {
            "name": "nks_find_related_entities",
            "description": "Find entities related to a given entity",
            "parameters": {
                "entity_name": {
                    "type": "string",
                    "description": "Name of the entity"
                },
                "relation_types": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Types of relations to follow (calls, inherits_from, imports, etc.)",
                    "optional": True
                }
            }
        }
    ]
    
    def __init__(self, graph_store, query_engine):
        super().__init__(metadata_path="organs/D-Gateway/organs/nks_mcp_bridge.py")
        self.store = graph_store
        self.engine = query_engine
        self._deduct_metabolic_tax(amount=3.0)
    
    def get_tool_definitions(self) -> list[dict]:
        """Return MCP tool definitions."""
        return self.TOOLS
    
    def execute_tool(self, tool_name: str, parameters: dict) -> dict:
        """Execute an MCP tool."""
        self._deduct_metabolic_tax(amount=2.0)
        
        handlers = {
            'nks_query_entity': self._handle_query_entity,
            'nks_get_call_graph': self._handle_get_call_graph,
            'nks_analyze_change_impact': self._handle_analyze_impact,
            'nks_get_file_architecture': self._handle_file_architecture,
            'nks_find_related_entities': self._handle_find_related,
        }
        
        handler = handlers.get(tool_name)
        if not handler:
            return {"error": f"Unknown tool: {tool_name}"}
        
        try:
            return handler(parameters)
        except Exception as e:
            return {"error": str(e)}
    
    def _handle_query_entity(self, params: dict) -> dict:
        """Handle entity query."""
        name_pattern = params.get('name_pattern', '%')
        entity_type = params.get('entity_type')
        limit = params.get('limit', 10)
        
        property_filter = {}
        if entity_type:
            property_filter['type'] = entity_type
        
        entities = self.store.search_entities(
            name_pattern=f"%{name_pattern}%",
            property_filter=property_filter if property_filter else None,
            limit=limit
        )
        
        return {
            "count": len(entities),
            "entities": [
                {
                    "id": e.entity_id,
                    "name": e.name,
                    "type": e.properties.get('type'),
                    "source_files": e.source_files
                }
                for e in entities
            ]
        }
    
    def _handle_get_call_graph(self, params: dict) -> dict:
        """Handle call graph request."""
        function_name = params['function_name']
        depth = params.get('depth', 3)
        direction = params.get('direction', 'both')
        
        # Find entity
        entity = self.store.find_entity_by_name(function_name)
        if not entity:
            return {"error": f"Function not found: {function_name}"}
        
        graph = self.engine.get_call_graph(
            entity.entity_id,
            depth=depth,
            direction=direction
        )
        
        return {
            "function": function_name,
            "nodes_count": len(graph['nodes']),
            "edges_count": len(graph['edges']),
            "graph": graph
        }
    
    def _handle_analyze_impact(self, params: dict) -> dict:
        """Handle impact analysis."""
        changed_files = params.get('changed_files', [])
        change_description = params.get('change_description', '')
        
        # Find entities in changed files
        changed_entities = []
        for file in changed_files:
            candidates = self.store.get_candidate_entities(source_file=file)
            for c in candidates:
                entity = self.store.find_entity_by_name(c.name)
                if entity:
                    changed_entities.append(entity.entity_id)
        
        if not changed_entities:
            return {
                "warning": "No entities found in changed files",
                "changed_files": changed_files
            }
        
        report = self.engine.analyze_impact(changed_entities)
        
        return {
            "risk_score": report.risk_score,
            "changed_entities": [e.name for e in report.changed_entities],
            "direct_impacts": [e.name for e in report.direct_impacts],
            "transitive_impacts": [e.name for e in report.transitive_impacts],
            "suggested_tests": report.suggested_tests,
            "dependency_chains": report.dependency_chains
        }
    
    def _handle_file_architecture(self, params: dict) -> dict:
        """Handle file architecture request."""
        file_path = params['file_path']
        
        # Get candidate entities for file
        candidates = self.store.get_candidate_entities(source_file=file_path)
        
        classes = []
        functions = []
        imports = []
        
        for c in candidates:
            entity_type = c.properties.get('type')
            if entity_type == 'class':
                classes.append({
                    "name": c.name,
                    "bases": c.properties.get('bases', []),
                    "methods": c.properties.get('methods', [])
                })
            elif entity_type == 'function':
                functions.append({
                    "name": c.name,
                    "parameters": c.properties.get('parameters', []),
                    "async": c.properties.get('is_async', False)
                })
            elif entity_type in ('import', 'import_from'):
                imports.append(c.name)
        
        return {
            "file": file_path,
            "summary": {
                "classes": len(classes),
                "functions": len(functions),
                "imports": len(imports)
            },
            "classes": classes,
            "functions": functions,
            "imports": imports
        }
    
    def _handle_find_related(self, params: dict) -> dict:
        """Handle related entities request."""
        entity_name = params['entity_name']
        relation_types = params.get('relation_types')
        
        entity = self.store.find_entity_by_name(entity_name)
        if not entity:
            return {"error": f"Entity not found: {entity_name}"}
        
        relations = self.store.get_relations_for_entity(entity.entity_id, 'both')
        
        if relation_types:
            relations = [r for r in relations if r.relation_type in relation_types]
        
        related = []
        for rel in relations:
            other_id = rel.target_id if rel.source_id == entity.entity_id else rel.source_id
            other = self.store.get_entity(other_id)
            if other:
                related.append({
                    "entity": other.name,
                    "relation_type": rel.relation_type,
                    "direction": "outgoing" if rel.source_id == entity.entity_id else "incoming"
                })
        
        return {
            "entity": entity_name,
            "related_count": len(related),
            "related": related
        }
```

---

## 5. BOS-URI 规范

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

---

## 6. 依赖管理

### 6.1 requirements/memory.txt 更新

```
# Core
networkx>=3.0

# Tree-sitter (optional but recommended)
tree-sitter>=0.20.0
tree-sitter-python>=0.20.0
tree-sitter-javascript>=0.20.0
tree-sitter-typescript>=0.20.0

# Fallback: regex-based extraction works without tree-sitter
```

### 6.2 可选依赖策略

```python
# In code:
try:
    from tree_sitter import Parser
    TREE_SITTER_AVAILABLE = True
except ImportError:
    TREE_SITTER_AVAILABLE = False
    logger.warning("Tree-sitter not available, using regex fallback")
```

---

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
