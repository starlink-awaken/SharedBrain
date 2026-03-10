import pytest
from organs.D_Memory.organs.nks.tree_sitter_extractor import TreeSitterExtractor

def test_extractor_initialization():
    extractor = TreeSitterExtractor(languages=["python"])
    # If python parser is loaded, _parsers should have 'python'
    assert "python" in extractor._parsers

def test_python_extraction():
    extractor = TreeSitterExtractor(languages=["python"])
    code = """
class MyClass:
    def my_method(self):
        print("hello")

def my_function():
    pass
"""
    result = extractor.extract(code, language="python")
    assert result.success
    entities = [e.name for e in result.entities]
    assert "MyClass" in entities
    assert "my_method" in entities
    assert "my_function" in entities
    
    kinds = [e.properties["type"] for e in result.entities]
    assert "class" in kinds
    assert "function" in kinds

def test_python_inheritance_extraction():
    extractor = TreeSitterExtractor(languages=["python"])
    code = """
class Base:
    pass

class Derived(Base):
    pass
"""
    result = extractor.extract(code, language="python")
    assert result.success
    assert result.metadata["extraction_method"] == "tree_sitter"
    
    # Verify relations
    assert len(result.relations) == 1
    rel = result.relations[0]
    assert rel.relation_type == "inherits_from"
    
    # Find IDs
    base_id = next(e.entity_id for e in result.entities if e.name == "Base")
    derived_id = next(e.entity_id for e in result.entities if e.name == "Derived")
    
    assert rel.source_id == derived_id
    assert rel.target_id == "Base" # Currently target_id is the name string if not resolved
