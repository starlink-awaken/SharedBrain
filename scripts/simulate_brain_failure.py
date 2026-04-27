import asyncio
import sys
import os
from pathlib import Path
from unittest.mock import MagicMock, patch

# Add project root to sys.path
sys.path.append(str(Path(__file__).parent.parent))

from organs.D_Execution.organs.llm.provider_factory import LLMProviderFactory
from organs.D_Execution.organs.llm.lmstudio_provider import LMStudioProvider
from organs.D_Execution.organs.llm.provider import LLMRequest, LLMResponse, MockLLMProvider

async def main():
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
            except Exception as e:
                print(f"   ⚠️  [Orchestrator] Brain {p_name} failed: {e}")
                print(f"   [Resilience] Triggering automatic fallback to next available...")
                continue

        if chosen_provider == "mock":
            print(f"\n✅ Final Verification: System successfully recovered from LMStudio crash by falling back to {chosen_provider}.")
        else:
            print(f"\n❌ Final Verification: Resilience protocol failed. Chosen: {chosen_provider}")
            sys.exit(1)

    print("\nSuccess: Resilience & Stress Test (Steps 22-23) passed.")

if __name__ == "__main__":
    asyncio.run(main())
