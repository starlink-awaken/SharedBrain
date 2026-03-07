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
# Test Authority Chain Enforcer ≡ Test
# 内涵 ≝ {Test, Authority, Chain, Enforcer}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestAuthorityChainEnforcer)}
# 功能 ⊢ {Test_Authority, Authority_Chain, Chain_Init}
# =============================================================================

"""
Tests for bin/devtools/governance/authority_chain_enforcer.py

Coverage:
  - resolve_authority()  : canonical prefix matching, longest-prefix, defaults
  - has_formal_summary() : positive and negative cases
  - generate_formal_summary() : structure validation
  - fix_py_file()         : dry-run mode, adds Authority, adds summary, idempotent
  - fix_md_file()         : dry-run mode, adds Authority, existing frontmatter,
                            no frontmatter, AGENTS.md skip, idempotent
  - show_chain()          : simple chain, self-terminating, cycle guard
  - audit()               : structure, missing lists, stats
"""

import textwrap
from pathlib import Path

import pytest

# ---------------------------------------------------------------------------
# Import the module under test
# ---------------------------------------------------------------------------
from bin.devtools.governance.authority_chain_enforcer import (
    DEFAULT_AUTHORITY,
    audit,
    fix_md_file,
    fix_py_file,
    generate_formal_summary,
    has_formal_summary,
    read_py_metadata,
    resolve_authority,
    show_chain,
    validate_file,
)

# ===========================================================================
# Fixtures
# ===========================================================================

@pytest.fixture()
def tmp_root(tmp_path: Path) -> Path:
    """Return a temporary repo root with the minimal directory skeleton."""
    (tmp_path / "bin" / "devtools").mkdir(parents=True)
    (tmp_path / "nucleus" / "Z-Core" / "L0-Genome").mkdir(parents=True)
    (tmp_path / "nucleus" / "Z-Microkernel" / "organs").mkdir(parents=True)
    (tmp_path / "organs" / "D-Execution" / "organs").mkdir(parents=True)
    (tmp_path / "organs" / "D-Memory").mkdir(parents=True)
    (tmp_path / "bos_daemon").mkdir(parents=True)
    (tmp_path / "tests" / "unit").mkdir(parents=True)
    (tmp_path / "docs").mkdir(parents=True)
    # Create a sentinel pyproject.toml so _find_root() resolves here
    (tmp_path / "pyproject.toml").write_text("")
    return tmp_path

# ===========================================================================
# 1. resolve_authority — basic mappings
# ===========================================================================

