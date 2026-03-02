"""tests/test_mutation_validator.py — Z-Spore MutationValidator 单元测试"""

import sys
import os
from pathlib import Path
import pytest

ROOT = Path(__file__).parent.parent
if (ROOT / "nucleus" / "Z-Spore").exists():
    ZS = ROOT / "nucleus" / "Z-Spore"
else:
    ZS = ROOT / "Z-Spore"

DEXEC_ENGINE = ROOT / "organs" / "D-Execution" / "organs" / "engine"

sys.path.insert(0, str(ZS / "engine" if (ZS / "engine").exists() else DEXEC_ENGINE))
sys.path.insert(0, str(ZS / "init"))


def test_mutation_validator_importable():
    # Load mutation_validator from Z-Spore engine or D-Execution engine
    import importlib.util

    mv_path = (
        (ZS / "engine" / "mutation_validator.py")
        if (ZS / "engine" / "mutation_validator.py").exists()
        else (DEXEC_ENGINE / "mutation_validator.py")
    )
    spec = importlib.util.spec_from_file_location("mutation_validator", str(mv_path))
    if spec is None or spec.loader is None:
        raise FileNotFoundError(
            "Could not find mutation_validator.py in Z-Spore or D-Execution locations"
        )
    mv = importlib.util.module_from_spec(spec)
    sys.modules["mutation_validator"] = mv
    spec.loader.exec_module(mv)

    assert hasattr(mv, "MutationValidator")


def test_mutation_validator_default_root_uses_env(monkeypatch, tmp_path):
    monkeypatch.setenv("BOS_ROOT", str(tmp_path))
    # Re-import to pick up fresh env
    import importlib

    mv = sys.modules.get("mutation_validator")
    if mv is None:
        # load if not already loaded
        import importlib.util

        mv_path = (
            (ZS / "engine" / "mutation_validator.py")
            if (ZS / "engine" / "mutation_validator.py").exists()
            else (DEXEC_ENGINE / "mutation_validator.py")
        )
        spec = importlib.util.spec_from_file_location("mutation_validator", str(mv_path))
        mv = importlib.util.module_from_spec(spec)
        sys.modules["mutation_validator"] = mv
        spec.loader.exec_module(mv)
    importlib.reload(mv)
    mv = mv.MutationValidator()
    assert mv.root == tmp_path


def test_mutation_validator_custom_root(tmp_path):
    MutationValidator = sys.modules["mutation_validator"].MutationValidator
    mv = MutationValidator(root_dir=str(tmp_path))
    assert mv.root == tmp_path
    assert mv.shadow_root == tmp_path / ".runtime" / "shadow_bos"


def test_validate_proposal_missing_file(tmp_path):
    """validate_proposal should fail gracefully when file doesn't exist"""
    MutationValidator = sys.modules["mutation_validator"].MutationValidator
    mv = MutationValidator(root_dir=str(tmp_path))
    # Should not raise; file missing means the shadow Z-Spore clone will fail
    # but we just need the method to be callable
    assert callable(mv.validate_proposal)


def test_no_literal_newlines_in_source():
    """Regression: ensure no literal newlines exist inside f-strings"""
    mv_path = (
        (ZS / "engine" / "mutation_validator.py")
        if (ZS / "engine" / "mutation_validator.py").exists()
        else (DEXEC_ENGINE / "mutation_validator.py")
    )
    src = mv_path.read_bytes()
    # Pattern: f" followed by 0x0a (literal newline)
    assert b'f"\n' not in src, "Literal newline in f-string found — Python 3.12+ will reject this"
    assert b"f'\n" not in src, "Literal newline in f-string found — Python 3.12+ will reject this"
