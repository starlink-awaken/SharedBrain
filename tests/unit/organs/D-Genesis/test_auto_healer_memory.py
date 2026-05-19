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
# Test Auto Healer Memory ≡ Test
# 内涵 ≝ {Test, Auto, Healer, Memory}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestAutoHealerMemory)}
# 功能 ⊢ {Test_Auto, Auto_Healer, Healer_Init}
# =============================================================================

import logging
from pathlib import Path
from types import SimpleNamespace

import pytest

from organs.D_Genesis.organs.auto_healer import AutoHealer, HealingMetrics
from organs.D_Memory.organs.fact_graph import Graph

_REPO_ROOT = Path(__file__).resolve().parents[4]


def test_auto_healer_source_avoids_direct_fact_graph_import():
    source = (_REPO_ROOT / "organs" / "D-Genesis" / "organs" / "auto_healer.py").read_text(
        encoding="utf-8"
    )

    assert "from organs.D_Memory.organs.fact_graph import" not in source


@pytest.mark.asyncio
async def test_auto_healer_distills_procedural_memory(tmp_path, monkeypatch):
    """验证 AutoHealer 修复成功后是否产生程序性记忆。"""
    # 准备环境
    healer = AutoHealer()

    # 模拟沙盒验证始终成功
    def mock_run_sandbox(*args, **kwargs):
        return True, "Mock tests passed"

    monkeypatch.setattr(healer, "_run_sandbox_validation", mock_run_sandbox)

    # 模拟广播不报错
    async def mock_broadcast(*args, **kwargs):
        return {"status": "success"}

    monkeypatch.setattr(healer, "_broadcast_healing_fact", mock_broadcast)

    # 准备模拟文件
    target_file = tmp_path / "broken.py"
    target_file.write_text("def x(): pass")

    # 执行修复
    await healer.heal(
        failure_pattern="division by zero",
        target_file=str(target_file),
        proposed_code="def x(): return 1/1",
    )

    # 验证 FactGraph 是否存入了程序性记忆
    facts = Graph.query(pred="resolved_by")
    assert len(facts) > 0

    # 检查元数据
    found = False
    for f in facts:
        import json

        meta = json.loads(f["metadata"])
        if meta.get("type") == "procedural" and "division by zero" in meta.get("full_pattern", ""):
            found = True
            break
    assert found is True


def test_auto_healer_distillation_handles_fact_graph_loader_failure(monkeypatch):
    healer = AutoHealer()

    import importlib as stdlib_importlib

    original_import_module = stdlib_importlib.import_module

    def guarded_import(name: str, package: str | None = None):
        if name == "organs.D_Memory.organs.fact_graph":
            raise OSError("fact graph loader boom")
        return original_import_module(name, package)

    monkeypatch.setattr(
        "organs.D_Genesis.organs.auto_healer.importlib.import_module",
        guarded_import,
    )

    result = healer._distill_procedural_memory("division by zero", "broken.py", "---patch---")

    assert result is False


def test_auto_healer_distillation_propagates_custom_fact_graph_loader_failure(
    monkeypatch,
):
    healer = AutoHealer()

    class UnexpectedFactGraphLoaderError(OSError):
        pass

    import importlib as stdlib_importlib

    original_import_module = stdlib_importlib.import_module

    def guarded_import(name: str, package: str | None = None):
        if name == "organs.D_Memory.organs.fact_graph":
            raise UnexpectedFactGraphLoaderError("fact graph loader boom")
        return original_import_module(name, package)

    monkeypatch.setattr(
        "organs.D_Genesis.organs.auto_healer.importlib.import_module",
        guarded_import,
    )

    with pytest.raises(UnexpectedFactGraphLoaderError):
        healer._distill_procedural_memory("division by zero", "broken.py", "---patch---")


def test_auto_healer_distillation_handles_supported_fact_graph_getter_failure(
    monkeypatch,
):
    healer = AutoHealer()

    def failing_getter():
        raise RuntimeError("getter boom")

    monkeypatch.setattr(
        "organs.D_Genesis.organs.auto_healer.importlib.import_module",
        lambda *_args, **_kwargs: SimpleNamespace(get_graph=failing_getter),
    )

    result = healer._distill_procedural_memory("division by zero", "broken.py", "---patch---")

    assert result is False


