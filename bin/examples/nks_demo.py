#!/usr/bin/env python3
"""
NKS Demo - Enhanced Neural Knowledge System

Demonstrates the complete NKS workflow:
1. AST-based code extraction
2. Knowledge graph construction
3. Graph queries and analysis
4. Impact analysis
5. MCP bridge integration

Usage:
    python3 bin/examples/nks_demo.py
"""

from __future__ import annotations

import hashlib
import os
import sys
import tempfile
import time
from pathlib import Path

# =============================================================================
# Setup paths for B-OS imports
# =============================================================================
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / "nucleus" / "Z-Microkernel" / "organs"))
sys.path.insert(0, str(PROJECT_ROOT / "organs" / "D-Memory" / "organs" / "nks"))
sys.path.insert(0, str(PROJECT_ROOT / "organs" / "D-Gateway" / "organs"))

# =============================================================================
# Import NKS components
# =============================================================================
def import_nks_components():
    """Import NKS components with proper package context."""
    try:
        import importlib.util
        from types import ModuleType
        
        nks_path = PROJECT_ROOT / "organs" / "D-Memory" / "organs" / "nks"
        gateway_path = PROJECT_ROOT / "organs" / "D-Gateway" / "organs"
        
        # Create package structure to support relative imports
        # Create 'nks' package
        nks_pkg = ModuleType("nks")
        nks_pkg.__path__ = [str(nks_path)]
        sys.modules["nks"] = nks_pkg
        
        # Create parent packages
        organs_pkg = ModuleType("organs")
        sys.modules["organs"] = organs_pkg
        
        d_memory_pkg = ModuleType("organs.D_Memory")
        d_memory_pkg.__path__ = [str(PROJECT_ROOT / "organs" / "D-Memory" / "organs")]
        sys.modules["organs.D_Memory"] = d_memory_pkg
        
        d_memory_organs = ModuleType("organs.D_Memory.organs")
        d_memory_organs.__path__ = [str(PROJECT_ROOT / "organs" / "D-Memory" / "organs")]
        sys.modules["organs.D_Memory.organs"] = d_memory_organs
        
        d_gateway_organs = ModuleType("organs.D_Gateway")
        d_gateway_organs.__path__ = [str(PROJECT_ROOT / "organs" / "D-Gateway")]
        sys.modules["organs.D_Gateway"] = d_gateway_organs
        
        d_gateway_organs_organs = ModuleType("organs.D_Gateway.organs")
        d_gateway_organs_organs.__path__ = [str(gateway_path)]
        sys.modules["organs.D_Gateway.organs"] = d_gateway_organs_organs
        
        # Helper to load module from path
        def load_module(path, name, package=None):
            spec = importlib.util.spec_from_file_location(name, str(path), submodule_search_locations=None)
            mod = importlib.util.module_from_spec(spec)
            if package:
                mod.__package__ = package
            sys.modules[name] = mod
            spec.loader.exec_module(mod)
            return mod
        
        # Load base_membrane first (dependency for all)
        base_membrane_path = PROJECT_ROOT / "nucleus" / "Z-Microkernel" / "organs" / "base_membrane.py"
        if base_membrane_path.exists():
            base_mod = load_module(base_membrane_path, "base_membrane")
        
        # Load graph_store
        gs_mod = load_module(nks_path / "graph_store.py", "nks.graph_store", "nks")
        
        # Load tree_sitter_extractor (depends on graph_store)
        ts_mod = load_module(nks_path / "tree_sitter_extractor.py", "nks.tree_sitter_extractor", "nks")
        
        # Load query_engine
        query_mod = load_module(nks_path / "query_engine.py", "nks.query_engine", "nks")
        
        # Load impact_analyzer
        impact_mod = load_module(nks_path / "impact_analyzer.py", "nks.impact_analyzer", "nks")
        
        # Load graphusion_engine
        fusion_mod = load_module(nks_path / "graphusion_engine.py", "nks.graphusion_engine", "nks")
        
        # Load nks_mcp_bridge
        mcp_mod = load_module(gateway_path / "nks_mcp_bridge.py", "organs.D_Gateway.organs.nks_mcp_bridge", "organs.D_Gateway.organs")
        
        return {
            'TreeSitterExtractor': ts_mod.TreeSitterExtractor,
            'TreeSitterExtractionResult': ts_mod.TreeSitterExtractionResult,
            'GraphStore': gs_mod.GraphStore,
            'Entity': gs_mod.Entity,
            'Relation': gs_mod.Relation,
            'CandidateEntity': gs_mod.CandidateEntity,
            'CandidateRelation': gs_mod.CandidateRelation,
            'GraphQueryEngine': query_mod.GraphQueryEngine,
            'PathResult': query_mod.PathResult,
            'CallGraphNode': query_mod.CallGraphNode,
            'ImpactAnalyzer': impact_mod.ImpactAnalyzer,
            'ImpactReport': impact_mod.ImpactReport,
            'GraphusionEngine': fusion_mod.GraphusionEngine,
            'NKSMCPBridge': mcp_mod.NKSMCPBridge,
        }
    except Exception as e:
        print(f"⚠️  Failed to import NKS components: {e}")
        import traceback
        traceback.print_exc()
        return None

