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
# Test Auto Healer Pytest ≡ Test
# 内涵 ≝ {Test, Auto, Healer, Pytest}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestAutoHealerPytest)}
# 功能 ⊢ {Test_Auto, Auto_Healer, Healer_Init}
# =============================================================================

from unittest.mock import patch

import pytest

from organs.D_Genesis.organs.auto_healer import AutoHealer


def test_auto_healer_identify_related_tests(tmp_path):
    healer = AutoHealer()

    # Mock repo root to use tmp_path
    with patch.object(healer, "_get_repo_root", return_value=str(tmp_path)):
        # Create a dummy src and test
        tests_dir = tmp_path / "tests"
        tests_dir.mkdir()

        target_file = tmp_path / "my_module.py"
        target_file.write_text("def foo(): return True")

        test_file = tests_dir / "test_my_module.py"
        test_file.write_text("import my_module\ndef test_foo(): assert my_module.foo()")

        related = healer._identify_related_tests(str(target_file))
        assert any("test_my_module.py" in r for r in related)


@pytest.mark.asyncio
async def test_auto_healer_sandbox_validation_success(tmp_path):
    healer = AutoHealer()

    # Put source in a subdirectory so pytest doesn't add it to sys.path
    src_dir = tmp_path / "src"
    src_dir.mkdir()
    target_file = src_dir / "calculator.py"
    target_file.write_text("def add(a, b): return a - b")

    test_dir = tmp_path / "tests"
    test_dir.mkdir()
    test_file = test_dir / "test_calculator.py"
    test_file.write_text("import calculator\ndef test_add(): assert calculator.add(2, 3) == 5")

    # Proposed fix
    fixed_code = "def add(a, b): return a + b"

    success, report = healer._run_sandbox_validation(
        str(target_file), fixed_code, related_tests=[str(test_file)]
    )

    assert success is True
    assert "passed" in report


@pytest.mark.asyncio
async def test_auto_healer_sandbox_validation_failure(tmp_path):
    healer = AutoHealer()

    src_dir = tmp_path / "src"
    src_dir.mkdir()
    target_file = src_dir / "calculator.py"
    target_file.write_text("# placeholder")

    test_dir = tmp_path / "tests"
    test_dir.mkdir()
    test_file = test_dir / "test_calculator.py"
    test_file.write_text("import calculator\ndef test_add(): assert calculator.add(2, 3) == 5")

    # Wrong fix: 2 * 3 = 6 != 5
    wrong_code = "def add(a, b): return a * b"

    success, report = healer._run_sandbox_validation(
        str(target_file), wrong_code, related_tests=[str(test_file)]
    )

    assert success is False
    assert "failed" in report
