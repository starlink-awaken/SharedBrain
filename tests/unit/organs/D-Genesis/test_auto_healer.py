import pytest

from organs.D_Genesis.organs.auto_healer import AutoHealer


def test_auto_healer_sandbox_validation(tmp_path):
    """验证自动修复机制的沙盒验证闭环。"""
    healer = AutoHealer()

    # 模拟一个有语法错误的文件
    bad_file = tmp_path / "bad.py"
    bad_file.write_text("def missing_colon()\n    pass")

    # 因为我们现在只进行 py_compile 测试，如果提供正确的代码，应该验证通过
    good_code = "def fixed_colon():\n    pass\n"

    success, report = healer._run_sandbox_validation(str(bad_file), good_code)
    assert success is True
    assert "Syntax check" in report and "passed" in report

    # 验证失败的情况
    bad_code = "def still_bad()\n    return 1"
    success, report = healer._run_sandbox_validation(str(bad_file), bad_code)
    assert success is False
    assert "SyntaxError" in report or "Syntax error" in report


@pytest.mark.asyncio
async def test_auto_healer_file_not_found():
    healer = AutoHealer()
    res = await healer.heal("pattern", "nonexistent_file.py")
    assert res["status"] == "error"