# Try to import components
_nks_components = import_nks_components()
NKS_AVAILABLE = _nks_components is not None

if NKS_AVAILABLE:
    TreeSitterExtractor = _nks_components['TreeSitterExtractor']
    TreeSitterExtractionResult = _nks_components['TreeSitterExtractionResult']
    GraphStore = _nks_components['GraphStore']
    Entity = _nks_components['Entity']
    Relation = _nks_components['Relation']
    CandidateEntity = _nks_components['CandidateEntity']
    CandidateRelation = _nks_components['CandidateRelation']
    GraphQueryEngine = _nks_components['GraphQueryEngine']
    PathResult = _nks_components['PathResult']
    CallGraphNode = _nks_components['CallGraphNode']
    ImpactAnalyzer = _nks_components['ImpactAnalyzer']
    ImpactReport = _nks_components['ImpactReport']
    GraphusionEngine = _nks_components['GraphusionEngine']
    NKSMCPBridge = _nks_components['NKSMCPBridge']


# =============================================================================
# Demo Data - Real B-OS Code Examples
# =============================================================================

SAMPLE_BASE_MEMBRANE = '''
"""
BaseMembrane - Core security and auditing layer for all organs.
"""
import os
import subprocess
from typing import Any, Optional

class BaseMembrane(object):
    """Base class providing membrane protection for organ operations."""
    
    def __init__(self, metadata_path):
        self.metadata_path = metadata_path
        self._init_audit_hooks()
    
    def _init_audit_hooks(self):
        """Initialize security audit hooks."""
        pass
    
    def _deduct_metabolic_tax(self, amount):
        """Deduct energy units for operations."""
        pass
    
    def _constraint_check(self, operation):
        """Check if operation is allowed by constraints."""
        return True
    
    def ping(self):
        """Health check - must be implemented by subclasses."""
        raise NotImplementedError("Subclasses must implement ping()")
    
    def execute_system_call(self, cmd):
        """Execute a system call with auditing."""
        self._constraint_check("system_call")
        return self._run_subprocess(cmd)
    
    def _run_subprocess(self, cmd):
        """Internal method to run subprocess."""
        proc = subprocess.run(cmd, capture_output=True, text=True)
        return proc.returncode, proc.stdout, proc.stderr

class SecureMembrane(BaseMembrane):
    """Extended membrane with enhanced security."""
    
    def __init__(self, metadata_path, security_level):
        super(SecureMembrane, self).__init__(metadata_path)
        self.security_level = security_level
    
    def validate_access(self, resource):
        """Validate access to a resource."""
        return self._check_permissions(resource)
    
    def _check_permissions(self, resource):
        """Check permissions for resource access."""
        return True
'''

