from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.1.0
Layer: L3
Summary: BaseMembrane compliance tests for D-Logos organ service classes
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Logos Basemembrane ≡ Test
# 内涵 ≝ {Test, Logos, Basemembrane}
# 外延 ≝ {e | e ∈ D-Logos ∧ implements(e, TestLogosBasemembrane)}
# 功能 ⊢ {Test_Logos, Logos_Basemembrane, Basemembrane_Init}
# =============================================================================



# =============================================================================
# BaseMembrane Adoption Tests — D-Logos
# Verifies that all converted service classes properly inherit and initialise
# BaseMembrane, exposing the required organ_id / organ_name / status interface.
# =============================================================================
import pytest

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def req_manager(tmp_path):
    from organs.D_Logos.organs.req_manager import RequirementManager

    return RequirementManager(root=tmp_path)


@pytest.fixture()
def doc_extractor():
    from organs.D_Logos.organs.doc_extractor import DocStatementExtractor

    return DocStatementExtractor()


@pytest.fixture()
def meta_validate_engine(tmp_path):
    from organs.D_Logos.organs.meta_validate import MetaValidateEngine

    return MetaValidateEngine(root=tmp_path)


@pytest.fixture()
def git_vc(tmp_path):
    from organs.D_Logos.organs.version_control import GitVC

    # pass tmp_path to avoid touching real git
    try:
        return GitVC(repo_path=str(tmp_path))
    except Exception:  # noqa: BLE001
        # _ensure_git_repo may fail if git not available; still test membrane
        from organs.D_Logos.organs.version_control import GitVC as _GitVC

        obj = object.__new__(_GitVC)
        _GitVC.__init__(obj, repo_path=str(tmp_path))
        return obj


@pytest.fixture()
def plugin_registry():
    from organs.D_Logos.organs.plugin_system import PluginRegistry

    return PluginRegistry()


@pytest.fixture()
def diff_analyzer():
    from organs.D_Logos.organs.diff_analyzer import DiffAnalyzer

    return DiffAnalyzer()


@pytest.fixture()
def doc_generator():
    from organs.D_Logos.organs.doc_generator import DocGenerator

    return DocGenerator()


@pytest.fixture()
def impl_scanner(tmp_path):
    from organs.D_Logos.organs.impl_scanner import ImplementationScanner

    return ImplementationScanner(root=tmp_path)


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------


def _assert_membrane_attrs(obj, expected_name_fragment: str = "") -> None:
    """Assert core BaseMembrane attributes exist and are well-formed."""
    assert hasattr(obj, "organ_id"), f"{type(obj).__name__} missing organ_id"
    assert hasattr(obj, "organ_name"), f"{type(obj).__name__} missing organ_name"
    assert hasattr(obj, "status"), f"{type(obj).__name__} missing status"
    assert hasattr(obj, "metadata_path"), f"{type(obj).__name__} missing metadata_path"
    assert isinstance(obj.organ_id, str) and len(obj.organ_id) > 0
    assert isinstance(obj.organ_name, str) and len(obj.organ_name) > 0
    if expected_name_fragment:
        assert expected_name_fragment in obj.organ_name, (
            f"Expected '{expected_name_fragment}' in organ_name='{obj.organ_name}'"
        )


# ---------------------------------------------------------------------------
# Test 1: Instantiation and BaseMembrane attributes — RequirementManager
# ---------------------------------------------------------------------------


class TestRequirementManagerMembrane:
    def test_instantiation(self, req_manager):
        assert req_manager is not None

    def test_has_membrane_attributes(self, req_manager):
        _assert_membrane_attrs(req_manager, "req_manager")

    def test_organ_name_not_empty(self, req_manager):
        assert req_manager.organ_name, "organ_name must not be empty"

    def test_initialize_changes_status(self, req_manager):
        req_manager.initialize()
        assert req_manager.status == "ACTIVE"

    def test_shutdown_changes_status(self, req_manager):
        req_manager.initialize()
        req_manager.shutdown()
        assert req_manager.status == "SHUTDOWN"

    def test_call_returns_dict(self, req_manager):
        result = req_manager.call("health")
        assert isinstance(result, dict)


# ---------------------------------------------------------------------------
# Test 2: DocStatementExtractor
# ---------------------------------------------------------------------------


class TestDocStatementExtractorMembrane:
    def test_instantiation(self, doc_extractor):
        assert doc_extractor is not None

    def test_has_membrane_attributes(self, doc_extractor):
        _assert_membrane_attrs(doc_extractor, "doc_extractor")

    def test_initialize_sets_active(self, doc_extractor):
        doc_extractor.initialize()
        assert doc_extractor.status == "ACTIVE"

    def test_call_returns_dict(self, doc_extractor):
        assert isinstance(doc_extractor.call("extract"), dict)


# ---------------------------------------------------------------------------
# Test 3: MetaValidateEngine
# ---------------------------------------------------------------------------


