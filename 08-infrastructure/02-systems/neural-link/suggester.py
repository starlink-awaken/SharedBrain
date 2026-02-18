import os
import json
import time
from pathlib import Path

ROOT_DIR = Path(__file__).parent.parent.parent.parent.resolve()


class SuggestionEngine:
    def __init__(self):
        self.bulletin_path = ROOT_DIR / "08-infrastructure/01-hive/bulletin.md"

    def suggest(self, prediction: Dict, context_id: str):
        if prediction["confidence"] < 0.5:
            return

        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        msg = f"\n- [{timestamp}] 📌 **[NeuralLink] Suggestion**: {prediction['suggestion']} (Ref: {context_id})"

        with open(self.bulletin_path, "a", encoding="utf-8") as f:
            f.write(msg)
        print(f"📌 [NeuralLink] Suggestion broadcasted: {prediction['intent']}")


if __name__ == "__main__":
    engine = SuggestionEngine()
    engine.suggest({"intent": "debug", "confidence": 0.9, "suggestion": "Fix the bug"}, "ctx_test")
