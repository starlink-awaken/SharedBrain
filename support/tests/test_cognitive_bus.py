"""tests/test_cognitive_bus.py — CognitiveBus v1.3.0 接口完整性测试"""
import sys
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "Z-Spore" / "engine"))
sys.path.insert(0, str(Path(__file__).parent.parent / "Z-Spore" / "init"))
sys.path.insert(0, str(Path(__file__).parent.parent / "Z-Microkernel" / "organs"))


def test_cognitive_bus_importable():
    import cognitive_bus  # noqa: F401
    assert hasattr(cognitive_bus, "CognitiveBus")
    assert hasattr(cognitive_bus, "Bus")


def test_version_at_least_1_2():
    import re
    src = (Path(__file__).parent.parent / "Z-Spore" / "engine" / "cognitive_bus.py").read_text()
    m = re.search(r"Version:\s+(\d+\.\d+)", src)
    assert m, "Version field not found"
    major, minor = int(m.group(1).split(".")[0]), int(m.group(1).split(".")[1])
    assert (major, minor) >= (1, 2), f"Expected >= v1.2, got v{m.group(1)}"


def test_set_persona_valid(tmp_path, monkeypatch):
    monkeypatch.setenv("BOS_ROOT", str(tmp_path))
    import importlib
    import cognitive_bus
    importlib.reload(cognitive_bus)
    bus = cognitive_bus.CognitiveBus()
    bus.set_persona("@Builder")
    assert bus.active_persona == "@Builder"
    bus.set_persona("@Sage")
    assert bus.active_persona == "@Sage"


def test_set_persona_invalid(tmp_path, monkeypatch):
    monkeypatch.setenv("BOS_ROOT", str(tmp_path))
    import importlib, cognitive_bus
    importlib.reload(cognitive_bus)
    bus = cognitive_bus.CognitiveBus()
    with pytest.raises(ValueError, match="Unknown persona"):
        bus.set_persona("@Ghost")


def test_think_possession_mode_returns_none(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("BOS_ROOT", str(tmp_path))
    import importlib, cognitive_bus
    importlib.reload(cognitive_bus)
    bus = cognitive_bus.CognitiveBus(mode="Possession")
    result = bus.think("test prompt")
    assert result is None
    captured = capsys.readouterr()
    assert "POSSESSION" in captured.out


def test_scribe_callable(tmp_path, monkeypatch):
    monkeypatch.setenv("BOS_ROOT", str(tmp_path))
    import importlib, cognitive_bus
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
    import importlib, cognitive_bus
    importlib.reload(cognitive_bus)
    bus = cognitive_bus.CognitiveBus(mode="Possession")
    assert callable(bus.distill)
    result = bus.distill({"raw": "data"}, focus="Logic")
    assert isinstance(result, dict), "distill() must return a dict"
    assert result["focus"] == "Logic"
    assert "mode" in result


def test_z_microkernel_symlink_points_to_z_spore():
    """Verify Z-Microkernel/organs/cognitive_bus.py is a symlink to Z-Spore/engine"""
    link = Path(__file__).parent.parent / "Z-Microkernel" / "organs" / "cognitive_bus.py"
    assert link.is_symlink(), "cognitive_bus.py should be a symlink (SSOT = Z-Spore/engine)"
    target = link.resolve()
    assert "Z-Spore" in str(target), f"symlink should point to Z-Spore, got: {target}"