SAMPLE_COGNITIVE_BUS = '''
"""
CognitiveBus - Semantic CPU for reasoning and thought processing.
"""
import json

class CognitiveBus(object):
    """Semantic CPU - routes reasoning requests based on active persona."""
    
    MODES = ["Possession", "Self"]
    PERSONAS = ["@Builder", "@Devil", "@Sage", "@Keeper", "@Board"]
    
    def __init__(self, mode="Self"):
        self.mode = mode
        self.active_persona = "@Builder"
        self._history = []
    
    def think(self, prompt, context=None):
        """Process a thought through the cognitive bus."""
        self._validate_mode()
        
        if self.active_persona == "@Builder":
            return self._builder_think(prompt, context)
        elif self.active_persona == "@Devil":
            return self._devil_think(prompt, context)
        else:
            return self._default_think(prompt, context)
    
    def _validate_mode(self):
        """Validate current operating mode."""
        if self.mode not in self.MODES:
            raise ValueError("Invalid mode")
    
    def _builder_think(self, prompt, context):
        """Builder persona - constructive problem solving."""
        return {
            "persona": "@Builder",
            "result": "Building solution",
            "confidence": 0.85
        }
    
    def _devil_think(self, prompt, context):
        """Devil persona - critical analysis."""
        return {
            "persona": "@Devil",
            "result": "Critiquing",
            "risks_identified": []
        }
    
    def _default_think(self, prompt, context):
        """Default thinking mode."""
        return {"result": prompt, "confidence": 0.5}
    
    def switch_persona(self, persona):
        """Switch active persona."""
        if persona in self.PERSONAS:
            self.active_persona = persona
            self._history.append({"action": "switch_persona", "to": persona})
    
    def scribe(self, content, format="markdown"):
        """Format content for output."""
        if format == "json":
            return json.dumps({"content": content})
        return "# " + content
    
    def distill(self, content, max_length=100):
        """Summarize content to max_length."""
        if len(content) <= max_length:
            return content
        return content[:max_length-3] + "..."

class HybridCognitiveBus(CognitiveBus):
    """Hybrid cognitive bus with LLM integration."""
    
    def __init__(self, mode="Self", use_llm=False):
        super(HybridCognitiveBus, self).__init__(mode)
        self.use_llm = use_llm
        self.llm_client = None
    
    def think(self, prompt, context=None):
        """Enhanced thinking with optional LLM."""
        if self.use_llm and self.llm_client:
            return self._llm_think(prompt, context)
        return super(HybridCognitiveBus, self).think(prompt, context)
    
    def _llm_think(self, prompt, context):
        """Use LLM for thinking."""
        return {"result": "LLM response", "source": "llm"}
'''

SAMPLE_CAPABILITY_REGISTRY = '''
"""
CapabilityRegistry - Dynamic worker capability registration.
"""

class WorkerCapability(object):
    """Worker capability definition."""
    
    def __init__(self, name, cost_class, eu_budget, capabilities):
        self.name = name
        self.cost_class = cost_class
        self.eu_budget = eu_budget
        self.capabilities = capabilities

class CapabilityRegistry(object):
    """Registry for worker capabilities and task matching."""
    
    def __init__(self):
        self._workers = {}
        self._metrics = {}
    
    def register(self, worker_id, capability):
        """Register a worker with capabilities."""
        self._workers[worker_id] = capability
        self._metrics[worker_id] = {"tasks_completed": 0, "avg_latency": 0.0}
        self._log_registration(worker_id)
        return True
    
    def _log_registration(self, worker_id):
        """Log worker registration."""
        pass
    
    def discover(self, required_capabilities):
        """Discover workers matching required capabilities."""
        matches = []
        for worker_id, cap in self._workers.items():
            if self._match_capabilities(cap.capabilities, required_capabilities):
                matches.append(worker_id)
        return matches
    
    def _match_capabilities(self, available, required):
        """Check if available capabilities match required."""
        return all(req in available for req in required)
    
    def get_worker_metrics(self, worker_id):
        """Get metrics for a worker."""
        return self._metrics.get(worker_id, {})
    
    def update_metrics(self, worker_id, task_latency):
        """Update worker metrics after task completion."""
        if worker_id in self._metrics:
            m = self._metrics[worker_id]
            m["tasks_completed"] += 1
            n = m["tasks_completed"]
            m["avg_latency"] = (m["avg_latency"] * (n-1) + task_latency) / n
    
    def get_all_capabilities(self):
        """Get all unique capabilities in registry."""
        caps = set()
        for cap in self._workers.values():
            caps.update(cap.capabilities)
        return caps

class AdvancedCapabilityRegistry(CapabilityRegistry):
    """Advanced registry with load balancing."""
    
    def __init__(self):
        super(AdvancedCapabilityRegistry, self).__init__()
        self._load_balancer = None
    
    def find_best_worker(self, required_capabilities):
        """Find the best worker for a task."""
        matches = self.discover(required_capabilities)
        if not matches:
            return None
        return self._select_least_loaded(matches)
    
    def _select_least_loaded(self, matches):
        """Select worker with least load."""
        return matches[0]
    
    def get_cluster_health(self):
        """Get health status of all workers."""
        return {"total": len(self._workers), "healthy": len(self._workers)}

class WorkerPoolManager(object):
    """Manages a pool of workers."""
    
    def __init__(self, registry):
        self.registry = registry
        self._active_workers = set()
    
    def activate_worker(self, worker_id):
        """Activate a worker for task processing."""
        self._active_workers.add(worker_id)
        self._notify_activation(worker_id)
        return True
    
    def _notify_activation(self, worker_id):
        """Notify system of worker activation."""
        pass
    
    def deactivate_worker(self, worker_id):
        """Deactivate a worker."""
        self._active_workers.discard(worker_id)
        return True
    
    def get_active_workers(self):
        """Get list of active workers."""
        return list(self._active_workers)
    
    def process_task(self, task, worker_id):
        """Process a task with a specific worker."""
        if worker_id not in self._active_workers:
            return None
        return self._execute_task(task, worker_id)
    
    def _execute_task(self, task, worker_id):
        """Execute task internally."""
        return {"task": task, "worker": worker_id}
'''