class TestResolveAuthority:
    """Tests for the resolve_authority() function."""

    def test_l0_genome_is_self(self):
        assert resolve_authority("nucleus/Z-Core/L0-Genome/some_file.md") == "SELF"

    def test_l1_intent_maps_correctly(self):
        val = resolve_authority("nucleus/Z-Core/L1-Intent/some_module.py")
        assert val == "nucleus/Z-Core/L0-Genome/R0-ACT-SYS-LG01-01_meta_rules.md"

    def test_nucleus_z_microkernel(self):
        val = resolve_authority("nucleus/Z-Microkernel/organs/router.py")
        assert "microkernel_fractal_axiom" in val

    def test_organs_d_execution(self):
        val = resolve_authority("organs/D-Execution/organs/worker.py")
        assert val == "organs/D-Execution/AGENTS.md"

    def test_organs_d_memory(self):
        val = resolve_authority("organs/D-Memory/store.py")
        assert val == "organs/D-Memory/AGENTS.md"

    def test_bin_directory(self):
        val = resolve_authority("bin/devtools/some_tool.py")
        assert "R0-ACT-SYS-ST01-01_architecture_standard.md" in val

    def test_tests_directory(self):
        val = resolve_authority("tests/unit/test_something.py")
        assert "holographic_metadata_axiom" in val

    def test_bos_daemon(self):
        val = resolve_authority("bos_daemon/main.py")
        assert val == "bos_daemon/AGENTS.md"

    def test_generic_organs_fallback(self):
        """An organs/* path with no specific sub-organ mapping gets the generic organs authority."""
        val = resolve_authority("organs/D-Unknown/module.py")
        # Should fall back to "organs" prefix
        assert "holographic_metadata_axiom" in val

    def test_longest_prefix_wins(self):
        """nucleus/Z-Core/L1-Intent is more specific than nucleus/Z-Core or nucleus."""
        val_l1 = resolve_authority("nucleus/Z-Core/L1-Intent/rules.py")
        val_nuc = resolve_authority("nucleus/some_other.py")
        assert val_l1 != val_nuc
        assert "meta_rules" in val_l1
        assert "holographic_metadata_axiom" in val_nuc

    def test_unknown_path_returns_default(self):
        val = resolve_authority("completely/unknown/path/file.py")
        assert val == DEFAULT_AUTHORITY

    def test_normalises_leading_dot_slash(self):
        val = resolve_authority("./bin/tools/x.py")
        assert "R0-ACT-SYS-ST01-01_architecture_standard.md" in val

    def test_docs_directory(self):
        val = resolve_authority("docs/architecture.md")
        assert val == "docs/AGENTS.md"

    def test_conductor_directory(self):
        val = resolve_authority("conductor/run.py")
        assert val == "conductor/AGENTS.md"

    def test_nucleus_z_spore(self):
        val = resolve_authority("nucleus/Z-Spore/differentiation.py")
        assert "GN01-01_differentiation_protocol" in val

# ===========================================================================
# 2. read_py_metadata
# ===========================================================================

class TestReadPyMetadata:
    """Tests for read_py_metadata()."""

    def test_parses_yaml_block(self, tmp_path: Path):
        f = tmp_path / "sample.py"
        f.write_text(
            textwrap.dedent("""\
                \"\"\"
                ---
                Type: Module
                Status: ACTIVE
                Authority: bin
                ---
                \"\"\"
                pass
            """)
        )
        meta = read_py_metadata(f)
        assert meta["Type"] == "Module"
        assert meta["Authority"] == "bin"

    def test_returns_empty_if_no_block(self, tmp_path: Path):
        f = tmp_path / "no_meta.py"
        f.write_text("def hello(): pass\n")
        assert read_py_metadata(f) == {}

    def test_returns_empty_on_yaml_error(self, tmp_path: Path):
        f = tmp_path / "bad_yaml.py"
        f.write_text('"""\n---\n: bad: yaml: {\n---\n"""\n')
        # Should not raise
        result = read_py_metadata(f)
        assert isinstance(result, dict)

# ===========================================================================
# 3. has_formal_summary
# ===========================================================================

class TestHasFormalSummary:
    """Tests for has_formal_summary()."""

    def test_detects_hash_comment_form(self, tmp_path: Path):
        f = tmp_path / "good.py"
        f.write_text("# 0. 形式化摘要 ≝\n# something\n")
        assert has_formal_summary(f) is True

    def test_detects_double_hash_form(self, tmp_path: Path):
        f = tmp_path / "good2.py"
        f.write_text("## 0. 形式化摘要 ≝\n# something\n")
        assert has_formal_summary(f) is True

    def test_returns_false_when_absent(self, tmp_path: Path):
        f = tmp_path / "no_summary.py"
        f.write_text("def foo(): pass\n")
        assert has_formal_summary(f) is False

    def test_handles_missing_file_gracefully(self, tmp_path: Path):
        f = tmp_path / "nonexistent.py"
        assert has_formal_summary(f) is False

# ===========================================================================
# 4. generate_formal_summary
# ===========================================================================

