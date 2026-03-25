"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
import pytest
import os
import sqlite3
from organs.D_Memory.organs.ontology_store import OntologyStore

@pytest.fixture
def store(tmp_path):
    db_path = tmp_path / "ontology.db"
    return OntologyStore(db_path=str(db_path))

def test_register_and_get_concept(store):
    """Verify registration and retrieval of an ontology concept."""
    concept = {
        "@context": "https://bos.io/context",
        "@id": "bos:Organ",
        "@type": "rdfs:Class",
        "label": "System Organ",
        "description": "A functional unit of B-OS."
    }
    
    # 1. Register
    success = store.register_concept(concept)
    assert success is True
    
    # 2. Retrieve
    retrieved = store.get_concept("bos:Organ")
    assert retrieved["label"] == "System Organ"
    assert retrieved["@id"] == "bos:Organ"

def test_get_non_existent_concept(store):
    """Verify that retrieval returns None for non-existent concepts."""
    assert store.get_concept("bos:Unknown") is None

def test_list_all_concepts(store):
    """Verify listing all registered concepts."""
    store.register_concept({"@id": "bos:A", "label": "A"})
    store.register_concept({"@id": "bos:B", "label": "B"})
    
    concepts = store.list_concepts()
    assert len(concepts) == 2
    ids = [c["@id"] for c in concepts]
    assert "bos:A" in ids
    assert "bos:B" in ids

def test_register_concept_missing_id(store):
    """Verify that registration fails if @id is missing."""
    success = store.register_concept({"label": "No ID"})
    assert success is False
