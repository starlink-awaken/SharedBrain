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
# Test Instance Patching Safety ≡ Test
# 内涵 ≝ {Test, Instance, Patching, Safety}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestInstancePatchingSafety)}
# 功能 ⊢ {Test_Instance, Instance_Patching, Patching_Init}
# =============================================================================

import sys
from unittest.mock import MagicMock, patch

import pytest

from nucleus.Z_Microkernel.infrastructure.instance_surgeon import InstanceSurgeon


class MockAgentInstance:
    def __init__(self):
        self.is_executing = False
        self.data = 0

class NewAgentLogic:
    def process(self): return True

@pytest.mark.asyncio
async def test_idle_state_patching_safety():
    """Verify that busy agents are not patched."""
    surgeon = InstanceSurgeon()
    agent = MockAgentInstance()

    # Scenario 1: Agent is BUSY
    agent.is_executing = True

    success = surgeon.apply_patch(agent, NewAgentLogic)
    assert success is False
    assert not isinstance(agent, NewAgentLogic)

    # Scenario 2: Agent is IDLE
    agent.is_executing = False
    success = surgeon.apply_patch(agent, NewAgentLogic)
    assert success is True
    assert isinstance(agent, NewAgentLogic)

@pytest.mark.asyncio
async def test_hotloader_live_patch_integration(tmp_path, monkeypatch):
    """Verify end-to-end integration: reload file -> patch live instance."""
    from nucleus.Z_Microkernel.infrastructure.hot_loader import HotLoader
    from nucleus.Z_Microkernel.infrastructure.instance_registry import get_instance_registry

    # 1. Setup temporary module
    sys.dont_write_bytecode = True
    module_dir = tmp_path / "patch_pkg"
    module_dir.mkdir()
    (module_dir / "__init__.py").write_text("")
    module_file = module_dir / "patch_mod.py"
    module_file.write_text("class PatchAgent: \n    def run(self): return 'V1'")

    monkeypatch.syspath_prepend(str(tmp_path))
    try:
        import patch_pkg.patch_mod as pm
        agent = pm.PatchAgent()
        get_instance_registry().register(agent)

        assert agent.run() == 'V1'

        # 2. Update file to V2
        import time
        time.sleep(0.1)
        module_file.write_text("class PatchAgent: \n    def run(self): return 'V2'")

        # 3. Reload
        loader = HotLoader()
        # Mock event bus to avoid background tasks issues in tests
        with patch("nucleus.Z_Microkernel.organs.event_bus.get_event_bus"):
            await loader.safe_reload("patch_pkg.patch_mod")

        # 4. Verify live patch!
        assert agent.run() == 'V2'
        assert isinstance(agent, pm.PatchAgent)

    finally:
        sys.dont_write_bytecode = False
        if "patch_pkg.patch_mod" in sys.modules:
            del sys.modules["patch_pkg.patch_mod"]
        if "patch_pkg" in sys.modules:
            del sys.modules["patch_pkg"]

@pytest.mark.asyncio
async def test_hotloader_triggers_surgeon_wiring():
    """Verify that HotLoader triggers InstanceSurgeon wiring logic."""
    from nucleus.Z_Microkernel.infrastructure.hot_loader import HotLoader
    from nucleus.Z_Microkernel.infrastructure.instance_registry import get_instance_registry

    loader = HotLoader()
    registry = get_instance_registry()

    agent = MockAgentInstance()
    registry.register(agent)

    # New class definition (V2)
    class MockAgentClassV2:
        def new_method(self): return True

    with patch("importlib.reload", return_value=None), \
         patch("importlib.util.find_spec"), \
         patch("builtins.open", MagicMock()), \
         patch("inspect.getmembers", return_value=[("MockAgentInstance", MockAgentClassV2)]), \
         patch.object(loader, "validate_source", return_value=True), \
         patch.object(InstanceSurgeon, "apply_patch", return_value=True) as mock_surgeon_call:

        with patch.dict("sys.modules", {"test_mod": MagicMock()}):
            # Mock event bus
            with patch("nucleus.Z_Microkernel.organs.event_bus.get_event_bus"):
                await loader.safe_reload("test_mod")

            # Verify that surgeon was called for our instance
            assert mock_surgeon_call.called
            args, _ = mock_surgeon_call.call_args
            assert args[0] is agent
            assert args[1] is MockAgentClassV2
