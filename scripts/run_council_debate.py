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
