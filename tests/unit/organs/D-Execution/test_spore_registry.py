from __future__ import annotations

"""
---
Type: test
Status: active
Layer: D-Execution
Summary: Comprehensive unit tests for SporeRegistry — YAML loading, capability glob
  matching, cost_class filtering, error handling, and temp-file fixture usage.
Owner: SharedBrain
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test_SporeRegistry ≡ Test
# 内涵 ≝ {Test, Spore, Registry}
# 外延 ≝ {e | e ∈ D-Execution/engine ∧ tests(e, SporeRegistry)}
# 功能 ⊢ {Load, Match, Filter, Discover}
# =============================================================================

import sys
import textwrap
from pathlib import Path

import pytest
import yaml

# ---------------------------------------------------------------------------
# sys.path bootstrap
# ---------------------------------------------------------------------------
sys.path.insert(0, ".")
sys.path.insert(0, "organs/D-Execution/organs")
sys.path.insert(0, "organs/D-Execution/organs/engine")

# ---------------------------------------------------------------------------
# Imports under test
# ---------------------------------------------------------------------------
try:
    from organs.D_Execution.organs.engine.spore_registry import (
        SporeNotFoundError,
        SporeRegistry,
    )
except ImportError:
    from spore_registry import SporeNotFoundError, SporeRegistry  # type: ignore[no-redef]

# ---------------------------------------------------------------------------
# YAML fixtures
# ---------------------------------------------------------------------------

_VALID_YAML = textwrap.dedent("""\
    spores:
      - id: claude-cli-swarm
        name: "Claude CLI Swarm Worker"
        handler_type: cli_subprocess
        cli_command_template: "claude -p '{TASK_PROMPT}'"
        capabilities:
          - "code.generation.*"
          - "code.review.*"
          - "text.analysis.*"
        cost_class: high
        default_eu_budget: 5000.0
        max_instances: 3
        hatch_timeout_s: 30
        env_whitelist:
          - BOS_ROOT

      - id: cheap-llm-swarm
        name: "Cheap LLM Worker"
        handler_type: cli_subprocess
        cli_command_template: "ollama run llama3 '{TASK_PROMPT}'"
        capabilities:
          - "text.generation.*"
          - "text.summarization.*"
        cost_class: low
        default_eu_budget: 200.0
        max_instances: 10
        hatch_timeout_s: 5
        env_whitelist: []
""")

_EMPTY_SPORES_YAML = textwrap.dedent("""\
    spores: []