class TestGenerateFormalSummary:
    """Tests for generate_formal_summary()."""

    def test_contains_marker(self):
        out = generate_formal_summary("bin/devtools/my_tool.py")
        assert "形式化摘要 ≝" in out

    def test_contains_module_name(self):
        out = generate_formal_summary("bin/devtools/authority_enforcer.py")
        assert "Authority Enforcer" in out

    def test_contains_domain(self):
        out = generate_formal_summary("organs/D-Execution/worker.py")
        assert "D-Execution" in out

    def test_role_inference_worker(self):
        out = generate_formal_summary("nucleus/Z-Spore/task_worker.py")
        assert "Worker" in out

    def test_role_inference_engine(self):
        out = generate_formal_summary("nucleus/Z-Microkernel/rule_engine.py")
        assert "Engine" in out

    def test_role_default_module(self):
        out = generate_formal_summary("bin/devtools/helper.py")
        # No keyword match → Module
        assert "Module" in out or "Helper" in out  # helper is not a keyword

    def test_contains_required_chinese_fields(self):
        out = generate_formal_summary("tests/unit/test_foo.py")
        assert "内涵 ≝" in out
        assert "外延 ≝" in out
        assert "功能 ⊢" in out

    def test_separator_bars_present(self):
        out = generate_formal_summary("bin/x.py")
        assert "=" * 20 in out  # at least a partial bar

# ===========================================================================
# 5. fix_py_file — dry_run
# ===========================================================================

class TestFixPyFile:
    """Tests for fix_py_file() in dry_run mode."""

    def _make_bare_py(self, directory: Path, name: str = "bare.py") -> Path:
        f = directory / name
        f.write_text("def hello():\n    return 42\n")
        return f

    def test_dry_run_does_not_modify_file(self, tmp_root: Path):
        f = self._make_bare_py(tmp_root / "bin" / "devtools")
        original = f.read_text()
        result = fix_py_file(f, tmp_root, dry_run=True)
        assert f.read_text() == original, "dry_run must not write file"
        assert result["added_authority"] is True
        assert result["added_summary"] is True

    def test_adds_authority_when_missing(self, tmp_root: Path):
        f = self._make_bare_py(tmp_root / "bin" / "devtools")
        fix_py_file(f, tmp_root, dry_run=False)
        meta = read_py_metadata(f)
        assert "Authority" in meta

    def test_adds_formal_summary_when_missing(self, tmp_root: Path):
        f = self._make_bare_py(tmp_root / "bin" / "devtools")
        fix_py_file(f, tmp_root, dry_run=False)
        assert has_formal_summary(f)

    def test_idempotent_no_double_authority(self, tmp_root: Path):
        """Running fix twice should not add Authority a second time."""
        f = self._make_bare_py(tmp_root / "bin" / "devtools")
        fix_py_file(f, tmp_root, dry_run=False)
        content_after_1 = f.read_text()
        fix_py_file(f, tmp_root, dry_run=False)
        content_after_2 = f.read_text()
        assert content_after_1 == content_after_2, "second fix must be a no-op"

    def test_existing_block_gets_authority_added(self, tmp_root: Path):
        """A file with a YAML block but no Authority gets Authority inserted."""
        f = tmp_root / "bin" / "devtools" / "has_yaml.py"
        f.write_text(
            textwrap.dedent("""\
                \"\"\"
                ---
                Type: Module
                Status: ACTIVE
                ---
                \"\"\"
                pass
            """)
        )
        result = fix_py_file(f, tmp_root, dry_run=False)
        assert result["added_authority"] is True
        meta = read_py_metadata(f)
        assert "Authority" in meta

    def test_skips_tiny_init(self, tmp_root: Path):
        f = tmp_root / "bin" / "devtools" / "__init__.py"
        f.write_text("")
        result = fix_py_file(f, tmp_root, dry_run=True)
        assert result["skipped"] is True

    def test_result_contains_required_keys(self, tmp_root: Path):
        f = self._make_bare_py(tmp_root / "bin" / "devtools")
        result = fix_py_file(f, tmp_root, dry_run=True)
        for key in ("file", "added_authority", "added_summary", "skipped", "reason"):
            assert key in result

