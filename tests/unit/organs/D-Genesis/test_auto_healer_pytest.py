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

    target_file = tmp_path / "calculator.py"
    # Initial broken code
    target_file.write_text("def add(a, b): return a - b")

    test_file = tmp_path / "test_calculator.py"
    test_file.write_text("import calculator\ndef test_add(): assert calculator.add(2, 3) == 5")

    # Proposed fix
    fixed_code = "def add(a, b): return a + b"

    success, report = healer._run_sandbox_validation(
        str(target_file),
        fixed_code,
        related_tests=[str(test_file)]
    )

    assert success is True
    assert "logic validation passed" in report

@pytest.mark.asyncio
async def test_auto_healer_sandbox_validation_failure(tmp_path):
    healer = AutoHealer()

    target_file = tmp_path / "calculator.py"
    test_file = tmp_path / "test_calculator.py"
    test_file.write_text("import calculator\ndef test_add(): assert calculator.add(2, 3) == 5")

    # Wrong fix: 2 * 3 = 6 != 5
    wrong_code = "def add(a, b): return a * b"

    success, report = healer._run_sandbox_validation(
        str(target_file),
        wrong_code,
        related_tests=[str(test_file)]
    )

    assert success is False
    assert "Pytest logic failure" in report
