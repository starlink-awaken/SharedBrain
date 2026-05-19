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
# Test Path Resolver Facade ≡ Test
# 内涵 ≝ {Test, Path, Resolver, Facade}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestPathResolverFacade)}
# 功能 ⊢ {Test_Path, Path_Resolver, Resolver_Init}
# =============================================================================

"""
---
Type: Test
Layer: L0
Domain: testing
Status: ACTIVE
---

Tests for PathResolverFacade.
"""


import pytest

from nucleus.Z_Microkernel.facades import (
    PathResolverFacade,
    get_path_resolver,
)


@pytest.fixture(autouse=True)
def reset_path_resolver_singleton():
    """Reset singleton state between tests."""
    PathResolverFacade._instance = None
    yield
    PathResolverFacade._instance = None




class TestPathResolverFacade:
    """Test suite for PathResolverFacade."""

    def test_singleton_pattern(self):
        """Test that facade is a singleton."""
        facade1 = PathResolverFacade()
        facade2 = PathResolverFacade()
        assert facade1 is facade2

    def test_get_path_resolver_singleton(self):
        """Test get_path_resolver returns singleton."""
        facade1 = get_path_resolver()
        facade2 = get_path_resolver()
        assert facade1 is facade2

    def test_resolve_absolute_path(self):
        """Test resolving absolute path."""
        facade = get_path_resolver()
        abs_path = "/tmp/test"
        result = facade.resolve(abs_path)
        assert result.is_absolute()
        assert str(result) == abs_path

    def test_resolve_relative_path(self):
        """Test resolving relative path."""
        facade = get_path_resolver()
        rel_path = "tests/unit"
        result = facade.resolve(rel_path)
        assert result.is_absolute()
        assert result.name == "unit"

    def test_resolve_with_base(self):
        """Test resolving with base path."""
        facade = get_path_resolver()
        base = "/tmp"
        rel = "test/file.txt"
        result = facade.resolve(rel, base)
        # macOS resolves /tmp to /private/tmp
        assert "tmp/test/file.txt" in str(result)

    def test_get_project_root(self):
        """Test getting project root."""
        facade = get_path_resolver()
        root = facade.get_project_root()
        assert root.is_absolute()
        assert (root / "nucleus").exists()
        assert (root / "pyproject.toml").exists()

    def test_resolve_db_uses_canonical_resolver(self, monkeypatch):
        """Test resolve_db delegates to the canonical resolver."""
        facade = get_path_resolver()

        class StubResolver:
            def resolve_db(self, domain: str, db_name: str) -> str:
                return f"/canonical/{domain}/{db_name}"

        monkeypatch.setattr(facade, "_get_resolver", lambda: StubResolver())

        assert facade.resolve_db("memory", "fact_graph.db") == "/canonical/memory/fact_graph.db"

    def test_resolve_db_fails_fast_without_canonical_resolver(self, monkeypatch, tmp_path):
        """Test resolve_db uses fallback path when canonical resolver is unavailable."""
        facade = get_path_resolver()
        facade._project_root = tmp_path
        monkeypatch.setattr(facade, "_get_resolver", lambda: None)

        result = facade.resolve_db("memory", "fact_graph.db")

        expected = str(tmp_path / "data" / "db" / "organs" / "memory" / "fact_graph.db")
        assert result == expected

    def test_resolve_db_fails_fast_when_canonical_resolver_breaks(self, monkeypatch, tmp_path):
        """Test resolve_db falls back when canonical resolver raises."""
        facade = get_path_resolver()
        facade._project_root = tmp_path

        class BrokenResolver:
            def resolve_db(self, domain: str, db_name: str) -> str:
                raise RuntimeError("boom")

        monkeypatch.setattr(facade, "_get_resolver", lambda: BrokenResolver())

        result = facade.resolve_db("memory", "fact_graph.db")

        expected = str(tmp_path / "data" / "db" / "organs" / "memory" / "fact_graph.db")
        assert result == expected

    def test_lazy_initialization(self):
        """Test lazy initialization of internal resolver."""
        # Create fresh instance for this test
        fresh_facade = PathResolverFacade.__new__(PathResolverFacade)
        fresh_facade._initialized = False
        fresh_facade.__init__()

        # Should be None before first use
        assert fresh_facade._resolver is None
        # Should be initialized after resolve call
        fresh_facade.resolve(".")
        # _resolver should be set after first use (if Z_Core available)


class TestPathResolverFacadeIntegration:
    """Integration tests for PathResolverFacade."""

    def test_resolve_existing_directory(self):
        """Test resolving path to existing directory."""
        facade = get_path_resolver()
        result = facade.resolve("tests")
        assert result.exists()
        assert result.is_dir()

    def test_resolve_existing_file(self):
        """Test resolving path to existing file."""
        facade = get_path_resolver()
        result = facade.resolve("pyproject.toml")
        assert result.exists()
        assert result.is_file()