""")

_MALFORMED_YAML = textwrap.dedent("""\
    spores:
      - id: broken
      yaml: [unclosed bracket
""")

_WRONG_TYPE_YAML = textwrap.dedent("""\
    spores: "this should be a list not a string"
""")


def _make_registry(tmp_path: Path, content: str = _VALID_YAML) -> SporeRegistry:
    """Write YAML content to a temp file and return a SporeRegistry backed by it."""
    yaml_file = tmp_path / "swarm_spores.yaml"
    yaml_file.write_text(content, encoding="utf-8")
    return SporeRegistry(spore_yaml_path=str(yaml_file))


# ===========================================================================
# 1. get_spore()
# ===========================================================================

class TestGetSpore:
    """Tests for SporeRegistry.get_spore() — exact ID lookup."""

    def test_get_spore_returns_correct_config_by_id(self, tmp_path):
        """get_spore() returns the spore dict for a known spore_id."""
        registry = _make_registry(tmp_path)
        spore = registry.get_spore("claude-cli-swarm")
        assert spore["id"] == "claude-cli-swarm"
        assert spore["handler_type"] == "cli_subprocess"

    def test_get_spore_returns_dict_copy(self, tmp_path):
        """get_spore() returns a shallow copy — mutations do not affect the registry."""
        registry = _make_registry(tmp_path)
        spore = registry.get_spore("claude-cli-swarm")
        spore["id"] = "mutated"
        # Original should be untouched
        original = registry.get_spore("claude-cli-swarm")
        assert original["id"] == "claude-cli-swarm"

    def test_get_spore_unknown_id_raises_spore_not_found(self, tmp_path):
        """get_spore() raises SporeNotFoundError (LookupError) for unknown id."""
        registry = _make_registry(tmp_path)
        with pytest.raises((SporeNotFoundError, LookupError, KeyError, ValueError)):
            registry.get_spore("does-not-exist")


# ===========================================================================
# 2. find_spore_by_capability()
# ===========================================================================

class TestFindSporeByCapability:
    """Tests for find_spore_by_capability() — glob-based capability matching."""

    def test_find_spore_by_capability_glob_match(self, tmp_path):
        """find_spore_by_capability() matches 'code.generation.python' via glob."""
        registry = _make_registry(tmp_path)
        spore = registry.find_spore_by_capability("code.generation.python")
        assert spore["id"] == "claude-cli-swarm"

    def test_find_spore_by_capability_text_review_match(self, tmp_path):
        """find_spore_by_capability() matches 'text.analysis.sentiment' via glob."""
        registry = _make_registry(tmp_path)
        spore = registry.find_spore_by_capability("text.analysis.sentiment")
        assert spore["id"] == "claude-cli-swarm"

    def test_find_spore_by_capability_no_match_raises_spore_not_found(self, tmp_path):
        """find_spore_by_capability() raises SporeNotFoundError when no match."""
        registry = _make_registry(tmp_path)
        with pytest.raises((SporeNotFoundError, LookupError, ValueError)):
            registry.find_spore_by_capability("robotics.motion.planning")

    def test_find_spore_by_capability_cost_class_filter_matches(self, tmp_path):
        """find_spore_by_capability() with cost_class='low' returns cheap-llm-swarm."""
        registry = _make_registry(tmp_path)
        spore = registry.find_spore_by_capability("text.generation.chat", cost_class="low")
        assert spore["id"] == "cheap-llm-swarm"

    def test_find_spore_by_capability_cost_class_filter_excludes(self, tmp_path):
        """find_spore_by_capability() with wrong cost_class raises SporeNotFoundError."""
        registry = _make_registry(tmp_path)
        # claude-cli-swarm handles code.generation.* but is cost_class=high, not low
        with pytest.raises((SporeNotFoundError, LookupError, ValueError)):
            registry.find_spore_by_capability("code.generation.python", cost_class="low")

    def test_find_spore_returns_dict_copy(self, tmp_path):
        """find_spore_by_capability() returns a copy, not the internal reference."""
        registry = _make_registry(tmp_path)
        spore = registry.find_spore_by_capability("code.generation.python")
        spore["id"] = "tampered"
        original = registry.find_spore_by_capability("code.generation.python")
        assert original["id"] == "claude-cli-swarm"


# ===========================================================================
# 3. list_all_spores() / all_spores()
# ===========================================================================

class TestListAllSpores:
    """Tests for listing all loaded spore templates."""

    def test_list_all_spores_returns_all(self, tmp_path):
        """all_spores() returns all spore templates loaded from YAML."""
        registry = _make_registry(tmp_path)
        spores = registry.all_spores()
        assert len(spores) == 2

    def test_list_all_spores_empty_yaml(self, tmp_path):
        """all_spores() returns empty list when YAML has no spores."""
        registry = _make_registry(tmp_path, content=_EMPTY_SPORES_YAML)
        assert registry.all_spores() == []

    def test_list_all_spores_contains_expected_ids(self, tmp_path):
        """all_spores() result contains expected spore IDs."""
        registry = _make_registry(tmp_path)
        ids = {s["id"] for s in registry.all_spores()}
        assert "claude-cli-swarm" in ids
        assert "cheap-llm-swarm" in ids


# ===========================================================================
# 4. YAML loading edge cases
# ===========================================================================

class TestYamlLoading:
    """Tests for YAML loading edge cases and error handling."""

    def test_malformed_yaml_raises_on_load(self, tmp_path):
        """Malformed YAML raises an error during SporeRegistry construction."""
        with pytest.raises(yaml.YAMLError):
            _make_registry(tmp_path, content=_MALFORMED_YAML)

    def test_wrong_spores_type_raises_value_error(self, tmp_path):
        """YAML with non-list 'spores' key raises ValueError."""
        with pytest.raises((ValueError, TypeError, Exception)):
            _make_registry(tmp_path, content=_WRONG_TYPE_YAML)

    def test_missing_yaml_file_raises_file_not_found(self, tmp_path):
        """SporeRegistry raises FileNotFoundError when YAML path does not exist."""
        with pytest.raises(FileNotFoundError):
            SporeRegistry(spore_yaml_path=str(tmp_path / "nonexistent.yaml"))

    def test_registry_works_with_tmp_path_fixture(self, tmp_path):
        """SporeRegistry correctly loads from a pytest tmp_path temp file."""
        yaml_file = tmp_path / "test_spores.yaml"
        yaml_file.write_text(_VALID_YAML, encoding="utf-8")
        registry = SporeRegistry(spore_yaml_path=str(yaml_file))
        assert len(registry.all_spores()) == 2
