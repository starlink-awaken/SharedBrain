from __future__ import annotations

import importlib.util

from organs.D_Memory.organs.nks.tree_sitter_extractor import TreeSitterExtractor


def _has_python_tree_sitter() -> bool:
    return (
        importlib.util.find_spec("tree_sitter") is not None
        and importlib.util.find_spec("tree_sitter_python") is not None
    )


def test_extractor_initialization():
    extractor = TreeSitterExtractor(languages=["python"])
    if _has_python_tree_sitter():
        assert "python" in extractor._parsers
    else:
        assert "python" not in extractor._parsers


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
    derived_id = next(e.entity_id for e in result.entities if e.name == "Derived")

    if _has_python_tree_sitter():
        assert result.metadata["extraction_method"] == "tree_sitter"
        assert len(result.relations) == 1
        rel = result.relations[0]
        assert rel.relation_type == "inherits_from"
        assert rel.source_id == derived_id
        assert rel.target_id == "Base"  # Temporary name-based ID if not resolved
    else:
        assert result.metadata["extraction_method"] == "fallback_regex"
        assert result.relations == []
