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
# Test Plugin Rating Engine ≡ Test
# 内涵 ≝ {Test, Plugin, Rating, Engine}
# 外延 ≝ {e | e ∈ D-Extension ∧ implements(e, TestPluginRatingEngine)}
# 功能 ⊢ {Test_Plugin, Plugin_Rating, Rating_Init}
# =============================================================================

"""
Tests for plugin_rating_engine.py
"""


from pathlib import Path


class TestPluginRatingEngine:
    """Test PluginRatingEngine."""

    def test_rate_clean_plugin_high_score(self, tmp_path: Path) -> None:
        """A well-structured plugin with docs and tests gets high score."""
        from organs.D_Extension.organs.plugin_rating_engine import PluginRatingEngine

        # Create a clean plugin
        (tmp_path / "__init__.py").write_text(
            '"""Clean plugin."""\n\ndef on_birth():\n    """Activate."""\n    pass\n'
        )
        (tmp_path / "main.py").write_text(
            '"""Main module."""\n\nclass MyExtension:\n    """A clean extension."""\n\n    def handle_task(self, task: dict) -> dict:\n        """Handle task."""\n        return {"status": "ok"}\n'
        )
        (tmp_path / "README.md").write_text("# My Extension\nA clean extension.")
        tests_dir = tmp_path / "tests"
        tests_dir.mkdir()
        (tests_dir / "test_main.py").write_text("def test_ok():\n    pass\n")

        engine = PluginRatingEngine()
        rating = engine.rate("clean-plugin", tmp_path)

        # Clean plugin should score well
        assert rating.extension_id == "clean-plugin"
        assert rating.composite_score > 50.0
        assert len(rating.violations) == 0

    def test_rate_plugin_with_dangerous_calls(self, tmp_path: Path) -> None:
        """Plugin with os.system() gets security violation."""
        from organs.D_Extension.organs.plugin_rating_engine import PluginRatingEngine

        (tmp_path / "__init__.py").write_text("import os\n\na = os.system('ls')\n")
        (tmp_path / "manifest.json").write_text('{"id": "bad-plugin"}')

        engine = PluginRatingEngine()
        rating = engine.rate("bad-plugin", tmp_path)

        assert any("os.system" in v for v in rating.violations)

    def test_rate_plugin_with_hardcoded_secret(self, tmp_path: Path) -> None:
        """Plugin with hardcoded password gets violation."""
        from organs.D_Extension.organs.plugin_rating_engine import PluginRatingEngine

        (tmp_path / "__init__.py").write_text(
            'password = "supersecret123"\n'
        )

        engine = PluginRatingEngine()
        rating = engine.rate("secret-plugin", tmp_path)

        assert any("password" in v.lower() for v in rating.violations)

    def test_rate_nonexistent_path(self, tmp_path: Path) -> None:
        """Nonexistent path returns empty rating."""
        from organs.D_Extension.organs.plugin_rating_engine import PluginRatingEngine

        engine = PluginRatingEngine()
        rating = engine.rate("missing", tmp_path / "does_not_exist")

        assert rating.extension_id == "missing"
        assert rating.composite_score == 0.0

    def test_cache_returns_same_result(self, tmp_path: Path) -> None:
        """Second call with same ID returns cached result."""
        from organs.D_Extension.organs.plugin_rating_engine import PluginRatingEngine

        (tmp_path / "__init__.py").write_text('"""Test."""\n')
        (tmp_path / "README.md").write_text("# Test\n")

        engine = PluginRatingEngine()
        r1 = engine.rate("cached", tmp_path, use_cache=True)
        r2 = engine.rate("cached", tmp_path, use_cache=True)

        assert r1.composite_score == r2.composite_score

    def test_to_dict(self, tmp_path: Path) -> None:
        """to_dict returns all expected fields."""
        from organs.D_Extension.organs.plugin_rating_engine import PluginRatingEngine

        (tmp_path / "__init__.py").write_text('"""Test."""\n')
        engine = PluginRatingEngine()
        rating = engine.rate("dict-test", tmp_path)
        d = rating.to_dict()

        assert "extension_id" in d
        assert "composite_score" in d
        assert "quality_total" in d
        assert "security_total" in d
        assert "quality_breakdown" in d
        assert "security_breakdown" in d

    def test_composite_score_formula(self) -> None:
        """Composite = 0.4*quality + 0.6*security."""
        from organs.D_Extension.organs.plugin_rating_engine import (
            PluginRating,
            QualityScore,
            SecurityScore,
        )

        q = QualityScore(total=80.0)
        s = SecurityScore(total=100.0)
        rating = PluginRating(
            extension_id="test",
            quality=q,
            security=s,
        )
        # 0.4*80 + 0.6*100 = 32 + 60 = 92
        assert rating.composite_score == 92.0

    def test_clear_cache(self, tmp_path: Path) -> None:
        """clear_cache removes all cached entries."""
        from organs.D_Extension.organs.plugin_rating_engine import PluginRatingEngine

        (tmp_path / "__init__.py").write_text('"""Test."""\n')
        engine = PluginRatingEngine()
        engine.rate("c1", tmp_path, use_cache=True)
        assert len(engine._cache) == 1
        engine.clear_cache()
        assert len(engine._cache) == 0

    def test_bos_uri_compliance_penalty(self, tmp_path: Path) -> None:
        """Plugin with direct D-* import gets BOS-URI compliance penalty."""
        from organs.D_Extension.organs.plugin_rating_engine import PluginRatingEngine

        (tmp_path / "__init__.py").write_text(
            "from organs.D_Memory.organs import MemoryStore\n"
        )
        engine = PluginRatingEngine()
        rating = engine.rate("non-compliant", tmp_path)

        assert rating.quality.bos_uri_compliance == 0.0
