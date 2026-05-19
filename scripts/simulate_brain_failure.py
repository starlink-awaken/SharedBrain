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
# Simulate Brain Failure ≡ Module
# 内涵 ≝ {Simulate, Brain, Failure}
# 外延 ≝ {e | e ∈ Scripts ∧ implements(e, SimulateBrainFailure)}
# 功能 ⊢ {Simulate_Brain, Brain_Failure, Failure_Init}
# =============================================================================

import asyncio
import importlib.util
import sys
from pathlib import Path
from unittest.mock import patch

if __package__ in {None, ""}:
    _bootstrap_path = Path(__file__).with_name("bootstrap.py")
    _bootstrap_spec = importlib.util.spec_from_file_location("scripts_bootstrap", _bootstrap_path)
    assert _bootstrap_spec is not None
    assert _bootstrap_spec.loader is not None
    _bootstrap_module = importlib.util.module_from_spec(_bootstrap_spec)
    _bootstrap_spec.loader.exec_module(_bootstrap_module)
    ensure_project_root_on_sys_path = _bootstrap_module.ensure_project_root_on_sys_path
else:
    from .bootstrap import ensure_project_root_on_sys_path


async def main():
    ensure_project_root_on_sys_path()
    from organs.D_Execution.organs.llm.lmstudio_provider import LMStudioProvider
    from organs.D_Execution.organs.llm.provider import LLMRequest, MockLLMProvider
    from organs.D_Execution.organs.llm.provider_factory import LLMProviderFactory

    print("🧠 Scenario: Resilience - Primary Brain Failure (LMStudio 500)")

    factory = LLMProviderFactory()

    # 1. Manually register providers for this simulation process
    factory.register_provider("lmstudio", LMStudioProvider(), priority=0)
    # Ensure Mock is also in the registry
    if "mock" not in factory.get_all_providers():
        factory.register_provider("mock", MockLLMProvider(), priority=2)

    print("Step 1: Simulating LMStudio HTTP 500 Error...")

    # We patch the generate method of LMStudioProvider
    # Note: We must patch the method actually called by async_generate (which is generate by default)
    with patch("organs.D_Execution.organs.llm.lmstudio_provider.LMStudioProvider.generate") as mock_gen:
        # Simulate a crash/server error
        mock_gen.side_effect = Exception("HTTP 500: Internal Server Error (Simulated)")

        print("Step 2: Initiating task with multi-provider fallback loop...")

        request = LLMRequest(prompt="Analyze longevity biomarkers")

        # Priority for this test
        priority = ["lmstudio", "mock"]
        chosen_provider = None

        for p_name in priority:
            print(f"   [Orchestrator] Attempting to acquire brain: {p_name}...")
            try:
                provider = factory.get_provider(p_name)

                # Use the ASYNC interface for acquisition check
                # This will call the patched generate() in a threadpool for LMStudio,
                # which will raise the Exception.
                await provider.async_generate(request)

                chosen_provider = p_name
                print(f"   ✅ [Orchestrator] Successfully acquired and verified brain: {p_name}")
                break
            except Exception as e:  # noqa: BLE001 — deliberate simulation of any provider failure
                print(f"   ⚠️  [Orchestrator] Brain {p_name} failed: {e}")
                print("   [Resilience] Triggering automatic fallback to next available...")
                continue

        if chosen_provider == "mock":
            print(f"\n✅ Final Verification: System successfully recovered from LMStudio crash by falling back to {chosen_provider}.")
        else:
            print(f"\n❌ Final Verification: Resilience protocol failed. Chosen: {chosen_provider}")
            sys.exit(1)

    print("\nSuccess: Resilience & Stress Test (Steps 22-23) passed.")

if __name__ == "__main__":
    asyncio.run(main())