def test_auto_healer_distillation_propagates_custom_fact_graph_getter_failure(
    monkeypatch,
):
    healer = AutoHealer()

    class UnexpectedFactGraphGetterError(RuntimeError):
        pass

    def failing_getter():
        raise UnexpectedFactGraphGetterError("getter boom")

    monkeypatch.setattr(
        "organs.D_Genesis.organs.auto_healer.importlib.import_module",
        lambda *_args, **_kwargs: SimpleNamespace(get_graph=failing_getter),
    )

    with pytest.raises(UnexpectedFactGraphGetterError):
        healer._distill_procedural_memory("division by zero", "broken.py", "---patch---")


@pytest.mark.asyncio
async def test_broadcast_healing_fact_degrades_on_supported_proposal_failure(monkeypatch, caplog):
    healer = AutoHealer()
    calls: list[str] = []

    class FakeRouter:
        @staticmethod
        async def call(uri, payload):
            calls.append(uri)
            if uri == "bos://gateway/healing/propose":
                raise OSError("coordinator unavailable")
            return {"status": "success"}

    monkeypatch.setattr("nucleus.Z_Microkernel.organs.uri_router.Router", FakeRouter)

    with caplog.at_level(logging.DEBUG):
        await healer._broadcast_healing_fact(
            "pattern", "---diff---", HealingMetrics(tests_run=1, tests_passed=1)
        )

    assert calls == [
        "bos://gateway/healing/propose",
        "bos://gateway/p2p/broadcast",
    ]
    assert "Federation healing proposal failed" in caplog.text


@pytest.mark.asyncio
async def test_broadcast_healing_fact_degrades_on_supported_broadcast_failure(monkeypatch, caplog):
    healer = AutoHealer()
    calls: list[str] = []

    class FakeRouter:
        @staticmethod
        async def call(uri, payload):
            calls.append(uri)
            if uri == "bos://gateway/healing/propose":
                return {"patch_id": "patch-1"}
            raise OSError("p2p unavailable")

    monkeypatch.setattr("nucleus.Z_Microkernel.organs.uri_router.Router", FakeRouter)

    with caplog.at_level(logging.DEBUG):
        await healer._broadcast_healing_fact(
            "pattern", "---diff---", HealingMetrics(tests_run=1, tests_passed=1)
        )

    assert calls == [
        "bos://gateway/healing/propose",
        "bos://gateway/p2p/broadcast",
    ]
    assert "Failed to broadcast healing fact" in caplog.text


@pytest.mark.asyncio
async def test_broadcast_healing_fact_propagates_custom_proposal_failure(monkeypatch):
    healer = AutoHealer()

    class UnexpectedProposalError(RuntimeError):
        pass

    class FakeRouter:
        @staticmethod
        async def call(uri, payload):
            if uri == "bos://gateway/healing/propose":
                raise UnexpectedProposalError("boom")
            return {"status": "success"}

    monkeypatch.setattr("nucleus.Z_Microkernel.organs.uri_router.Router", FakeRouter)

    with pytest.raises(UnexpectedProposalError):
        await healer._broadcast_healing_fact(
            "pattern", "---diff---", HealingMetrics(tests_run=1, tests_passed=1)
        )


@pytest.mark.asyncio
async def test_broadcast_healing_fact_propagates_custom_broadcast_failure(monkeypatch):
    healer = AutoHealer()

    class UnexpectedBroadcastError(OSError):
        pass

    class FakeRouter:
        @staticmethod
        async def call(uri, payload):
            if uri == "bos://gateway/healing/propose":
                return {"patch_id": "patch-1"}
            raise UnexpectedBroadcastError("boom")

    monkeypatch.setattr("nucleus.Z_Microkernel.organs.uri_router.Router", FakeRouter)

    with pytest.raises(UnexpectedBroadcastError):
        await healer._broadcast_healing_fact(
            "pattern", "---diff---", HealingMetrics(tests_run=1, tests_passed=1)
        )
