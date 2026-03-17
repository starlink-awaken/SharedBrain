import pytest
import os
from organs.D_Genesis.organs.auto_healer import AutoHealer

def test_identify_related_tests():
    """验证能够自动识别文件的关联测试。"""
    healer = AutoHealer()
    # 针对 organs/D-Execution/organs/metabolic_monitor.py
    target = "organs/D-Execution/organs/metabolic_monitor.py"
    tests = healer._identify_related_tests(target)
    
    assert len(tests) >= 1
    # 现在支持 grep，应该能找到
    assert any("test_metabolic_shield.py" in t for t in tests)

@pytest.mark.asyncio
async def test_full_healing_loop_with_pytest(tmp_path):
    """验证包含 pytest 验证的完整自愈链路。"""
    healer = AutoHealer()
    
    # 准备隔离的目录结构以避免导入冲突
    src_dir = tmp_path / "src"
    src_dir.mkdir()
    test_dir = tmp_path / "tests"
    test_dir.mkdir()
    
    # 准备一个包含 Bug 的文件
    src_file = src_dir / "healed_logic.py"
    src_file.write_text("def mul(a, b): return a + b  # Bug: should be *")
    
    # 准备对应的测试文件
    test_file = test_dir / "test_healed_logic.py"
    test_file.write_text("from healed_logic import mul\ndef test_mul(): assert mul(2, 3) == 6")
    
    # 修复代码
    fixed_code = "def mul(a, b): return a * b"
    
    # 执行验证。related_tests 指向 test_dir 下的文件
    # _run_sandbox_validation 会把 healed_logic.py 放入 sandbox 并加到 PYTHONPATH
    # 这样 test_healed_logic.py 导入的就是 sandbox 里的版本
    success, report = healer._run_sandbox_validation(str(src_file), fixed_code, related_tests=[str(test_file)])
    
    assert success is True, f"Report: {report}"
    assert "logic validation passed" in report.lower()

def test_auto_healer_heal_not_found():
    """验证 heal 处理文件不存在的情况。"""
    healer = AutoHealer()
    result = healer.heal("pattern", "non_existent_file.py")
    assert result["status"] == "error"
    assert "not found" in result["message"]

def test_auto_healer_heal_success_flow(tmp_path):
    """验证 heal 的成功流程（带模拟补丁）。"""
    healer = AutoHealer()
    # 模拟环境：创建一个文件
    f = tmp_path / "to_heal.py"
    f.write_text("print('hello')")
    
    # 运行 heal (目前补丁生成是 placeholder，会成功)
    result = healer.heal("some failure", str(f))
    assert result["status"] == "success"
    assert "Patch applied" in result["action"]