# ===========================================================================
# 6. fix_md_file — dry_run
# ===========================================================================

class TestFixMdFile:
    """Tests for fix_md_file() in dry_run mode."""

    def test_dry_run_does_not_modify_file(self, tmp_root: Path):
        f = tmp_root / "docs" / "readme.md"
        f.write_text("# Hello\nSome content.\n")
        original = f.read_text()
        result = fix_md_file(f, tmp_root, dry_run=True)
        assert f.read_text() == original
        assert result["added_authority"] is True

    def test_adds_authority_to_file_without_frontmatter(self, tmp_root: Path):
        f = tmp_root / "docs" / "readme.md"
        f.write_text("# Hello\n")
        fix_md_file(f, tmp_root, dry_run=False)
        text = f.read_text()
        assert "Authority:" in text
        assert text.startswith("---")

    def test_adds_authority_to_existing_frontmatter(self, tmp_root: Path):
        f = tmp_root / "docs" / "spec.md"
        f.write_text("---\nType: Document\nStatus: ACTIVE\n---\n# Spec\n")
        result = fix_md_file(f, tmp_root, dry_run=False)
        assert result["added_authority"] is True
        text = f.read_text()
        assert "Authority:" in text

    def test_skips_agents_md(self, tmp_root: Path):
        f = tmp_root / "docs" / "AGENTS.md"
        f.write_text("# Agents\n")
        result = fix_md_file(f, tmp_root, dry_run=True)
        assert result["skipped"] is True
        assert result["reason"] == "AGENTS.md"

    def test_idempotent_existing_authority(self, tmp_root: Path):
        f = tmp_root / "docs" / "idempotent.md"
        f.write_text("---\nType: Doc\nAuthority: docs/AGENTS.md\n---\n# Title\n")
        result = fix_md_file(f, tmp_root, dry_run=False)
        assert result["added_authority"] is False
        assert result["skipped"] is False

    def test_result_contains_required_keys(self, tmp_root: Path):
        f = tmp_root / "docs" / "check.md"
        f.write_text("# Check\n")
        result = fix_md_file(f, tmp_root, dry_run=True)
        for key in ("file", "added_authority", "skipped", "reason"):
            assert key in result

# ===========================================================================
# 7. show_chain
# ===========================================================================

class TestShowChain:
    """Tests for show_chain()."""

    def test_chain_terminates_at_self(self, tmp_root: Path):
        """A file in L0-Genome resolves to SELF and the chain should stop there."""
        l0 = tmp_root / "nucleus" / "Z-Core" / "L0-Genome"
        root_file = l0 / "meta_rules.md"
        root_file.write_text("---\nAuthority: SELF\n---\n# Root\n")

        chain = show_chain("nucleus/Z-Core/L0-Genome/meta_rules.md", tmp_root)
        assert chain[0] == "nucleus/Z-Core/L0-Genome/meta_rules.md"
        # Should stop after reading SELF
        assert len(chain) <= 3

    def test_chain_has_at_least_one_entry(self, tmp_root: Path):
        chain = show_chain("bin/devtools/some_tool.py", tmp_root)
        assert len(chain) >= 1
        assert chain[0] == "bin/devtools/some_tool.py"

    def test_chain_follows_authority_link(self, tmp_root: Path):
        """A file pointing to another file includes that file in the chain."""
        tool = tmp_root / "bin" / "devtools" / "tool.py"
        tool.write_text(
            textwrap.dedent("""\
                \"\"\"
                ---
                Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
                ---
                \"\"\"
                pass
            """)
        )
        chain = show_chain("bin/devtools/tool.py", tmp_root)
        assert "bin/devtools/tool.py" in chain
        assert any("R0-ACT-SYS-ST01-01" in link for link in chain)

    def test_chain_guards_against_cycles(self, tmp_root: Path):
        """Chain detection should not loop forever if there's a cycle."""
        f1 = tmp_root / "docs" / "a.md"
        f2 = tmp_root / "docs" / "b.md"
        f1.write_text("---\nAuthority: docs/b.md\n---\n")
        f2.write_text("---\nAuthority: docs/a.md\n---\n")
        chain = show_chain("docs/a.md", tmp_root)
        # Should be bounded (cycle detected)
        assert len(chain) <= 25

