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

    def extract_traits(self, sanitized_transcript: str) -> list[str]:
        """
        Mock LLM extraction. Returns 3 static traits for MVP.
        """
        # In a real implementation, this would call an LLM to analyze the transcript
        return [
            "Uses terse bullet points",
            "Prefers nautical metaphors",
            "Always verifies before acting",
        ]
