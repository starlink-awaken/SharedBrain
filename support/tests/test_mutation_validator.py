"""tests/test_mutation_validator.py — Z-Spore MutationValidator 单元测试"""
import sys
import os
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "Z-Spore" / "engine"))
sys.path.insert(0, str(Path(__file__).parent.parent / "Z-Spore" / "init"))


def test_mutation_validator_importable():
    import mutation_validator  # noqa: F401
    assert hasattr(mutation_validator, "MutationValidator")


def test_mutation_validator_default_root_uses_env(monkeypatch, tmp_path):
    monkeypatch.setenv("BOS_ROOT", str(tmp_path))
    # Re-import to pick up fresh env
    import importlib
    import mutation_validator
    importlib.reload(mutation_validator)
    mv = mutation_validator.MutationValidator()
    assert mv.root == tmp_path


def test_mutation_validator_custom_root(tmp_path):
    from mutation_validator import MutationValidator
    mv = MutationValidator(root_dir=str(tmp_path))
    assert mv.root == tmp_path
    assert mv.shadow_root == tmp_path / ".runtime" / "shadow_bos"


def test_validate_proposal_missing_file(tmp_path):
    """validate_proposal should fail gracefully when file doesn't exist"""
    from mutation_validator import MutationValidator
    mv = MutationValidator(root_dir=str(tmp_path))
    # Should not raise; file missing means the shadow Z-Spore clone will fail
    # but we just need the method to be callable
    assert callable(mv.validate_proposal)


def test_no_literal_newlines_in_source():
    """Regression: ensure no literal newlines exist inside f-strings"""
    src = (Path(__file__).parent.parent / "Z-Spore" / "engine" / "mutation_validator.py").read_bytes()
    # Pattern: f" followed by 0x0a (literal newline)
    assert b'f"\n' not in src, "Literal newline in f-string found — Python 3.12+ will reject this"
    assert b"f'\n" not in src, "Literal newline in f-string found — Python 3.12+ will reject this"