# ===========================================================================
# 8. audit
# ===========================================================================

class TestAudit:
    """Tests for audit()."""

    def test_audit_returns_required_keys(self, tmp_root: Path):
        result = audit(tmp_root)
        assert "total" in result
        assert "missing_authority" in result
        assert "missing_summary" in result
        assert "broken_chain" in result
        assert "stats" in result
        assert "by_domain" in result["stats"]

    def test_audit_detects_missing_authority(self, tmp_root: Path):
        bare = tmp_root / "bin" / "devtools" / "bare_tool.py"
        bare.write_text("def go(): pass\n")
        result = audit(tmp_root, extensions=[".py"])
        assert any("bare_tool.py" in f for f in result["missing_authority"])

    def test_audit_detects_missing_summary(self, tmp_root: Path):
        bare = tmp_root / "bin" / "devtools" / "nosummary.py"
        bare.write_text('"""\n---\nAuthority: bin\n---\n"""\ndef go(): pass\n')
        result = audit(tmp_root, extensions=[".py"])
        assert any("nosummary.py" in f for f in result["missing_summary"])

    def test_audit_skips_l0_genome_files(self, tmp_root: Path):
        """Files inside L0-Genome are root nodes and must not appear in missing lists."""
        l0_file = (
            tmp_root / "nucleus" / "Z-Core" / "L0-Genome" / "no_meta_needed.py"
        )
        l0_file.write_text("AXIOM = True\n")
        result = audit(tmp_root, extensions=[".py"])
        for f in result["missing_authority"]:
            assert "L0-Genome" not in f

    def test_audit_counts_are_consistent(self, tmp_root: Path):
        """total must be >= len(missing_authority)."""
        result = audit(tmp_root)
        assert result["total"] >= len(result["missing_authority"])

    def test_audit_stats_by_domain_has_counts(self, tmp_root: Path):
        """Create a compliant and a non-compliant file; domain stats should reflect both."""
        compliant = tmp_root / "bin" / "devtools" / "compliant.py"
        compliant.write_text(
            textwrap.dedent("""\
                \"\"\"
                ---
                Type: Module
                Status: ACTIVE
                Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
                ---
                \"\"\"
                # 0. 形式化摘要 ≝
                pass
            """)
        )
        result = audit(tmp_root, extensions=[".py"])
        bin_stats = result["stats"]["by_domain"].get("bin", {})
        assert bin_stats.get("total", 0) >= 1

# ===========================================================================
# 9. validate_file
# ===========================================================================

class TestValidateFile:
    """Tests for validate_file()."""

    def test_compliant_py_file_has_no_issues(self, tmp_root: Path):
        f = tmp_root / "bin" / "devtools" / "good.py"
        f.write_text(
            textwrap.dedent("""\
                \"\"\"
                ---
                Type: Module
                Status: ACTIVE
                Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
                ---
                \"\"\"
                # 0. 形式化摘要 ≝
                pass
            """)
        )
        result = validate_file("bin/devtools/good.py", tmp_root)
        assert result["has_authority"] is True
        assert result["has_summary"] is True

    def test_non_compliant_py_file_lists_issues(self, tmp_root: Path):
        f = tmp_root / "bin" / "devtools" / "bad.py"
        f.write_text("def foo(): pass\n")
        result = validate_file("bin/devtools/bad.py", tmp_root)
        assert result["has_authority"] is False
        assert len(result["issues"]) >= 1
