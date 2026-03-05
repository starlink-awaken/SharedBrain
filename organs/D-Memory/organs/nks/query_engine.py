"""
---
Type: Organ
Status: ACTIVE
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
from __future__ import annotations

import sqlite3
import sys
import time
from collections import deque
from dataclasses import dataclass, field
from pathlib import Path as P
from typing import Any

sys.path.insert(0, str(P(__file__).parent.parent.parent.parent.parent / "nucleus" / "Z-Microkernel" / "organs"))

from base_membrane import BaseMembrane

# Import GraphStore types
from graph_store import Entity, GraphStore, Relation


@dataclass
class PathNode:
    """A node in a traversal path with full context."""

    entity: Entity
    edge: Relation | None = None  # Edge used to reach this node (None for start)
    depth: int = 0


@dataclass
class PathResult:
    """Result of a path finding query."""

    nodes: list[PathNode] = field(default_factory=list)
    total_weight: float = 0.0
    path_length: int = 0

    def to_entity_ids(self) -> list[str]:
        """Convert path to list of entity IDs."""
        return [node.entity.entity_id for node in self.nodes]

    def to_names(self) -> list[str]:
        """Convert path to list of entity names."""
        return [node.entity.name for node in self.nodes]


@dataclass
class CallGraphNode:
    """A node in a call graph with connectivity metadata."""

    entity: Entity
    callers: list[str] = field(default_factory=list)  # IDs of entities calling this
    callees: list[str] = field(default_factory=list)  # IDs of entities called by this
    depth: int = 0


@dataclass
class CentralityScore:
    """Centrality metrics for an entity."""

    entity_id: str
    entity_name: str
    degree_centrality: float = 0.0  # Normalized by max possible degree
    in_degree: int = 0
    out_degree: int = 0
    total_degree: int = 0


class GraphQueryEngine(BaseMembrane):
    """
    GraphQueryEngine - Advanced graph query capabilities on relational storage.

    Implements graph algorithms (BFS, centrality analysis) on top of
    SQLite-based GraphStore. Optimized for code analysis use cases:
    - Path finding between entities
    - Call graph generation
    - Dead code detection (orphan finding)
    - Impact analysis (centrality)
    """

    def __init__(self, graph_store: GraphStore):
        """
        Initialize GraphQueryEngine.

        Args:
            graph_store: GraphStore instance for data access
        """
        metadata_path = "organs/D-Memory/organs/nks/query_engine.py"
        super().__init__(metadata_path=metadata_path)

        self._store = graph_store
        
        # Centrality cache for performance optimization
        self._centrality_cache: dict[str, CentralityScore] = {}
        self._centrality_cache_timestamp: float = 0
        self._centrality_cache_ttl: float = 300  # 5 minutes
        
        self._deduct_metabolic_tax(amount=3.0)

    # === Path Finding ===

    def find_paths(
        self,
        source_id: str,
        target_id: str,
        max_depth: int = 5,
        relation_types: list[str] | None = None,
        max_paths: int = 10,
    ) -> list[PathResult]:
        """
        Find paths between two entities using BFS.

        Args:
            source_id: Starting entity ID
            target_id: Target entity ID
            max_depth: Maximum search depth (default 5)
            relation_types: Optional list of relation types to follow
            max_paths: Maximum number of paths to return

        Returns:
            List of PathResult objects, sorted by path length

        Raises:
            ValueError: If source or target entity doesn't exist
        """
        # Validate entities exist
        source = self._store.get_entity(source_id)
        if not source:
            raise ValueError(f"Source entity not found: {source_id}")

        target = self._store.get_entity(target_id)
        if not target:
            raise ValueError(f"Target entity not found: {target_id}")

        # BFS with path tracking
        results: list[PathResult] = []
        visited: set[str] = set()

        # Queue holds: (current_entity_id, path_so_far)
        queue: deque[tuple[str, list[PathNode]]] = deque()
        queue.append((source_id, [PathNode(entity=source, depth=0)]))

        while queue and len(results) < max_paths:
            current_id, path = queue.popleft()
            current_depth = len(path) - 1

            if current_depth >= max_depth:
                continue

            if current_id in visited:
                continue

            visited.add(current_id)

            # Get outgoing relations
            relations = self._store.get_relations_for_entity(current_id, direction="outgoing")

            for rel in relations:
                # Filter by relation type if specified
                if relation_types and rel.relation_type not in relation_types:
                    continue

                next_id = rel.target_id

                # Get target entity
                next_entity = self._store.get_entity(next_id)
                if not next_entity:
                    continue

                new_path = path + [PathNode(entity=next_entity, edge=rel, depth=current_depth + 1)]

                if next_id == target_id:
                    # Found a path
                    total_weight = sum(
                        node.edge.confidence if node.edge else 1.0 for node in new_path[1:]
                    )
                    results.append(
                        PathResult(
                            nodes=new_path,
                            total_weight=total_weight,
                            path_length=len(new_path) - 1,
                        )
                    )
                else:
                    # Continue BFS
                    queue.append((next_id, new_path))

        # Sort by path length, then by confidence (descending)
        results.sort(key=lambda p: (p.path_length, -p.total_weight))

        self._deduct_metabolic_tax(amount=0.5 * len(results))
        return results[:max_paths]

    def find_shortest_path(
        self,
        source_id: str,
        target_id: str,
        max_depth: int = 10,
        relation_types: list[str] | None = None,
    ) -> PathResult | None:
        """
        Find the shortest path between two entities (BFS).

        Args:
            source_id: Starting entity ID
            target_id: Target entity ID
            max_depth: Maximum search depth
            relation_types: Optional list of relation types to follow

        Returns:
            PathResult with shortest path, or None if no path found
        """
        paths = self.find_paths(
            source_id=source_id,
            target_id=target_id,
            max_depth=max_depth,
            relation_types=relation_types,
            max_paths=1,
        )
        return paths[0] if paths else None

    # === Call Graph Generation ===

    def get_call_graph(
        self,
        function_id: str,
        depth: int = 2,
        direction: str = "both",
        relation_types: list[str] | None = None,
    ) -> dict[str, CallGraphNode]:
        """
        Generate a call graph centered on a function.

        Args:
            function_id: Center function entity ID
            depth: How many levels to traverse (default 2)
            direction: 'incoming' (callers), 'outgoing' (callees), or 'both'
            relation_types: Relation types to follow (default: calls, calls_async)

        Returns:
            Dictionary mapping entity_id -> CallGraphNode

        Raises:
            ValueError: If function entity doesn't exist
        """
        # Default call relation types for code analysis
        if relation_types is None:
            relation_types = ["calls", "calls_async", "invokes"]

        center = self._store.get_entity(function_id)
        if not center:
            raise ValueError(f"Function entity not found: {function_id}")

        # Result storage
        graph: dict[str, CallGraphNode] = {}
        graph[function_id] = CallGraphNode(entity=center, depth=0)

        # BFS traversal
        visited: set[str] = {function_id}
        queue: deque[tuple[str, int]] = deque([(function_id, 0)])

        while queue:
            current_id, current_depth = queue.popleft()

            if current_depth >= depth:
                continue

            current_node = graph[current_id]

            # Get relations based on direction
            if direction in ("outgoing", "both"):
                outgoing = self._store.get_relations_for_entity(current_id, direction="outgoing")
                for rel in outgoing:
                    if rel.relation_type not in relation_types:
                        continue

                    target_id = rel.target_id
                    current_node.callees.append(target_id)

                    if target_id not in visited:
                        visited.add(target_id)
                        target_entity = self._store.get_entity(target_id)
                        if target_entity:
                            graph[target_id] = CallGraphNode(
                                entity=target_entity, depth=current_depth + 1
                            )
                            queue.append((target_id, current_depth + 1))

            if direction in ("incoming", "both"):
                incoming = self._store.get_relations_for_entity(current_id, direction="incoming")
                for rel in incoming:
                    if rel.relation_type not in relation_types:
                        continue

                    source_id = rel.source_id
                    current_node.callers.append(source_id)

                    if source_id not in visited:
                        visited.add(source_id)
                        source_entity = self._store.get_entity(source_id)
                        if source_entity:
                            graph[source_id] = CallGraphNode(
                                entity=source_entity, depth=current_depth + 1
                            )
                            queue.append((source_id, current_depth + 1))

        self._deduct_metabolic_tax(amount=0.3 * len(graph))
        return graph

    def get_call_chain(
        self,
        caller_id: str,
        callee_id: str,
        max_depth: int = 10,
    ) -> list[str] | None:
        """
        Find a direct call chain from caller to callee.

        Args:
            caller_id: Starting function ID
            callee_id: Target function ID
            max_depth: Maximum search depth

        Returns:
            List of entity IDs forming the call chain, or None
        """
        path = self.find_shortest_path(
            source_id=caller_id,
            target_id=callee_id,
            max_depth=max_depth,
            relation_types=["calls", "calls_async", "invokes"],
        )
        return path.to_entity_ids() if path else None

    # === Dead Code Detection ===

    def find_orphans(
        self,
        entity_types: list[str] | None = None,
        exclude_patterns: list[str] | None = None,
    ) -> list[Entity]:
        """
        Find entities with no relations (orphans / dead code).

        Args:
            entity_types: Optional filter for entity types (e.g., ['function', 'class'])
            exclude_patterns: Optional name patterns to exclude (e.g., ['__init__'])

        Returns:
            List of orphaned entities
        """
        orphans: list[Entity] = []

        # Get all entities (using search without filter to get all)
        all_entities = self._store.search_entities(name_pattern="%", limit=100000)

        for entity in all_entities:
            # Filter by entity type if specified
            if entity_types:
                entity_type = entity.properties.get("type", "")
                if entity_type not in entity_types:
                    continue

            # Exclude patterns
            if exclude_patterns:
                should_exclude = any(
                    pattern in entity.name for pattern in exclude_patterns
                )
                if should_exclude:
                    continue

            # Check for any relations
            relations = self._store.get_relations_for_entity(entity.entity_id, direction="both")

            if not relations:
                orphans.append(entity)

        self._deduct_metabolic_tax(amount=0.2 * len(orphans))
        return orphans

    def find_leaf_functions(self) -> list[Entity]:
        """
        Find functions that call nothing (leaf nodes).

        Returns:
            List of leaf function entities
        """
        leaves: list[Entity] = []

        # Search for functions
        functions = self._store.search_entities(
            property_filter={"type": "function"}, limit=100000
        )

        for func in functions:
            outgoing = self._store.get_relations_for_entity(
                func.entity_id, direction="outgoing"
            )
            # Filter to only call-type relations
            call_relations = [
                r for r in outgoing if r.relation_type in ("calls", "calls_async", "invokes")
            ]

            if not call_relations:
                leaves.append(func)

        return leaves

    def find_entry_points(self) -> list[Entity]:
        """
        Find functions with no callers (entry points / roots).

        Returns:
            List of entry point entities
        """
        entries: list[Entity] = []

        functions = self._store.search_entities(
            property_filter={"type": "function"}, limit=100000
        )

        for func in functions:
            incoming = self._store.get_relations_for_entity(
                func.entity_id, direction="incoming"
            )
            # Filter to only call-type relations
            call_relations = [
                r for r in incoming if r.relation_type in ("calls", "calls_async", "invokes")
            ]

            if not call_relations:
                entries.append(func)

        return entries

    # === Centrality Analysis ===

    def _is_centrality_cache_valid(self) -> bool:
        """Check if the centrality cache is still valid (not expired)."""
        if not self._centrality_cache:
            return False
        return (time.time() - self._centrality_cache_timestamp) < self._centrality_cache_ttl

    def _get_cached_centrality_scores(self, top_n: int) -> list[CentralityScore]:
        """Get centrality scores from cache, sorted and limited to top_n."""
        sorted_scores = sorted(
            self._centrality_cache.values(),
            key=lambda s: s.total_degree,
            reverse=True
        )
        return sorted_scores[:top_n]

    def _update_centrality_cache(self, scores: list[CentralityScore]) -> None:
        """Update the centrality cache with new scores."""
        self._centrality_cache = {score.entity_id: score for score in scores}
        self._centrality_cache_timestamp = time.time()

    def _calculate_centrality_optimized(
        self,
        entity_types: list[str] | None = None
    ) -> list[CentralityScore]:
        """
        Optimized centrality calculation using aggregated SQL query.
        
        Instead of N+1 queries (one per entity), uses a single query to get
        all degree counts, dramatically improving performance.
        
        Args:
            entity_types: Optional filter for entity types
            
        Returns:
            List of CentralityScore for all entities
        """
        # Build the optimized query using a single aggregation
        # This replaces N+1 queries with just 1 query
        query = """
            SELECT 
                e.entity_id,
                e.name,
                COALESCE(out_counts.out_degree, 0) as out_degree,
                COALESCE(in_counts.in_degree, 0) as in_degree
            FROM entities e
            LEFT JOIN (
                SELECT source_id, COUNT(*) as out_degree
                FROM relations
                WHERE is_canonical = 1
                GROUP BY source_id
            ) out_counts ON e.entity_id = out_counts.source_id
            LEFT JOIN (
                SELECT target_id, COUNT(*) as in_degree
                FROM relations
                WHERE is_canonical = 1
                GROUP BY target_id
            ) in_counts ON e.entity_id = in_counts.target_id
            WHERE e.is_canonical = 1
        """
        
        params: list[Any] = []
        
        # Add entity type filter if specified
        if entity_types:
            # Build json_extract conditions for each type
            type_conditions = " OR ".join(
                ["json_extract(e.properties, '$.type') = ?"] * len(entity_types)
            )
            query += f" AND ({type_conditions})"
            params.extend(entity_types)
        
        # Execute the optimized query
        scores: list[CentralityScore] = []
        try:
            with self._store._get_connection() as conn:
                rows = conn.execute(query, params).fetchall()
                
                total_entities = len(rows)
                max_possible = max(total_entities - 1, 1)
                
                for row in rows:
                    entity_id = row['entity_id']
                    entity_name = row['name']
                    out_degree = row['out_degree']
                    in_degree = row['in_degree']
                    total_degree = in_degree + out_degree
                    
                    # Normalize by max possible degree
                    normalized_degree = total_degree / max_possible
                    
                    scores.append(CentralityScore(
                        entity_id=entity_id,
                        entity_name=entity_name,
                        degree_centrality=normalized_degree,
                        in_degree=in_degree,
                        out_degree=out_degree,
                        total_degree=total_degree,
                    ))
        except sqlite3.Error as e:
            # Fall back to basic implementation if query fails
            self._audit_log(
                action="centrality_calculation_fallback",
                target="query_engine",
                details={"error": str(e)}
            )
            return self._calculate_centrality_fallback(entity_types)
        
        return scores

    def _calculate_centrality_fallback(
        self,
        entity_types: list[str] | None = None
    ) -> list[CentralityScore]:
        """
        Fallback centrality calculation (original implementation).
        Used when optimized query fails.
        """
        scores: list[CentralityScore] = []

        # Get all entities
        if entity_types:
            all_entities: list[Entity] = []
            for etype in entity_types:
                all_entities.extend(
                    self._store.search_entities(property_filter={"type": etype}, limit=100000)
                )
        else:
            all_entities = self._store.search_entities(name_pattern="%", limit=100000)

        max_possible = max(len(all_entities) - 1, 1)
        
        # Calculate degrees for each entity
        for entity in all_entities:
            outgoing = self._store.get_relations_for_entity(
                entity.entity_id, direction="outgoing"
            )
            incoming = self._store.get_relations_for_entity(
                entity.entity_id, direction="incoming"
            )

            in_degree = len(incoming)
            out_degree = len(outgoing)
            total_degree = in_degree + out_degree

            normalized_degree = total_degree / max_possible

            scores.append(CentralityScore(
                entity_id=entity.entity_id,
                entity_name=entity.name,
                degree_centrality=normalized_degree,
                in_degree=in_degree,
                out_degree=out_degree,
                total_degree=total_degree,
            ))

        return scores

    def get_centrality_scores(
        self,
        top_n: int = 50,
        entity_types: list[str] | None = None,
        use_cache: bool = True,
    ) -> list[CentralityScore]:
        """
        Calculate degree centrality for impact analysis with caching.

        Degree centrality = number of direct connections (in + out).
        Higher scores indicate more impactful/central entities.

        Args:
            top_n: Return top N results
            entity_types: Optional filter for entity types
            use_cache: Whether to use cached results if available

        Returns:
            List of CentralityScore, sorted by degree (descending)
        """
        # Check cache first (only if no entity type filter - cache is for all entities)
        if use_cache and entity_types is None and self._is_centrality_cache_valid():
            self._deduct_metabolic_tax(amount=0.05)  # Minimal tax for cache hit
            return self._get_cached_centrality_scores(top_n)

        # Use optimized calculation
        scores = self._calculate_centrality_optimized(entity_types)
        
        # Sort by total degree (descending)
        scores.sort(key=lambda s: s.total_degree, reverse=True)
        
        # Update cache (only if no entity type filter)
        if entity_types is None:
            self._update_centrality_cache(scores)

        self._deduct_metabolic_tax(amount=0.4)
        return scores[:top_n]

    def update_centrality_for_entity(self, entity_id: str) -> CentralityScore | None:
        """
        Update centrality for a single entity (after graph changes).
        More efficient than full recalculation.
        
        Args:
            entity_id: Entity ID to update
            
        Returns:
            Updated CentralityScore or None if entity not found
        """
        entity = self._store.get_entity(entity_id)
        if not entity:
            return None
        
        # Get relations for this entity
        outgoing = self._store.get_relations_for_entity(entity_id, direction="outgoing")
        incoming = self._store.get_relations_for_entity(entity_id, direction="incoming")
        
        in_degree = len(incoming)
        out_degree = len(outgoing)
        total_degree = in_degree + out_degree
        
        # Get total entity count for normalization
        stats = self._store.get_graph_stats()
        total_entities = stats.get("canonical_entities", 1)
        max_possible = max(total_entities - 1, 1)
        normalized_degree = total_degree / max_possible
        
        score = CentralityScore(
            entity_id=entity_id,
            entity_name=entity.name,
            degree_centrality=normalized_degree,
            in_degree=in_degree,
            out_degree=out_degree,
            total_degree=total_degree,
        )
        
        # Update cache if valid
        if self._centrality_cache:
            self._centrality_cache[entity_id] = score
        
        self._deduct_metabolic_tax(amount=0.1)
        return score

    def invalidate_centrality_cache(self) -> None:
        """Invalidate cache when graph changes."""
        self._centrality_cache.clear()
        self._centrality_cache_timestamp = 0
        self._audit_log(
            action="centrality_cache_invalidate",
            target="query_engine",
            details={}
        )

    def precompute_centrality(self) -> list[CentralityScore]:
        """
        Precompute and store centrality scores in cache.
        Useful for mostly-static codebases.
        
        Forces a full recalculation and updates the cache.
        
        Returns:
            List of all centrality scores
        """
        scores = self._calculate_centrality_optimized()
        scores.sort(key=lambda s: s.total_degree, reverse=True)
        self._update_centrality_cache(scores)
        
        self._audit_log(
            action="centrality_precompute",
            target="query_engine",
            details={"entity_count": len(scores)}
        )
        
        return scores

    def get_most_connected(
        self,
        top_n: int = 10,
        use_cache: bool = True,
    ) -> list[CentralityScore]:
        """
        Get the most connected entities in the graph.

        Args:
            top_n: Number of results to return
            use_cache: Whether to use cached results if available

        Returns:
            List of top connected entities with scores
        """
        return self.get_centrality_scores(top_n=top_n, use_cache=use_cache)

    # === Advanced Queries ===

    def find_cycles(
        self,
        start_id: str,
        max_depth: int = 10,
        relation_types: list[str] | None = None,
    ) -> list[PathResult]:
        """
        Find cyclic dependencies starting from an entity.

        Args:
            start_id: Starting entity ID
            max_depth: Maximum search depth
            relation_types: Optional relation type filter

        Returns:
            List of cyclic paths (each path ends where it starts)
        """
        start = self._store.get_entity(start_id)
        if not start:
            raise ValueError(f"Start entity not found: {start_id}")

        cycles: list[PathResult] = []

        # DFS with cycle detection
        def dfs(current_id: str, path: list[PathNode], visited: set[str]):
            if len(path) > max_depth:
                return

            relations = self._store.get_relations_for_entity(current_id, direction="outgoing")

            for rel in relations:
                if relation_types and rel.relation_type not in relation_types:
                    continue

                target_id = rel.target_id

                if target_id == start_id and len(path) > 1:
                    # Found a cycle back to start
                    target_entity = self._store.get_entity(target_id)
                    if target_entity:
                        cycle_path = path + [
                            PathNode(
                                entity=target_entity, edge=rel, depth=len(path)
                            )
                        ]
                        total_weight = sum(
                            node.edge.confidence if node.edge else 1.0
                            for node in cycle_path[1:]
                        )
                        cycles.append(
                            PathResult(
                                nodes=cycle_path,
                                total_weight=total_weight,
                                path_length=len(cycle_path) - 1,
                            )
                        )
                elif target_id not in visited:
                    target_entity = self._store.get_entity(target_id)
                    if target_entity:
                        new_visited = visited | {target_id}
                        new_path = path + [
                            PathNode(
                                entity=target_entity, edge=rel, depth=len(path)
                            )
                        ]
                        dfs(target_id, new_path, new_visited)

        dfs(start_id, [PathNode(entity=start, depth=0)], {start_id})

        # Sort by length (shorter cycles are usually more important)
        cycles.sort(key=lambda c: c.path_length)

        return cycles

    def get_neighbors(
        self,
        entity_id: str,
        direction: str = "both",
        relation_types: list[str] | None = None,
    ) -> list[tuple[Entity, Relation]]:
        """
        Get immediate neighbors of an entity.

        Args:
            entity_id: Center entity ID
            direction: 'incoming', 'outgoing', or 'both'
            relation_types: Optional relation type filter

        Returns:
            List of (entity, relation) tuples
        """
        center = self._store.get_entity(entity_id)
        if not center:
            raise ValueError(f"Entity not found: {entity_id}")

        results: list[tuple[Entity, Relation]] = []

        relations = self._store.get_relations_for_entity(entity_id, direction=direction)

        for rel in relations:
            if relation_types and rel.relation_type not in relation_types:
                continue

            if direction == "outgoing" or (
                direction == "both" and rel.source_id == entity_id
            ):
                target = self._store.get_entity(rel.target_id)
                if target:
                    results.append((target, rel))
            elif direction == "incoming" or (
                direction == "both" and rel.target_id == entity_id
            ):
                source = self._store.get_entity(rel.source_id)
                if source:
                    results.append((source, rel))

        return results

    def get_common_neighbors(
        self,
        entity_id1: str,
        entity_id2: str,
    ) -> list[Entity]:
        """
        Find common neighbors between two entities (potential coupling).

        Args:
            entity_id1: First entity ID
            entity_id2: Second entity ID

        Returns:
            List of common neighbor entities
        """
        neighbors1 = self.get_neighbors(entity_id1, direction="both")
        neighbors2 = self.get_neighbors(entity_id2, direction="both")

        ids1 = {e.entity_id for e, _ in neighbors1}
        ids2 = {e.entity_id for e, _ in neighbors2}

        common_ids = ids1 & ids2

        return [e for e, _ in neighbors1 if e.entity_id in common_ids]

    # === Utility Methods ===

    def ping(self) -> bool:
        """Health check for GraphQueryEngine."""
        try:
            stats = self._store.get_graph_stats()
            return stats is not None
        except Exception:
            return False

    def get_stats(
        self,
        use_cache: bool = True,
    ) -> dict[str, Any]:
        """
        Get query engine statistics.

        Args:
            use_cache: Whether to use cached centrality scores if available

        Returns:
            Dictionary with graph stats and derived metrics
        """
        base_stats = self._store.get_graph_stats()

        # Calculate additional metrics
        orphans = self.find_orphans()
        leaves = self.find_leaf_functions()
        entries = self.find_entry_points()

        top_connected = self.get_centrality_scores(top_n=5, use_cache=use_cache)

        return {
            **base_stats,
            "orphan_count": len(orphans),
            "leaf_function_count": len(leaves),
            "entry_point_count": len(entries),
            "top_connected": [
                {"name": s.entity_name, "degree": s.total_degree} for s in top_connected
            ],
            "centrality_cache_valid": self._is_centrality_cache_valid(),
            "centrality_cache_size": len(self._centrality_cache),
        }

    def export_subgraph(
        self,
        center_id: str,
        depth: int = 2,
        direction: str = "both",
    ) -> dict[str, Any]:
        """
        Export a subgraph centered on an entity.

        Args:
            center_id: Center entity ID
            depth: Traversal depth
            direction: Relation direction

        Returns:
            Dictionary with 'nodes' and 'edges' lists
        """
        center = self._store.get_entity(center_id)
        if not center:
            raise ValueError(f"Center entity not found: {center_id}")

        nodes: dict[str, Entity] = {center_id: center}
        edges: list[Relation] = []

        visited: set[str] = {center_id}
        queue: deque[tuple[str, int]] = deque([(center_id, 0)])

        while queue:
            current_id, current_depth = queue.popleft()

            if current_depth >= depth:
                continue

            relations = self._store.get_relations_for_entity(current_id, direction=direction)

            for rel in relations:
                edges.append(rel)

                if direction in ("outgoing", "both"):
                    target = self._store.get_entity(rel.target_id)
                    if target and rel.target_id not in visited:
                        visited.add(rel.target_id)
                        nodes[rel.target_id] = target
                        queue.append((rel.target_id, current_depth + 1))

                if direction in ("incoming", "both"):
                    source = self._store.get_entity(rel.source_id)
                    if source and rel.source_id not in visited:
                        visited.add(rel.source_id)
                        nodes[rel.source_id] = source
                        queue.append((rel.source_id, current_depth + 1))

        return {
            "nodes": [
                {
                    "id": e.entity_id,
                    "name": e.name,
                    "type": e.properties.get("type", "unknown"),
                }
                for e in nodes.values()
            ],
            "edges": [
                {
                    "source": r.source_id,
                    "target": r.target_id,
                    "type": r.relation_type,
                    "confidence": r.confidence,
                }
                for r in edges
            ],
        }