class TestMetaValidateEngineMembrane:
    def test_instantiation(self, meta_validate_engine):
        assert meta_validate_engine is not None

    def test_has_membrane_attributes(self, meta_validate_engine):
        _assert_membrane_attrs(meta_validate_engine, "meta_validate")

    def test_initialize_sets_active(self, meta_validate_engine):
        meta_validate_engine.initialize()
        assert meta_validate_engine.status == "ACTIVE"

    def test_call_returns_dict(self, meta_validate_engine):
        assert isinstance(meta_validate_engine.call("validate"), dict)


# ---------------------------------------------------------------------------
# Test 4: GitVC
# ---------------------------------------------------------------------------


class TestGitVCMembrane:
    def test_has_membrane_attributes(self, git_vc):
        _assert_membrane_attrs(git_vc, "version_control")

    def test_initialize_sets_active(self, git_vc):
        git_vc.initialize()
        assert git_vc.status == "ACTIVE"


# ---------------------------------------------------------------------------
# Test 5: PluginRegistry helper
# ---------------------------------------------------------------------------


class TestPluginRegistryHelper:
    def test_instantiation(self, plugin_registry):
        assert plugin_registry is not None

    def test_does_not_expose_membrane_attributes(self, plugin_registry):
        assert not hasattr(plugin_registry, "organ_id")
        assert not hasattr(plugin_registry, "organ_name")
        assert not hasattr(plugin_registry, "status")
        assert not hasattr(plugin_registry, "metadata_path")


# ---------------------------------------------------------------------------
# Test 6: DiffAnalyzer
# ---------------------------------------------------------------------------


class TestDiffAnalyzerMembrane:
    def test_instantiation(self, diff_analyzer):
        assert diff_analyzer is not None

    def test_has_membrane_attributes(self, diff_analyzer):
        _assert_membrane_attrs(diff_analyzer, "diff_analyzer")

    def test_initialize_sets_active(self, diff_analyzer):
        diff_analyzer.initialize()
        assert diff_analyzer.status == "ACTIVE"

    def test_call_returns_dict(self, diff_analyzer):
        result = diff_analyzer.call("analyze")
        assert isinstance(result, dict)


# ---------------------------------------------------------------------------
# Test 7: DocGenerator
# ---------------------------------------------------------------------------


class TestDocGeneratorMembrane:
    def test_instantiation(self, doc_generator):
        assert doc_generator is not None

    def test_has_membrane_attributes(self, doc_generator):
        _assert_membrane_attrs(doc_generator, "doc_generator")

    def test_initialize_sets_active(self, doc_generator):
        doc_generator.initialize()
        assert doc_generator.status == "ACTIVE"


# ---------------------------------------------------------------------------
# Test 8: ImplementationScanner
# ---------------------------------------------------------------------------


class TestImplementationScannerMembrane:
    def test_instantiation(self, impl_scanner):
        assert impl_scanner is not None

    def test_has_membrane_attributes(self, impl_scanner):
        _assert_membrane_attrs(impl_scanner, "impl_scanner")

    def test_initialize_sets_active(self, impl_scanner):
        impl_scanner.initialize()
        assert impl_scanner.status == "ACTIVE"

    def test_call_returns_dict(self, impl_scanner):
        assert isinstance(impl_scanner.call("scan"), dict)


# ---------------------------------------------------------------------------
# Test 9: UUID uniqueness across instances
# ---------------------------------------------------------------------------


class TestUUIDUniqueness:
    def test_different_diff_analyzer_instances_have_unique_ids(self):
        from organs.D_Logos.organs.diff_analyzer import DiffAnalyzer

        a, b = DiffAnalyzer(), DiffAnalyzer()
        assert a.organ_id != b.organ_id, "Each instance must have a unique organ_id"

    def test_different_doc_extractor_instances_have_unique_ids(self):
        from organs.D_Logos.organs.doc_extractor import DocStatementExtractor

        a, b = DocStatementExtractor(), DocStatementExtractor()
        assert a.organ_id != b.organ_id

    def test_organ_ids_are_valid_uuid_format(self):
        import uuid

        from organs.D_Logos.organs.diff_analyzer import DiffAnalyzer

        obj = DiffAnalyzer()
        # Should not raise
        parsed = uuid.UUID(obj.organ_id)
        assert str(parsed) == obj.organ_id


# ---------------------------------------------------------------------------
# Test 10: isinstance check — all converted classes inherit BaseMembrane
# ---------------------------------------------------------------------------


class TestBasemembraneInheritance:
    def test_req_manager_is_basemembrane(self, req_manager):
        from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
        from organs.D_Logos.organs.req_manager import RequirementManager

        assert isinstance(req_manager, BaseMembrane)
        assert issubclass(RequirementManager, BaseMembrane)

    def test_doc_extractor_is_basemembrane(self, doc_extractor):
        from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

        assert isinstance(doc_extractor, BaseMembrane)

    def test_diff_analyzer_is_basemembrane(self, diff_analyzer):
        from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

        assert isinstance(diff_analyzer, BaseMembrane)

    def test_doc_generator_is_basemembrane(self, doc_generator):
        from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

        assert isinstance(doc_generator, BaseMembrane)

    def test_impl_scanner_is_basemembrane(self, impl_scanner):
        from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

        assert isinstance(impl_scanner, BaseMembrane)
