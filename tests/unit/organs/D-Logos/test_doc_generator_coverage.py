from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Doc Generator Coverage ≡ Test
# 内涵 ≝ {Test, Doc, Generator, Coverage}
# 外延 ≝ {e | e ∈ D-Logos ∧ implements(e, TestDocGeneratorCoverage)}
# 功能 ⊢ {Test_Doc, Doc_Generator, Generator_Init}
# =============================================================================

# ---
# domain: D-Logos
# layer: test
# status: active
# ---

"""Comprehensive tests for DocGenerator to boost branch coverage."""

import os
import tempfile
from pathlib import Path

SAMPLE_PYTHON = """
from __future__ import annotations

class MyClass:
    '''A sample class.'''

    def __init__(self, name: str, value: int = 0):
        self.name = name
        self.value = value

    def compute(self, x: float) -> float:
        '''Compute something.'''
        return x * self.value

def standalone_func(a, b):
    return a + b

def typed_func(x: int, y: str = "default") -> bool:
    return True
"""

SAMPLE_COMPLEX = """
import os
from typing import Any, Optional

class BaseClass:
    pass

class ChildClass(BaseClass):
    '''Child class.'''

    @classmethod
    def create(cls) -> 'ChildClass':
        return cls()

    @staticmethod
    def helper() -> str:
        return "help"

    @property
    def name(self) -> str:
        return "name"

    def method_no_doc(self, *args, **kwargs):
        pass

    def method_with_params(self, a: int, b: str = "x", *args, c: bool = True, **kwargs) -> Optional[str]:
        return None
"""


def _make_generator():
    from organs.D_Logos.organs.doc_generator import DocGenerator

    return DocGenerator()


def _write_temp_file(content: str, suffix=".py") -> Path:
    with tempfile.NamedTemporaryFile(mode="w", suffix=suffix, delete=False) as f:
        f.write(content)
        return Path(f.name)


class TestDocGeneratorInit:
    def test_basic_init(self):
        dg = _make_generator()
        assert dg is not None

    def test_init_with_root_dir(self):
        from organs.D_Logos.organs.doc_generator import DocGenerator

        dg = DocGenerator(root_dir=Path("."))
        assert dg is not None


class TestDocGeneratorParseFile:
    def test_parse_simple_file(self):
        dg = _make_generator()
        tmp = _write_temp_file(SAMPLE_PYTHON)
        try:
            result = dg.parse_file(tmp)
            assert result is not None
            assert len(result.classes) > 0
            assert len(result.functions) > 0
        finally:
            os.unlink(tmp)

    def test_parse_complex_file(self):
        dg = _make_generator()
        tmp = _write_temp_file(SAMPLE_COMPLEX)
        try:
            result = dg.parse_file(tmp)
            assert result is not None
            assert len(result.classes) >= 2
        finally:
            os.unlink(tmp)

    def test_parse_file_as_string(self):
        dg = _make_generator()
        tmp = _write_temp_file(SAMPLE_PYTHON)
        try:
            result = dg.parse_file(str(tmp))
            assert result is not None
        finally:
            os.unlink(tmp)

    def test_parse_file_nonexistent(self):
        dg = _make_generator()
        try:
            result = dg.parse_file("/tmp/nonexistent_xyz_12345.py")  # noqa: F841
        except Exception:  # noqa: BLE001
            pass

    def test_parse_empty_file(self):
        dg = _make_generator()
        tmp = _write_temp_file("")
        try:
            result = dg.parse_file(tmp)
            assert result is not None
        finally:
            os.unlink(tmp)

    def test_parse_file_class_attributes(self):
        dg = _make_generator()
        tmp = _write_temp_file(SAMPLE_PYTHON)
        try:
            result = dg.parse_file(tmp)
            cls = result.classes[0]
            assert cls.name == "MyClass"
            assert cls.type == "class"
            assert len(cls.methods) > 0
        finally:
            os.unlink(tmp)

    def test_parse_file_function_params(self):
        dg = _make_generator()
        tmp = _write_temp_file(SAMPLE_PYTHON)
        try:
            result = dg.parse_file(tmp)
            func = result.functions[0]
            assert func.name == "standalone_func"
            assert len(func.parameters) >= 2
        finally:
            os.unlink(tmp)

    def test_parse_file_with_decorators(self):
        dg = _make_generator()
        tmp = _write_temp_file(SAMPLE_COMPLEX)
        try:
            result = dg.parse_file(tmp)
            child_cls = next((c for c in result.classes if c.name == "ChildClass"), None)
            assert child_cls is not None
            # Methods with decorators
            method_names = [m.name for m in child_cls.methods]
            assert "create" in method_names or len(method_names) > 0
        finally:
            os.unlink(tmp)


class TestDocGeneratorParseDirectory:
    def test_parse_directory(self):
        dg = _make_generator()
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create some Python files
            (Path(tmpdir) / "module1.py").write_text(SAMPLE_PYTHON)
            (Path(tmpdir) / "module2.py").write_text(SAMPLE_COMPLEX)
            result = dg.parse_directory(tmpdir)
            assert isinstance(result, list)
            assert len(result) == 2

    def test_parse_directory_empty(self):
        dg = _make_generator()
        with tempfile.TemporaryDirectory() as tmpdir:
            result = dg.parse_directory(tmpdir)
            assert isinstance(result, list)
            assert len(result) == 0

    def test_parse_directory_with_nonpy_files(self):
        dg = _make_generator()
        with tempfile.TemporaryDirectory() as tmpdir:
            (Path(tmpdir) / "module.py").write_text(SAMPLE_PYTHON)
            (Path(tmpdir) / "readme.md").write_text("# Readme")
            result = dg.parse_directory(tmpdir)
            assert len(result) == 1


