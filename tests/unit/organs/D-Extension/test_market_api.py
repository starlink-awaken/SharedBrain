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
# Test Market Api ≡ Test
# 内涵 ≝ {Test, Market, Api}
# 外延 ≝ {e | e ∈ D-Extension ∧ implements(e, TestMarketApi)}
# 功能 ⊢ {Test_Market, Market_Api, Api_Init}
# =============================================================================

"""
Tests for market_api.py
"""


from pathlib import Path


class TestMarketAPI:
    """Test MarketAPI."""

    def test_list_returns_extensions(self) -> None:
        """list() returns extensions with correct structure."""
        from organs.D_Extension.organs.market_api import MarketAPI

        api = MarketAPI()
        result = api.list()

        assert "extensions" in result
        assert "total" in result
        assert "limit" in result
        assert "offset" in result
        assert isinstance(result["extensions"], list)

    def test_list_with_query_filter(self) -> None:
        """list() filters by query string."""
        from organs.D_Extension.organs.market_api import MarketAPI, SearchFilters

        api = MarketAPI()
        filters = SearchFilters(query="markdown")
        result = api.list(filters=filters)

        assert result["total"] >= 1
        assert any(
            "markdown" in ext["name"].lower()
            for ext in result["extensions"]
        )

    def test_list_with_min_rating_filter(self) -> None:
        """list() filters by minimum rating."""
        from organs.D_Extension.organs.market_api import MarketAPI, SearchFilters

        api = MarketAPI()
        filters = SearchFilters(min_rating=90.0)
        result = api.list(filters=filters)

        for ext in result["extensions"]:
            assert ext["rating"] >= 90.0

    def test_list_pagination(self) -> None:
        """list() respects limit and offset."""
        from organs.D_Extension.organs.market_api import MarketAPI

        api = MarketAPI()
        page1 = api.list(limit=2, offset=0)
        page2 = api.list(limit=2, offset=2)

        assert len(page1["extensions"]) <= 2
        assert page2["offset"] == 2

    def test_get_existing_extension(self) -> None:
        """get() returns extension details for known ID."""
        from organs.D_Extension.organs.market_api import MarketAPI

        api = MarketAPI()
        ext = api.get("hello-world")

        assert ext is not None
        assert ext["extension_id"] == "hello-world"
        assert "rating" in ext
        assert "eu_cost" in ext

    def test_get_nonexistent_extension(self) -> None:
        """get() returns None for unknown ID."""
        from organs.D_Extension.organs.market_api import MarketAPI

        api = MarketAPI()
        ext = api.get("nonexistent-plugin-xyz")
        assert ext is None

    def test_search(self) -> None:
        """search() returns relevant results."""
        from organs.D_Extension.organs.market_api import MarketAPI

        api = MarketAPI()
        results = api.search("text", limit=5)

        assert isinstance(results, list)
        assert len(results) <= 5

    def test_search_by_tags(self) -> None:
        """search() filters by tags."""
        from organs.D_Extension.organs.market_api import MarketAPI

        api = MarketAPI()
        results = api.search("cli", tags=["cli"], limit=10)

        for ext in results:
            assert "cli" in ext["tags"] or "cli" in ext["name"].lower()

    def test_install_local_extension(self, tmp_path: Path) -> None:
        """install() copies local extension to target path."""
        from organs.D_Extension.organs.market_api import MarketAPI

        # Create a mock source directory
        source = tmp_path / "source_hello"
        source.mkdir()
        (source / "manifest.json").write_text('{"id": "hello-world", "version": "1.0.0"}')

        # Override catalog to point to our test source
        from organs.D_Extension.organs.market_api import MarketExtension
        test_catalog = {
            "hello-world": MarketExtension(
                extension_id="hello-world",
                name="Hello World",
                version="1.0.0",
                author="test",
                description="test",
                manifest_path=str(source / "manifest.json"),
            )
        }

        api = MarketAPI(catalog=test_catalog, extensions_base=tmp_path)
        target = tmp_path / "installed"
        result = api.install("hello-world", install_path=target)

        assert result.success
        assert result.extension_id == "hello-world"
        assert Path(result.install_path).exists()

    def test_install_nonexistent(self) -> None:
        """install() fails gracefully for unknown extension."""
        from organs.D_Extension.organs.market_api import MarketAPI

        api = MarketAPI()
        result = api.install("nonexistent-plugin-abc123")
        assert not result.success
        assert result.error != ""

    def test_install_with_dependencies(self) -> None:
        """install_with_dependencies returns list of results."""
        from organs.D_Extension.organs.market_api import MarketAPI

        api = MarketAPI()
        results = api.install_with_dependencies("hello-world")
        assert isinstance(results, list)
        assert len(results) >= 1
        assert results[0].success

    def test_rate_cached_rating(self) -> None:
        """rate() returns catalog rating when no path given."""
        from organs.D_Extension.organs.market_api import MarketAPI

        api = MarketAPI()
        result = api.rate("hello-world")

        assert "rating" in result
        assert result["rating"] > 0

    def test_sort_by_installs(self) -> None:
        """list() sorts by install_count when requested."""
        from organs.D_Extension.organs.market_api import MarketAPI, SearchFilters

        api = MarketAPI()
        filters = SearchFilters(sort_by="installs")
        result = api.list(filters=filters)

        installs = [e["install_count"] for e in result["extensions"]]
        assert installs == sorted(installs, reverse=True)

    def test_add_to_catalog(self) -> None:
        """add_to_catalog() makes new extension discoverable."""
        from organs.D_Extension.organs.market_api import MarketAPI, MarketExtension

        api = MarketAPI()
        new_ext = MarketExtension(
            extension_id="new-test-ext",
            name="New Test",
            version="0.1.0",
            author="test",
            description="a new extension",
        )
        api.add_to_catalog(new_ext)
        ext = api.get("new-test-ext")

        assert ext is not None
        assert ext["name"] == "New Test"
