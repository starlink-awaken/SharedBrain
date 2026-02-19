"""
LinearRAG Core Engine
Location: 08-infrastructure/02-systems/memory/linear_rag_core.py
Description: Implements Tri-Graph indexing and semantic propagation (Draft).

@semantic-binding-layer: EvolutionaryOpenness
@binding-type: instantiation
@binding-confidence: 0.85
"""

import re
from pathlib import Path
from typing import Dict, List, Set, Any

class LinearRAG:
    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        self.entity_map = {} # Entity -> Set[FilePaths]
        self.tri_graph = {}  # In-memory graph structure

    def extract_entities(self, text: str) -> Set[str]:
        """Lightweight entity extraction using pattern matching."""
        # Focus on capitalized terms or specific LCI patterns like [[...]]
        entities = set(re.findall(r"\[\[(.*?)(?:\|.*?)?\]\]", text))
        # Add simple capitalized entities as fallback
        named_entities = set(re.findall(r"\b[A-Z][a-z]{2,}\b", text))
        return entities.union(named_entities)

    def index_fragment(self, file_path: str, content: str):
        """Indexes a document fragment into the Tri-Graph."""
        entities = self.extract_entities(content)
        for ent in entities:
            if ent not in self.entity_map:
                self.entity_map[ent] = set()
            self.entity_map[ent].add(file_path)

    def spread_activation(self, seed_entities: Set[str], depth: int = 1) -> Set[str]:
        """Simulates semantic propagation to find related entities."""
        activated = copy.deepcopy(seed_entities)
        # Propagation logic to be implemented in Phase 2
        return activated

import copy