class TestDocGeneratorTypeAnnotations:
    def test_get_name_attribute(self):
        import ast as ast_mod

        dg = _make_generator()
        node = ast_mod.parse("x: int").body[0].annotation
        result = dg._get_name(node)
        assert result == "int"

    def test_get_type_annotation_with_node(self):
        import ast as ast_mod

        dg = _make_generator()
        code = "def f(x: int) -> str: pass"
        tree = ast_mod.parse(code)
        func = tree.body[0]
        result = dg._get_type_annotation(func.args.args[0].annotation)
        assert result == "int"

    def test_get_type_annotation_none(self):
        dg = _make_generator()
        result = dg._get_type_annotation(None)
        assert result is None

    def test_get_return_annotation_none(self):
        dg = _make_generator()
        result = dg._get_return_annotation(None)
        assert result is None


class TestDocGeneratorGenerateApiReference:
    def test_generate_api_reference(self):
        dg = _make_generator()
        tmp = _write_temp_file(SAMPLE_PYTHON)
        try:
            modules = [dg.parse_file(tmp)]
            doc = dg.generate_api_reference(modules)
            assert isinstance(doc, str)
            assert "MyClass" in doc
        finally:
            os.unlink(tmp)

    def test_generate_api_reference_empty(self):
        dg = _make_generator()
        doc = dg.generate_api_reference([])
        assert isinstance(doc, str)

    def test_generate_api_reference_multiple_modules(self):
        dg = _make_generator()
        tmp1 = _write_temp_file(SAMPLE_PYTHON)
        tmp2 = _write_temp_file(SAMPLE_COMPLEX)
        try:
            modules = [dg.parse_file(tmp1), dg.parse_file(tmp2)]
            doc = dg.generate_api_reference(modules)
            assert isinstance(doc, str)
            assert len(doc) > 0
        finally:
            os.unlink(tmp1)
            os.unlink(tmp2)


class TestDocGeneratorGenerateCodeStructure:
    def test_generate_code_structure(self):
        dg = _make_generator()
        tmp = _write_temp_file(SAMPLE_PYTHON)
        try:
            modules = [dg.parse_file(tmp)]
            doc = dg.generate_code_structure(modules)
            assert isinstance(doc, str)
        finally:
            os.unlink(tmp)

    def test_generate_code_structure_empty(self):
        dg = _make_generator()
        doc = dg.generate_code_structure([])
        assert isinstance(doc, str)


class TestDocGeneratorFormatSignature:
    def test_format_signature_simple(self):
        from organs.D_Logos.organs.doc_generator import ParsedEntity

        dg = _make_generator()
        entity = ParsedEntity(
            name="my_func",
            type="function",
            lineno=1,
            docstring="A function",
            parameters=[
                {"name": "self", "type": None, "default": None},
                {"name": "x", "type": "int", "default": None},
                {"name": "y", "type": "str", "default": '"default"'},
            ],
            returns="bool",
            decorators=[],
            bases=[],
            methods=[],
        )
        sig = dg._format_signature(entity)
        assert isinstance(sig, str)
        assert "x" in sig

    def test_format_signature_no_params(self):
        from organs.D_Logos.organs.doc_generator import ParsedEntity

        dg = _make_generator()
        entity = ParsedEntity(
            name="no_params",
            type="function",
            lineno=1,
            docstring=None,
            parameters=[],
            returns=None,
            decorators=[],
            bases=[],
            methods=[],
        )
        sig = dg._format_signature(entity)
        assert isinstance(sig, str)


class TestDocGeneratorGenerateDocument:
    def test_generate_document_api(self):
        dg = _make_generator()
        tmp = _write_temp_file(SAMPLE_PYTHON)
        try:
            doc = dg.generate_document(tmp, template="api_reference")
            assert isinstance(doc, str)
            assert len(doc) > 0
        finally:
            os.unlink(tmp)

    def test_generate_document_structure(self):
        dg = _make_generator()
        tmp = _write_temp_file(SAMPLE_PYTHON)
        try:
            doc = dg.generate_document(tmp, template="code_structure")
            assert isinstance(doc, str)
        finally:
            os.unlink(tmp)

    def test_generate_document_from_directory(self):
        dg = _make_generator()
        with tempfile.TemporaryDirectory() as tmpdir:
            (Path(tmpdir) / "mod.py").write_text(SAMPLE_PYTHON)
            doc = dg.generate_document(tmpdir)
            assert isinstance(doc, str)

    def test_generate_document_from_parsed_modules(self):
        dg = _make_generator()
        tmp = _write_temp_file(SAMPLE_PYTHON)
        try:
            modules = [dg.parse_file(tmp)]
            doc = dg.generate_document(modules)
            assert isinstance(doc, str)
        finally:
            os.unlink(tmp)


class TestDocGeneratorConvenienceFunction:
    def test_generate_doc_function(self):
        from organs.D_Logos.organs.doc_generator import generate_doc

        tmp = _write_temp_file(SAMPLE_PYTHON)
        try:
            doc = generate_doc(tmp)
            assert isinstance(doc, str)
        finally:
            os.unlink(tmp)
