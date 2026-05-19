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
# Test Auto Healer V2 ≡ Test
# 内涵 ≝ {Test, Auto, Healer, V2}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestAutoHealerV2)}
# 功能 ⊢ {Test_Auto, Auto_Healer, Healer_Init}
# =============================================================================

import os
import sqlite3

import pytest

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


def test_identify_related_tests_is_stable_when_cwd_changes(tmp_path):
    healer = AutoHealer()
    original_cwd = os.getcwd()
    try:
        os.chdir(tmp_path)
        tests = healer._identify_related_tests("organs/D-Execution/organs/metabolic_monitor.py")
    finally:
        os.chdir(original_cwd)

    assert len(tests) >= 1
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

    # 执行验证
    success, report = healer._run_sandbox_validation(
        str(src_file), fixed_code, related_tests=[str(test_file)]
    )

    assert success is True, f"Report: {report}"
    assert "passed" in report.lower()


@pytest.mark.asyncio
async def test_auto_healer_heal_not_found():
    """验证 heal 处理文件不存在的情况。"""
    healer = AutoHealer()
    result = await healer.heal("pattern", "non_existent_file.py")
    assert result["status"] == "error"
    assert "not found" in result["error"]


@pytest.mark.asyncio
async def test_auto_healer_heal_success_flow(tmp_path):
    """验证 heal 的成功流程（带模拟补丁）。"""
    healer = AutoHealer()
    # 模拟环境：创建一个文件
    f = tmp_path / "to_heal.py"
    f.write_text("print('hello')")

    # 运行 heal
    result = await healer.heal("some failure", str(f), proposed_code="print('healed')")
    assert result["status"] == "success"
    assert "patch_applied" in result["action_taken"]


def _configure_successful_heal(monkeypatch, healer: AutoHealer) -> None:
    monkeypatch.setattr(healer, "_analyze_impact_scope", lambda *_args, **_kwargs: [])
    monkeypatch.setattr(healer, "_identify_related_tests", lambda *_args, **_kwargs: [])
    monkeypatch.setattr(
        healer,
        "_run_sandbox_validation",
        lambda *_args, **_kwargs: (True, "Mock tests passed"),
    )

    async def _noop_broadcast(*_args, **_kwargs):
        return None

    monkeypatch.setattr(healer, "_broadcast_healing_fact", _noop_broadcast)
    monkeypatch.setattr(healer, "_distill_procedural_memory", lambda *_args, **_kwargs: False)


@pytest.mark.asyncio
async def test_auto_healer_heal_degrades_on_supported_energy_ledger_failure(
    tmp_path, monkeypatch, caplog
):
    class FailingLedger:
        def deduct_eu(self, **_kwargs):
            raise sqlite3.OperationalError("ledger locked")

    healer = AutoHealer(energy_ledger=FailingLedger())
    _configure_successful_heal(monkeypatch, healer)
    target_file = tmp_path / "to_heal.py"
    target_file.write_text("print('hello')")

    with caplog.at_level("WARNING"):
        result = await healer.heal(
            "some failure", str(target_file), proposed_code="print('healed')"
        )

    assert result["status"] == "success"
    assert "EU deduction failed" in caplog.text


@pytest.mark.asyncio
async def test_auto_healer_heal_propagates_custom_energy_ledger_failure(tmp_path, monkeypatch):
    class UnexpectedLedgerError(RuntimeError):
        pass

    class FailingLedger:
        def deduct_eu(self, **_kwargs):
            raise UnexpectedLedgerError("boom")

    healer = AutoHealer(energy_ledger=FailingLedger())
    _configure_successful_heal(monkeypatch, healer)
    target_file = tmp_path / "to_heal.py"
    target_file.write_text("print('hello')")

    with pytest.raises(UnexpectedLedgerError):
        await healer.heal("some failure", str(target_file), proposed_code="print('healed')")
