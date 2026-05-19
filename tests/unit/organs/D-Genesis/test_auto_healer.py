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
# Test Auto Healer ≡ Test
# 内涵 ≝ {Test, Auto, Healer}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestAutoHealer)}
# 功能 ⊢ {Test_Auto, Auto_Healer, Healer_Init}
# =============================================================================

import os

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


def test_analyze_impact_scope_degrades_on_supported_file_read_failure(tmp_path, monkeypatch):
    healer = AutoHealer()
    src_dir = tmp_path / "src"
    src_dir.mkdir()
    target_file = src_dir / "target.py"
    target_file.write_text("def target():\n    return True\n")
    consumer_file = src_dir / "consumer.py"
    consumer_file.write_text("import target\n")
    monkeypatch.setattr(healer, "_get_repo_root", lambda: str(tmp_path))

    real_open = open

    def guarded_open(path, *args, **kwargs):
        if os.fspath(path) == str(consumer_file):
            raise PermissionError("denied")
        return real_open(path, *args, **kwargs)

    monkeypatch.setattr("builtins.open", guarded_open)

    assert healer._analyze_impact_scope(str(target_file)) == []


def test_analyze_impact_scope_degrades_on_supported_walk_failure(tmp_path, monkeypatch):
    healer = AutoHealer()
    monkeypatch.setattr(healer, "_get_repo_root", lambda: str(tmp_path))

    def failing_walk(_root):
        raise OSError("walk unavailable")

    monkeypatch.setattr("organs.D_Genesis.organs.auto_healer.os.walk", failing_walk)

    assert healer._analyze_impact_scope(str(tmp_path / "target.py")) == []


def test_analyze_impact_scope_propagates_custom_file_read_failure(tmp_path, monkeypatch):
    healer = AutoHealer()
    src_dir = tmp_path / "src"
    src_dir.mkdir()
    target_file = src_dir / "target.py"
    target_file.write_text("def target():\n    return True\n")
    consumer_file = src_dir / "consumer.py"
    consumer_file.write_text("import target\n")
    monkeypatch.setattr(healer, "_get_repo_root", lambda: str(tmp_path))

    class UnexpectedScanError(OSError):
        pass

    real_open = open

    def guarded_open(path, *args, **kwargs):
        if os.fspath(path) == str(consumer_file):
            raise UnexpectedScanError("boom")
        return real_open(path, *args, **kwargs)

    monkeypatch.setattr("builtins.open", guarded_open)

    with pytest.raises(UnexpectedScanError):
        healer._analyze_impact_scope(str(target_file))


def test_analyze_impact_scope_propagates_custom_walk_failure(tmp_path, monkeypatch):
    healer = AutoHealer()
    monkeypatch.setattr(healer, "_get_repo_root", lambda: str(tmp_path))

    class UnexpectedWalkError(OSError):
        pass

    def failing_walk(_root):
        raise UnexpectedWalkError("boom")

    monkeypatch.setattr("organs.D_Genesis.organs.auto_healer.os.walk", failing_walk)

    with pytest.raises(UnexpectedWalkError):
        healer._analyze_impact_scope(str(tmp_path / "target.py"))
