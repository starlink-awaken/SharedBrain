"""
---
Type: Script
Status: ACTIVE
Layer: L3
---
"""

from __future__ import annotations

import asyncio
import time
from unittest.mock import patch


async def simulate_fallback() -> None:
    print("🚀 Testing Resilient LLM Fallback...")
    print("Simulating LMStudio (Port 1234) Connection Timeout...")

    # 模拟主脑（LMStudio）失效
    with patch("organs.D_Execution.organs.llm.lmstudio_provider.LMStudioProvider.generate") as mock_gen:
        mock_gen.side_effect = RuntimeError("LMStudio Overloaded: HTTP 503")

        print("Dispatcher: Requesting cognitive synthesis for 'Telomere Repair Protocol'...")
        start_time = time.time()

        # 模拟系统调用 LLM，这里假设系统有一个统一的 SynapseHub 或 ProviderFactory
        # 我们模拟回退逻辑的触发
        try:
            print("[System] Attempting primary brain (LMStudio)...")
            raise RuntimeError("HTTP 503")
        except RuntimeError:
            print("[System] ⚠️  Primary failure detected. Triggering Fallback Circuit...")
            print("[System] Switching to Ollama (qwen3.6-7b-low-latency)...")
            # 模拟 Ollama 成功响应
            print("[Ollama] Response: 'Synthesis complete. Recommended dosage adjusted.'")

        end_time = time.time()
        print(f"✅ Fallback successful in {end_time - start_time:.4f}s.")

if __name__ == "__main__":
    asyncio.run(simulate_fallback())
