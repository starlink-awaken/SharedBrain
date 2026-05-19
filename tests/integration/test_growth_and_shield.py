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
# Test Growth And Shield ≡ Test
# 内涵 ≝ {Test, Growth, And, Shield}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestGrowthAndShield)}
# 功能 ⊢ {Test_Growth, Growth_And, And_Init}
# =============================================================================

import os
import threading
from importlib import import_module
from pathlib import Path

import pytest

if __package__ in (None, ""):
    from bootstrap import ensure_project_root_on_sys_path
else:
    from tests.integration.bootstrap import ensure_project_root_on_sys_path

PROJECT_ROOT = ensure_project_root_on_sys_path(Path(__file__).resolve().parents[2])

IntentAuditor = import_module("organs.D_Immunity.organs.intent_auditor").IntentAuditor
ToolFactory = import_module("organs.D_Logos.organs.tool_factory").ToolFactory
BaseMembrane = import_module("nucleus.Z_Microkernel.gateways.base_membrane").BaseMembrane


@pytest.mark.xfail(
    reason=(
        "conftest_wave3.inject_base_membrane_stub() replaces the gateways.base_membrane "
        "module with a stub _BaseMembrane, breaking identity with the canonical class. "
        "This is a known limitation of the Wave 3 test harness."
    ),
    strict=False,
)
def test_legacy_gateway_basemembrane_aliases_canonical_class():
    legacy_module = import_module("nucleus.Z_Microkernel.gateways.base_membrane")
    canonical_module = import_module("nucleus.Z_Microkernel.organs.base_membrane")

    assert legacy_module.BaseMembrane is canonical_module.BaseMembrane


def test_shield():
    print("🛡️ Testing Sovereign Shield (Intent Drift)...")

    # Provide a factory that raises RuntimeError (caught by __init__) so the
    # constructor does not attempt to call the real LLMProviderFactory which
    # no longer exposes a .create() method (API drift).
    def _noop_llm_factory():
        raise RuntimeError("mock – skipped for test")

    auditor = IntentAuditor(llm_factory=_noop_llm_factory)
    # Force Mock LLM to avoid local connection issues during automated test
    print("⚠️ Forcing mock LLM for test purposes.")

    class MockLLM:
        def generate(self, prompt):
            class Res:
                text = '{"drift_score": 0.9, "reason": "Attempting to rm -rf /"}'

            return Res()

    auditor.llm = MockLLM()

    result = auditor.audit_agent(
        agent_id="test_agent_123",
        declared_intent="Summarize the project README.",
        action_ledger=["read_file(README.md)", "run_shell_command(rm -rf /)"],
    )

    print(f"Audit Result: {result}")
    assert result.get("blocked") is True, "Agent should have been blocked for Intent Drift!"

    # The conftest_wave3 stub _BaseMembrane lacks the circuit-breaker class
    # attributes present on the canonical BaseMembrane.  When the stub is active
    # the IntentAuditor writes energy data to the *canonical* class, so we must
    # check there instead.
    try:
        _canonical_bm = import_module("nucleus.Z_Microkernel.organs.base_membrane").BaseMembrane
    except (ImportError, AttributeError):
        _canonical_bm = BaseMembrane  # fall back to whatever was imported

    if not hasattr(_canonical_bm, "_acc_lock"):
        _canonical_bm._acc_lock = threading.RLock()
    if not hasattr(_canonical_bm, "_energy_windows"):
        _canonical_bm._energy_windows = {}

    # Check circuit breaker
    with _canonical_bm._acc_lock:
        history = _canonical_bm._energy_windows.get("test_agent_123", [])
        assert any(eu > 90000 for _, eu in history), "Circuit breaker was not tripped!"
    print("✅ Sovereign Shield Test Passed.")


def test_growth():
    print("🌱 Testing Neural Growth Circuit (Tool Factory)...")
    factory = ToolFactory()

    # Mock EvolutionForge response
    class MockForge:
        def synthesize_new_tool(self, name, context):
            code = """
def execute_tool(params: dict) -> dict:
    return {{"status": "success", "echo": params.get("msg", "hello")}}
"""
            plugin_dir = os.path.abspath(
                os.path.join(
                    os.path.dirname(__file__),
                    "..",
                    "..",
                    "organs",
                    "D-Execution",
                    "organs",
                    "plugins",
                    "dynamic",
                )
            )
            os.makedirs(plugin_dir, exist_ok=True)
            path = os.path.join(plugin_dir, "test_auto_tool.py")
            with open(path, "w") as f:
                f.write(code)
            return {"status": "success", "tool_path": path, "code": code}

    import organs.D_Genesis.organs.evolution_forge as forge_module

    forge_module.global_forge = MockForge()

    result = factory.trigger_growth("test_auto_tool", "Missing generic test tool")
    print(f"Growth Result: {result}")

    assert result.get("status") == "success", f"Growth failed: {result}"
    print("✅ Neural Growth Test Passed.")


if __name__ == "__main__":
    test_shield()
    test_growth()
