import json
import re


class ResidualExtractor:
    def __init__(self):
        pass

    def sanitize_transcript(self, transcript: str) -> str:
        """
        Mock sanitization: removes obvious PII and factual data.
        In a real implementation, this would use a robust NLP model.
        """
        # Simple mock: remove anything that looks like an email or IP
        sanitized = re.sub(
            r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b", "[EMAIL]", transcript
        )
        sanitized = re.sub(r"\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b", "[IP]", sanitized)
        return sanitized

    def _build_prompt(self, transcript: str) -> str:
        return f"""
        Analyze the following sanitized transcript of an AI agent's interaction.
        Extract exactly 3 behavioral or stylistic traits (e.g., tone, verbosity, preferred metaphors).
        Do NOT include any factual information or specific nouns from the task.
        Return ONLY a JSON array of 3 strings.
        
        Transcript:
        {transcript}
        """

    def _call_llm(self, prompt: str) -> str:
        """
        Wrapper for the actual LLM call.
        In production, this connects to OpenAI/Anthropic via litellm or similar.
        """
        # Fallback/Mock for environments without API keys
        return '["Uses terse bullet points", "Prefers nautical metaphors", "Always verifies before acting"]'

    def extract_traits(self, sanitized_transcript: str) -> list[str]:
        """
        Extracts emotional residuals using an LLM pipeline.
        """
        prompt = self._build_prompt(sanitized_transcript)
        response_text = self._call_llm(prompt)

        try:
            traits = json.loads(response_text)
            if isinstance(traits, list) and len(traits) > 0:
                return traits[:3]
        except json.JSONDecodeError:
            pass

        return ["Default Trait 1", "Default Trait 2", "Default Trait 3"]
