import os
import json
from pathlib import Path
from typing import Dict, Optional


class IntentPredictor:
    def __init__(self):
        self.intents = {
            "research": ["research", "search", "find", "what is", "explain"],
            "create_rfc": ["proposal", "change", "architecture", "design"],
            "create_task": ["todo", "task", "fix", "implement"],
            "debug": ["error", "exception", "traceback", "bug"],
        }

    def predict(self, context: Dict) -> Dict:
        text = context.get("content", "").lower()

        for intent, keywords in self.intents.items():
            if any(kw in text for kw in keywords):
                return {
                    "intent": intent,
                    "confidence": 0.8,
                    "reasoning": f"Keywords for {intent} detected.",
                    "suggestion": f"Execute {intent} based on context.",
                }

        return {
            "intent": "general",
            "confidence": 0.3,
            "reasoning": "No strong signal detected.",
            "suggestion": "Store in memory.",
        }


if __name__ == "__main__":
    predictor = IntentPredictor()
    print(predictor.predict({"content": "I need to fix the bug in the system."}))
