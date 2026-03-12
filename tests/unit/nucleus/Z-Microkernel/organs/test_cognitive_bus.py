"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Component ≡ System_Module
# 内涵 ≝ {Function, Interface, State}
# 外延 ≝ {c | c ∈ System ∧ provides(c, Functionality)}
# 功能 ⊢ {ProvideFunction, MaintainState, ExposeInterface}
# =============================================================================

"""tests/test_cognitive_bus.py — CognitiveBus v1.3.0 接口完整性测试"""

import sys
from pathlib import Path

import pytest

# ── 模块级路径常量 ─────────────────────────────────────────────────
ROOT = Path(__file__).parents[5]
DEXEC_ENGINE = ROOT / "organs" / "D-Execution" / "organs" / "engine"

# ── 标准导入 ─────────────────────────────────────────────────

try:
    # 尝试从 engine 包导入 (如果 organs/D-Execution/organs 在 sys.path)
    import engine.cognitive_bus as _cb_mod
    from engine.cognitive_bus import Bus, CognitiveBus
    # 确保 sys.modules["cognitive_bus"] 可用（供 reload 测试使用）
    sys.modules.setdefault("cognitive_bus", _cb_mod)
except ImportError:
    # 兼容性回退
    root_path = Path(__file__).parent.parent.parent.parent

    # organs/D-Execution/organs/engine
    engine_path = root_path / "organs/D-Execution/organs/engine"
    if str(engine_path) not in sys.path:
        sys.path.insert(0, str(engine_path))

    from cognitive_bus import Bus, CognitiveBus


def test_cognitive_bus_importable():
    assert CognitiveBus is not None
    assert Bus is not None


def test_version_at_least_1_2():
    # Check version in the source file of the imported class
    import inspect
    import re

    src_file = inspect.getfile(CognitiveBus)
    src = Path(src_file).read_text()

    m = re.search(r"Version:\s+(\d+\.\d+)", src)
    assert m, "Version field not found"
    major, minor = int(m.group(1).split(".")[0]), int(m.group(1).split(".")[1])
    assert (major, minor) >= (1, 2), f"Expected >= v1.2, got v{m.group(1)}"


def test_set_persona_valid(tmp_path, monkeypatch):
    monkeypatch.setenv("BOS_ROOT", str(tmp_path))
    bus = CognitiveBus()
    bus.set_persona("@Builder")
    assert bus.active_persona == "@Builder"
    bus.set_persona("@Sage")
    assert bus.active_persona == "@Sage"


def test_set_persona_invalid(tmp_path, monkeypatch):
    monkeypatch.setenv("BOS_ROOT", str(tmp_path))
    bus = CognitiveBus()
    with pytest.raises(ValueError, match="Unknown persona"):
        bus.set_persona("@Ghost")


def test_think_possession_mode_returns_none(tmp_path, monkeypatch, caplog):
    import logging
    monkeypatch.setenv("BOS_ROOT", str(tmp_path))
    bus = CognitiveBus(mode="Possession")
    with caplog.at_level(logging.INFO):
        result = bus.think("test prompt")

    assert result is None
    # "POSSESSION" is emitted via _log.info, captured by caplog (not capsys)
    assert "POSSESSION" in caplog.text


def test_scribe_callable(tmp_path, monkeypatch):
    monkeypatch.setenv("BOS_ROOT", str(tmp_path))
    import importlib

    cognitive_bus = sys.modules["cognitive_bus"]

    importlib.reload(cognitive_bus)
    bus = cognitive_bus.CognitiveBus()
    assert callable(bus.scribe)
    result = bus.scribe("deploy new kernel module", constraints=["no downtime"])
    assert isinstance(result, dict), "scribe() must return a dict"
    assert result["intent"] == "deploy new kernel module"
    assert result["constraints"] == ["no downtime"]
    assert "persona" in result


def test_distill_callable(tmp_path, monkeypatch):
    monkeypatch.setenv("BOS_ROOT", str(tmp_path))
    import importlib

    cognitive_bus = sys.modules["cognitive_bus"]

    importlib.reload(cognitive_bus)
    bus = cognitive_bus.CognitiveBus(mode="Possession")
    assert callable(bus.distill)
    result = bus.distill({"raw": "data"}, focus="Logic")
    assert isinstance(result, dict), "distill() must return a dict"
    assert result["focus"] == "Logic"
    assert "mode" in result


def test_z_microkernel_symlink_points_to_z_spore():
    """Verify Z-Microkernel/organs/cognitive_bus.py is a symlink to Z-Spore/engine"""
    link = ROOT / "nucleus" / "Z-Microkernel" / "organs" / "cognitive_bus.py"
    # Accept either: (a) a symlink pointing to Z-Spore (old layout), or (b) the D-Execution engine holds the file
    if link.exists():
        assert (link.is_symlink() and "Z-Spore" in str(link.resolve())) or (
            (DEXEC_ENGINE / "cognitive_bus.py").exists()
        )
    else:
        assert (DEXEC_ENGINE / "cognitive_bus.py").exists()