# =============================================================================
# Demo Helper Functions
# =============================================================================

def print_section(title: str) -> None:
    """Print a formatted section header."""
    print(f"\n{'=' * 70}")
    print(f"  {title}")
    print(f"{'=' * 70}\n")


def print_subsection(title: str) -> None:
    """Print a subsection header."""
    print(f"\n--- {title} ---")


def print_metric(name: str, value: Any, unit: str = "") -> None:
    """Print a metric with formatting."""
    unit_str = f" {unit}" if unit else ""
    print(f"  • {name}: {value}{unit_str}")


def timing_decorator(func):
    """Decorator to time function execution."""
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed = time.perf_counter() - start
        print(f"  ⏱️  Execution time: {elapsed*1000:.2f}ms")
        return result
    return wrapper


# =============================================================================
# Demo Scenarios
# =============================================================================

class NKSDemo:
    """Enhanced NKS System Demo."""
    
    def __init__(self):
        self.temp_dir = tempfile.mkdtemp(prefix="nks_demo_")
        self.db_path = Path(self.temp_dir) / "nks_graph.db"
        
        # Initialize components
        self.extractor = TreeSitterExtractor()
        self.graph_store = GraphStore(db_path=str(self.db_path))
        self.fusion_engine = GraphusionEngine(self.graph_store)
        self.query_engine = GraphQueryEngine(self.graph_store)
        self.impact_analyzer = ImpactAnalyzer(graph_store=self.graph_store)
        self.mcp_bridge = NKSMCPBridge(
            graph_store=self.graph_store,
            query_engine=self.query_engine,
            impact_analyzer=self.impact_analyzer
        )
        
        self.extraction_results: list[TreeSitterExtractionResult] = []
        print(f"🚀 NKS Demo initialized")
        print(f"   Database: {self.db_path}")
        print(f"   Tree-sitter available: {self.extractor._parsers != {}}")
    
    @timing_decorator
    def demo_1_extraction(self) -> None:
        """Demo 1: Extract knowledge from B-OS source files."""
        print_section("DEMO 1: AST-Based Code Extraction")
        
        samples = [
            ("BaseMembrane", SAMPLE_BASE_MEMBRANE, "nucleus/Z-Microkernel/organs/base_membrane.py"),
            ("CognitiveBus", SAMPLE_COGNITIVE_BUS, "nucleus/Z-Microkernel/organs/cognitive_bus.py"),
            ("CapabilityRegistry", SAMPLE_CAPABILITY_REGISTRY, "nucleus/Z-Microkernel/organs/capability_registry.py"),
        ]
        
        total_entities = 0
        total_relations = 0
        
        for name, content, path in samples:
            print_subsection(f"Extracting from {name}")
            
            result = self.extractor.extract_from_file(content, path, "python")
            self.extraction_results.append(result)
            
            print(f"  📄 File: {path}")
            print(f"  🔧 Extraction method: {result.metadata.get('extraction_method', 'unknown')}")
            print_metric("Entities found", len(result.entities))
            print_metric("Relations found", len(result.relations))
            
            # Show extracted entities
            if result.entities:
                print("  📋 Entities:")
                for entity in result.entities[:5]:  # Show first 5
                    entity_type = entity.properties.get("type", "unknown")
                    print(f"     - {entity.name} ({entity_type})")
                if len(result.entities) > 5:
                    print(f"     ... and {len(result.entities) - 5} more")
            
            # Show relations
            if result.relations:
                print("  🔗 Relations:")
                for rel in result.relations[:5]:
                    print(f"     - {rel.source_id} --[{rel.relation_type}]--> {rel.target_id}")
                if len(result.relations) > 5:
                    print(f"     ... and {len(result.relations) - 5} more")
            
            total_entities += len(result.entities)
            total_relations += len(result.relations)
        
        print(f"\n📊 Total extraction summary:")
        print_metric("Total entities", total_entities)
        print_metric("Total relations", total_relations)
    
    @timing_decorator
    def demo_2_build_graph(self) -> None:
        """Demo 2: Build knowledge graph from extracted entities."""
        print_section("DEMO 2: Knowledge Graph Construction")
        
        # Store candidates and build canonical graph
        entity_count = 0
        relation_count = 0
        
        for result in self.extraction_results:
            # Store candidate entities
            for candidate in result.entities:
                self.graph_store.add_candidate_entity(candidate)
                entity_count += 1
            
            # Store candidate relations
            for relation in result.relations:
                self.graph_store.add_candidate_relation(relation)
                relation_count += 1
        
        print(f"  📥 Stored {entity_count} candidate entities")
        print(f"  📥 Stored {relation_count} candidate relations")
        
        # Run fusion to create canonical graph
        print_subsection("Running Graph Fusion")
        fusion_result = self.fusion_engine.fuse()
        
        print(f"  🔥 Fusion complete:")
        print_metric("Entities created", fusion_result.entities_created)
        print_metric("Entities merged", fusion_result.entities_merged)
        print_metric("Relations created", fusion_result.relations_created)
        print_metric("Relations merged", fusion_result.relations_merged)
        print_metric("Conflicts resolved", fusion_result.conflicts_resolved)
        print_metric("Duration", f"{fusion_result.duration_seconds:.3f}", "seconds")
        
        # Add synthetic function entities and call relations for better demo
        print_subsection("Adding Synthetic Function Call Graph")
        self._add_synthetic_call_graph()
        
        # Show graph stats
        stats = self.graph_store.get_graph_stats()
        print(f"\n  📈 Graph statistics:")
        print_metric("Canonical entities", stats.get("canonical_entities", 0))
        print_metric("Canonical relations", stats.get("canonical_relations", 0))
        print_metric("Candidate entities", stats.get("candidate_entities", 0))
        print_metric("Candidate relations", stats.get("candidate_relations", 0))
    
    def _add_synthetic_call_graph(self) -> None:
        """Add synthetic function entities and call relations for demo purposes."""
        # Create function entities that call each other
        functions = [
            ("main", {"type": "function", "line_number": 1}),
            ("process_request", {"type": "function", "line_number": 10}),
            ("validate_input", {"type": "function", "line_number": 20}),
            ("query_database", {"type": "function", "line_number": 30}),
            ("format_response", {"type": "function", "line_number": 40}),
            ("log_activity", {"type": "function", "line_number": 50}),
            ("cleanup", {"type": "function", "line_number": 60}),
        ]
        
        # Add entities
        entity_map = {}
        for name, props in functions:
            entity_id = hashlib.sha256(name.encode()).hexdigest()[:16]
            entity = Entity(
                entity_id=entity_id,
                name=name,
                properties=props,
                source_files=["synthetic/demo.py"],
                is_canonical=True
            )
            self.graph_store.add_entity(entity)
            entity_map[name] = entity_id
        
        # Create call relations: main -> process_request -> [validate_input, query_database]
        # process_request -> format_response -> log_activity
        # cleanup called by main
        call_chains = [
            ("main", "process_request"),
            ("main", "cleanup"),
            ("process_request", "validate_input"),
            ("process_request", "query_database"),
            ("process_request", "format_response"),
            ("validate_input", "log_activity"),
            ("format_response", "log_activity"),
            ("query_database", "log_activity"),
        ]
        
        relation_count = 0
        for source_name, target_name in call_chains:
            source_id = entity_map[source_name]
            target_id = entity_map[target_name]
            rel_id = f"{source_id}_{target_id}_calls"
            
            relation = Relation(
                relation_id=rel_id,
                source_id=source_id,
                target_id=target_id,
                relation_type="calls",
                properties={},
                source_files=["synthetic/demo.py"],
                confidence=1.0,
                is_canonical=True
            )
            self.graph_store.add_relation(relation)
            relation_count += 1
        
        print(f"  📊 Added {len(functions)} synthetic functions and {relation_count} call relations")
    
    @timing_decorator
    def demo_3_queries(self) -> None:
        """Demo 3: Query the knowledge graph."""
        print_section("DEMO 3: Graph Queries & Analysis")
        
        # Get all entities for querying
        all_entities = self.graph_store.search_entities(name_pattern="%", limit=100)
        
        if len(all_entities) < 2:
            print("  ⚠️  Not enough entities in graph for complex queries")
            return
        
        # Query 1: Find all functions
        print_subsection("Query 1: Find all functions")
        functions = self.graph_store.search_entities(
            name_pattern="%",
            property_filter={"type": "function"},
            limit=50
        )
        print(f"  Found {len(functions)} functions:")
        for func in functions[:10]:
            print(f"    - {func.name}")
        
        # Query 2: Find all classes
        print_subsection("Query 2: Find all classes")
        classes = self.graph_store.search_entities(
            name_pattern="%",
            property_filter={"type": "class"},
            limit=50
        )
        print(f"  Found {len(classes)} classes:")
        for cls in classes[:10]:
            print(f"    - {cls.name}")
        
        # Query 3: Search by name pattern
        print_subsection("Query 3: Search by name pattern ('%think%')")
        think_entities = self.graph_store.search_entities(name_pattern="%think%", limit=10)
        print(f"  Found {len(think_entities)} entities matching 'think':")
        for entity in think_entities:
            print(f"    - {entity.name} ({entity.properties.get('type', 'unknown')})")
        
        # Query 4: Get most connected entities (centrality analysis)
        print_subsection("Query 4: Centrality Analysis (Most Connected)")
        centrality = self.query_engine.get_centrality_scores(top_n=5)
        print("  Top connected entities:")
        for score in centrality:
            print(f"    - {score.entity_name}: {score.total_degree} connections "
                  f"(in: {score.in_degree}, out: {score.out_degree})")
        
        # Query 5: Find orphans (dead code detection)
        print_subsection("Query 5: Dead Code Detection (Orphans)")
        orphans = self.query_engine.find_orphans(entity_types=["function", "class"])
        print(f"  Found {len(orphans)} orphaned entities:")
        for orphan in orphans[:5]:
            print(f"    - {orphan.name} ({orphan.properties.get('type', 'unknown')})")
    
    @timing_decorator
    def demo_4_call_graph(self) -> None:
        """Demo 4: Call graph analysis."""
        print_section("DEMO 4: Call Graph Analysis")
        
        # Find a good function to analyze
        functions = self.graph_store.search_entities(
            name_pattern="%",
            property_filter={"type": "function"},
            limit=50
        )
        
        if not functions:
            print("  ⚠️  No functions found for call graph analysis")
            return
        
        # Pick the first function with connections
        target_func = None
        for func in functions:
            rels = self.graph_store.get_relations_for_entity(func.entity_id, direction="both")
            if len(rels) > 0:
                target_func = func
                break
        
        if not target_func:
            target_func = functions[0]
        
        print_subsection(f"Call graph for '{target_func.name}'")
        
        try:
            # Get call graph in both directions
            call_graph = self.query_engine.get_call_graph(
                function_id=target_func.entity_id,
                depth=2,
                direction="both"
            )
            
            print(f"  📊 Call graph contains {len(call_graph)} nodes:")
            
            for node_id, node in call_graph.items():
                callers = len(node.callers)
                callees = len(node.callees)
                depth = node.depth
                indent = "  " * depth
                print(f"{indent}  {node.entity.name} (callers: {callers}, callees: {callees})")
                
                if node.callees:
                    print(f"{indent}    → calls: {', '.join(node.callees[:3])}")
                if node.callers:
                    print(f"{indent}    ← called by: {', '.join(node.callers[:3])}")
        
        except ValueError as e:
            print(f"  ⚠️  Error building call graph: {e}")
        
        # Find entry points and leaf functions
        print_subsection("Entry Points (no incoming calls)")
        entries = self.query_engine.find_entry_points()
        for entry in entries[:5]:
            print(f"    - {entry.name}")
        
        print_subsection("Leaf Functions (no outgoing calls)")
        leaves = self.query_engine.find_leaf_functions()
        for leaf in leaves[:5]:
            print(f"    - {leaf.name}")
    
    @timing_decorator
    def demo_5_impact_analysis(self) -> None:
        """Demo 5: Impact analysis of code changes."""
        print_section("DEMO 5: Change Impact Analysis")
        
        # Get entities to analyze
        all_entities = self.graph_store.search_entities(name_pattern="%", limit=100)
        
        if not all_entities:
            print("  ⚠️  No entities to analyze")
            return
        
        # Simulate changing a central entity (one with most connections)
        centrality = self.query_engine.get_centrality_scores(top_n=1)
        if centrality:
            target_id = centrality[0].entity_id
            target_name = centrality[0].entity_name
        else:
            target_id = all_entities[0].entity_id
            target_name = all_entities[0].name
        
        print_subsection(f"Analyzing impact of modifying '{target_name}'")
        
        # Analyze impact
        report = self.impact_analyzer.analyze_impact(
            changed_entity_ids=[target_id],
            change_type="modify"
        )
        
        print(f"  📊 Impact Report:")
        print_metric("Risk Score", f"{report.risk_score:.2f}")
        print_metric("Risk Level", report._get_risk_level())
        print_metric("Changed Entities", len(report.changed_entities))
        print_metric("Direct Impacts", len(report.direct_impacts))
        print_metric("Transitive Impacts", len(report.transitive_impacts))
        print_metric("Suggested Tests", len(report.suggested_tests))
        
        if report.dependency_chains:
            print(f"\n  🔗 Dependency Chains (impact propagation):")
            for chain in report.dependency_chains[:3]:
                # Try to resolve IDs to names
                names = []
                for entity_id in chain:
                    entity = self.graph_store.get_entity(entity_id)
                    names.append(entity.name if entity else entity_id[:8])
                print(f"    {' → '.join(names)}")
        
        # Also test with "delete" change type (higher risk)
        print_subsection(f"Impact if '{target_name}' was DELETED")
        delete_report = self.impact_analyzer.analyze_impact(
            changed_entity_ids=[target_id],
            change_type="delete"
        )
        print_metric("Risk Score (delete)", f"{delete_report.risk_score:.2f}")
        print_metric("Risk Level (delete)", delete_report._get_risk_level())
        
        # Print summary
        summary = self.impact_analyzer.get_impact_summary(report)
        print(f"\n  📝 Summary:\n    {report._generate_summary()}")
    
    @timing_decorator
    def demo_6_mcp_bridge(self) -> None:
        """Demo 6: MCP Bridge integration."""
        print_section("DEMO 6: MCP Bridge Integration")
        
        # Get tool definitions
        print_subsection("Available MCP Tools")
        tools = self.mcp_bridge.get_tool_definitions()
        print(f"  🔧 {len(tools)} tools available:")
        for tool in tools:
            print(f"    • {tool['name']}")
            print(f"      {tool['description'][:80]}...")
        
        # Demo tool execution
        print_subsection("Executing Tool: nks_query_entity")
        result = self.mcp_bridge.execute_tool("nks_query_entity", {
            "name_pattern": "%Base%",
            "limit": 5
        })
        
        if result.get("status") == "success":
            entities = result.get("entities", [])
            print(f"  ✅ Found {len(entities)} entities matching 'Base':")
            for entity in entities[:5]:
                print(f"    - {entity['name']} ({entity['type']})")
        else:
            print(f"  ❌ Error: {result.get('message')}")
        
        # Demo architecture tool
        print_subsection("Executing Tool: nks_get_file_architecture")
        arch_result = self.mcp_bridge.execute_tool("nks_get_file_architecture", {
            "file_path": "nucleus/Z-Microkernel/organs/base_membrane.py"
        })
        
        if arch_result.get("status") == "success":
            metrics = arch_result.get("metrics", {})
            print(f"  ✅ Architecture analysis:")
            print_metric("Entities", arch_result.get("entity_count", 0))
            print_metric("Incoming Relations", metrics.get("incoming_relations", 0))
            print_metric("Outgoing Relations", metrics.get("outgoing_relations", 0))
            print_metric("Internal Relations", metrics.get("internal_relations", 0))
            entry_points = metrics.get("entry_points", [])
            print(f"    Entry Points: {', '.join(entry_points[:3]) if entry_points else 'None'}")
        
        # Demo impact analysis via MCP
        if self.graph_store.search_entities(name_pattern="%", limit=1):
            print_subsection("Executing Tool: nks_analyze_change_impact")
            impact_result = self.mcp_bridge.execute_tool("nks_analyze_change_impact", {
                "changed_files": ["nucleus/Z-Microkernel/organs/base_membrane.py"],
                "change_description": "Modified BaseMembrane initialization"
            })
            
            if impact_result.get("status") == "success":
                summary = impact_result.get("summary", {})
                counts = impact_result.get("counts", {})
                print(f"  ✅ Impact analysis:")
                print_metric("Risk Score", summary.get("risk_score", 0))
                print_metric("Risk Level", summary.get("risk_level", "UNKNOWN"))
                print_metric("Total Impact", counts.get("total_impact", 0), "entities")
    
    @timing_decorator
    def demo_7_path_finding(self) -> None:
        """Demo 7: Path finding between entities."""
        print_section("DEMO 7: Path Finding Between Entities")
        
        # Get two entities to find paths between
        entities = self.graph_store.search_entities(name_pattern="%", limit=50)
        
        if len(entities) < 2:
            print("  ⚠️  Not enough entities for path finding")
            return
        
        # Try to find paths between different entities
        found_path = False
        
        for i, source in enumerate(entities[:10]):
            for target in entities[i+1:min(i+5, len(entities))]:
                try:
                    paths = self.query_engine.find_paths(
                        source_id=source.entity_id,
                        target_id=target.entity_id,
                        max_depth=5,
                        max_paths=3
                    )
                    
                    if paths:
                        found_path = True
                        print_subsection(f"Paths from '{source.name}' to '{target.name}'")
                        
                        for j, path in enumerate(paths[:2]):
                            names = path.to_names()
                            print(f"  Path {j+1} (length={path.path_length}, weight={path.total_weight:.2f}):")
                            print(f"    {' → '.join(names)}")
                        break
                except ValueError:
                    continue
            
            if found_path:
                break
        
        if not found_path:
            print("  ℹ️  No paths found between sampled entity pairs")
            print("  This is normal for entities in different modules")
    
    def run_all_demos(self) -> None:
        """Run all demo scenarios."""
        print("\n" + "=" * 70)
        print("  ENHANCED NEURAL KNOWLEDGE SYSTEM (NKS) DEMO")
        print("=" * 70)
        print(f"\n  Project: SharedBrain B-OS")
        print(f"  Components:")
        print(f"    • TreeSitterExtractor - AST-based code extraction")
        print(f"    • GraphStore - Persistent knowledge graph storage")
        print(f"    • GraphusionEngine - Knowledge fusion and merging")
        print(f"    • GraphQueryEngine - Advanced graph queries")
        print(f"    • ImpactAnalyzer - Change impact analysis")
        print(f"    • NKSMCPBridge - MCP protocol integration")
        
        if not NKS_AVAILABLE:
            print("\n❌ NKS components not available. Exiting.")
            return
        
        try:
            # Run all demos
            self.demo_1_extraction()
            self.demo_2_build_graph()
            self.demo_3_queries()
            self.demo_4_call_graph()
            self.demo_5_impact_analysis()
            self.demo_6_mcp_bridge()
            self.demo_7_path_finding()
            
            # Final summary
            print_section("DEMO COMPLETE")
            
            final_stats = self.graph_store.get_graph_stats()
            print("📊 Final Knowledge Graph Statistics:")
            print_metric("Canonical Entities", final_stats.get("canonical_entities", 0))
            print_metric("Canonical Relations", final_stats.get("canonical_relations", 0))
            print_metric("Candidate Entities", final_stats.get("candidate_entities", 0))
            print_metric("Candidate Relations", final_stats.get("candidate_relations", 0))
            
            print("\n✅ All NKS capabilities demonstrated successfully!")
            print("\nKey capabilities shown:")
            print("  1. ✅ AST-based code extraction (Tree-sitter)")
            print("  2. ✅ Knowledge graph construction (GraphStore + Fusion)")
            print("  3. ✅ Entity search and filtering")
            print("  4. ✅ Call graph analysis")
            print("  5. ✅ Centrality analysis (most connected entities)")
            print("  6. ✅ Dead code detection (orphans)")
            print("  7. ✅ Change impact analysis")
            print("  8. ✅ MCP bridge integration")
            print("  9. ✅ Path finding between entities")
            
        except Exception as e:
            print(f"\n❌ Demo failed with error: {e}")
            import traceback
            traceback.print_exc()
        
        finally:
            # Cleanup
            print(f"\n🧹 Cleaning up temporary directory: {self.temp_dir}")
            import shutil
            shutil.rmtree(self.temp_dir, ignore_errors=True)


# =============================================================================
# Main Entry Point
# =============================================================================

def main():
    """Main entry point for the NKS demo."""
    # Set BOS_ROOT for proper component initialization
    os.environ["BOS_ROOT"] = str(PROJECT_ROOT)
    
    demo = NKSDemo()
    demo.run_all_demos()


if __name__ == "__main__":
    main()
