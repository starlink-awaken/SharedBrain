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
# Run Council Debate ≡ Module
# 内涵 ≝ {Run, Council, Debate}
# 外延 ≝ {e | e ∈ Scripts ∧ implements(e, RunCouncilDebate)}
# 功能 ⊢ {Run_Council, Council_Debate, Debate_Init}
# =============================================================================

import asyncio

from organs.D_Execution.organs.llm.provider import LLMRequest
from organs.D_Execution.organs.llm.provider_factory import LLMProviderFactory


async def main():
    factory = LLMProviderFactory()
    prompt = """
    Conflict detected in FactGraph regarding 'Coffee'.
    Study A: Coffee stabilizes mtDNA.
    Study B: Coffee shortens telomeres.

    @Sage (Strategic/Essence): Analyze the systemic biological context.
    @Devil (Critical/Risk): Highlight the danger of ignoring Study B.
    @Builder (MVP/Execution): Provide a synthesis for the Health Twin.
    """
    request = LLMRequest(prompt=prompt, temperature=0.7)
    # Using the new resilient generation
    response = factory.generate_resilient(request)
    print(f"--- Council Result ---\n{response.content}")

if __name__ == "__main__":
    asyncio.run(main())
