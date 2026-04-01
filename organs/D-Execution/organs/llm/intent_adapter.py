"""
---
Type: Organ
Status: ACTIVE
Layer: L3
Domain: D-Execution
Summary: 'LLM Intent Classification Adapter — Bridges OllamaProvider with IntentClassifier.'
---
"""

from __future__ import annotations

import json
import logging
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from nucleus.Z_Spore.archetypes.intent_classifier_llm import (
        IntentClassification,
    )
    from organs.D_Execution.organs.llm_provider import OllamaProvider

_log = logging.getLogger(__name__)


class IntentClassificationAdapter:
    """Adapter to add intent classification capability to LLM providers.

    This adapter wraps any LLM provider (Ollama, OpenAI, etc.) and adds
    the classify_intent method required by the LLMIntentClassifier.

    Attributes:
        _provider: The underlying LLM provider.
        _classification_model: Model to use for classification tasks.
    """

    def __init__(
        self,
        provider: OllamaProvider,
        classification_model: str = "llama3.2",
    ) -> None:
        self._provider = provider
        self._classification_model = classification_model
        _log.info(
            f"[IntentAdapter] Initialized with provider={provider.__class__.__name__}, "
            f"model={classification_model}"
        )

    async def classify_intent(self, text: str) -> IntentClassification:
        """Classify intent using the underlying LLM provider.

        Args:
            text: Natural language input to classify.

        Returns:
            IntentClassification result with intent type, confidence, and entities.
        """
        from nucleus.Z_Microkernel.gateways import get_spore_gateway
        spore = get_spore_gateway()
        IntentClassification = spore.intent_classifier()
        # IntentType should be available from the same module
        if IntentClassification:
            IntentType = IntentClassification.IntentType if hasattr(IntentClassification, 'IntentType') else None
        else:
            IntentType = None

        prompt = self._build_classification_prompt(text)

        try:
            response = await self._provider.generate(
                prompt=prompt,
                max_tokens=200,
            )

            # Parse JSON response
            result = self._parse_classification_response(response.text)

            return IntentClassification(
                intent=result["intent"],
                confidence=result["confidence"],
                entities=result.get("entities", {}),
                raw_text=text,
                method="llm",
            )

        except (json.JSONDecodeError, KeyError, ValueError, TypeError) as e:
            _log.error(f"[IntentAdapter] Classification failed: {e}")
            # Return unknown intent on failure
            return IntentClassification(
                intent=IntentType.UNKNOWN,
                confidence=0.0,
                entities={},
                raw_text=text,
                method="error",
            )

    def _build_classification_prompt(self, text: str) -> str:
        """Build the classification prompt for the LLM.

        Args:
            text: User input to classify.

        Returns:
            Formatted prompt string.
        """
        return f"""You are an intent classification system for B-OS (SharedBrain Operating System).

Classify the following user input into one of these intent types:
- GREETING: Hello, hi, greetings
- QUERY_STATUS: Asking about system/organ status
- QUERY_INFO: Asking for information about something
- EXECUTE_ACTION: Requesting to start/stop/run something
- CONFIGURE: Changing settings or configuration
- HELP: Asking for help or available commands
- UNKNOWN: Doesn't fit any category

User input: "{text}"

Respond with JSON only:
{{
    "intent": "QUERY_STATUS",
    "confidence": 0.95,
    "entities": {{
        "organ": "D-Harvest"
    }}
}}

JSON response:"""

    def _parse_classification_response(self, text: str) -> dict:
        """Parse the classification response from LLM.

        Args:
            text: Raw LLM response text.

        Returns:
            Parsed result dictionary.
        """
        from nucleus.Z_Microkernel.gateways import get_spore_gateway
        spore = get_spore_gateway()
        IntentClassification = spore.intent_classifier()
        IntentType = IntentClassification.IntentType if IntentClassification and hasattr(IntentClassification, 'IntentType') else None

        # Extract JSON from markdown code blocks if present
        if "```json" in text:
            text = text.split("```json")[1].split("```")[0]
        elif "```" in text:
            text = text.split("```")[1].split("```")[0]

        data = json.loads(text.strip())

        # Convert string intent to enum
        intent_str = data.get("intent", "UNKNOWN")
        try:
            intent = IntentType[intent_str.upper()]
        except KeyError:
            intent = IntentType.UNKNOWN

        return {
            "intent": intent,
            "confidence": float(data.get("confidence", 0.0)),
            "entities": data.get("entities", {}),
        }

    async def generate(self, prompt: str) -> str:
        """Generate text using the underlying provider.

        Args:
            prompt: The prompt to send.

        Returns:
            Generated text response.
        """
        response = await self._provider.generate(prompt=prompt)
        return response.text


def create_intent_classifier(
    provider_name: str = "ollama",
    model: str = "llama3.2",
) -> IntentClassificationAdapter:
    """Factory function to create an intent classification adapter.

    Args:
        provider_name: Name of the LLM provider to use.
        model: Model name for classification.

    Returns:
        Configured IntentClassificationAdapter.
    """
    from organs.D_Execution.organs.llm_provider import (
        LLMConfig,
        LLMProviderFactory,
        OllamaProvider,
    )

    config = LLMConfig(provider=provider_name, model=model)
    provider = LLMProviderFactory().create(provider_name, config)

    if not isinstance(provider, OllamaProvider):
        _log.warning(f"[IntentAdapter] Provider {provider_name} is not OllamaProvider")

    return IntentClassificationAdapter(provider, classification_model=model)
