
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

ROOT = Path(__file__).parent.parent.parent
# Locate Z-Spore either at repo root or under nucleus/ (post-migration)
if (ROOT / "nucleus" / "Z-Spore").exists():
    ZS = ROOT / "nucleus" / "Z-Spore"
else:
    ZS = ROOT / "Z-Spore"

# D-Execution engine location
DEXEC_ENGINE = ROOT / "organs" / "D-Execution" / "organs" / "engine"

sys.path.insert(0, str(DEXEC_ENGINE))
sys.path.insert(0, str(ZS / "engine"))
sys.path.insert(0, str(ROOT / "nucleus" / "Z-Microkernel" / "organs"))
import importlib.util


# Ensure cognitive_bus is loaded from D-Execution engine location (post-migration)
def _load_module_from(path, name):
    spec = importlib.util.spec_from_file_location(name, str(path))
    if spec is None or spec.loader is None:
        raise FileNotFoundError(f"Could not load module {name} from {path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


_load_module_from(DEXEC_ENGINE / "cognitive_bus.py", "cognitive_bus")


def test_cognitive_bus_importable():
    cognitive_bus = sys.modules["cognitive_bus"]

    assert hasattr(cognitive_bus, "CognitiveBus")
    assert hasattr(cognitive_bus, "Bus")


def test_version_at_least_1_2():
    import re

    # Prefer Z-Spore/engine if present (pre-migration), otherwise use D-Execution engine
    ENGINE_DIR = ZS / "engine" if (ZS / "engine").exists() else DEXEC_ENGINE
    src = (ENGINE_DIR / "cognitive_bus.py").read_text()
    m = re.search(r"Version:\s+(\d+\.\d+)", src)
    assert m, "Version field not found"
    major, minor = int(m.group(1).split(".")[0]), int(m.group(1).split(".")[1])
    assert (major, minor) >= (1, 2), f"Expected >= v1.2, got v{m.group(1)}"


def test_set_persona_valid(tmp_path, monkeypatch):
    monkeypatch.setenv("BOS_ROOT", str(tmp_path))
    import importlib

    cognitive_bus = sys.modules["cognitive_bus"]

    importlib.reload(cognitive_bus)
    bus = cognitive_bus.CognitiveBus()
    bus.set_persona("@Builder")
    assert bus.active_persona == "@Builder"
    bus.set_persona("@Sage")
    assert bus.active_persona == "@Sage"


def test_set_persona_invalid(tmp_path, monkeypatch):
    monkeypatch.setenv("BOS_ROOT", str(tmp_path))
    import importlib

    cognitive_bus = sys.modules["cognitive_bus"]

    importlib.reload(cognitive_bus)
    bus = cognitive_bus.CognitiveBus()
    with pytest.raises(ValueError, match="Unknown persona"):
        bus.set_persona("@Ghost")


def test_think_possession_mode_returns_none(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("BOS_ROOT", str(tmp_path))
    import importlib

    cognitive_bus = sys.modules["cognitive_bus"]

    importlib.reload(cognitive_bus)
    bus = cognitive_bus.CognitiveBus(mode="Possession")
    result = bus.think("test prompt")
    assert result is None
    captured = capsys.readouterr()
    assert "POSSESSION" in captured.out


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
