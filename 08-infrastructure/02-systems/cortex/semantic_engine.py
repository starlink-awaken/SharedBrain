import json
import os
import requests
from typing import List, Optional

class SemanticSovereigntyEngine:
    """
    100% Offline Semantic Sovereignty (Track 6).
    Interfaces with local models (BGE-M3 / Qwen) via Ollama or direct library load.
    """
    
    def __init__(self, model_name: str = "bge-m3"):
        self.model_name = model_name
        self.ollama_url = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
        self.is_offline = os.environ.get("SHAREDBRAIN_OFFLINE", "1") == "1"

    def get_embedding(self, text: str) -> List[float]:
        """Fetches embedding vector from local Ollama instance."""
        if not text:
            return []
            
        try:
            response = requests.post(
                f"{self.ollama_url}/api/embeddings",
                json={
                    "model": self.model_name,
                    "prompt": text
                },
                timeout=10
            )
            response.raise_for_status()
            return response.json()["embedding"]
        except Exception as e:
            # Fallback to a zero-vector if local model is not ready
            # In a real sovereignty mode, this should trigger a 'Model Not Loaded' warning
            print(f"[Semantic] Local model error ({self.model_name}): {e}")
            return [0.0] * 1024 # BGE-M3 default dimension

    def cosine_similarity(self, vec_a: List[float], vec_b: List[float]) -> float:
        """Calculates similarity between two vectors."""
        if not vec_a or not vec_b or len(vec_a) != len(vec_b):
            return 0.0
            
        import math
        dot_product = sum(a * b for a, b in zip(vec_a, vec_b))
        norm_a = math.sqrt(sum(a * a for a in vec_a))
        norm_b = math.sqrt(sum(b * b for b in vec_b))
        
        if norm_a == 0 or norm_b == 0:
            return 0.0
            
        return dot_product / (norm_a * norm_b)

if __name__ == "__main__":
    # Quick test
    engine = SemanticSovereigntyEngine()
    test_text = "SharedBrain Sovereign Identity"
    vec = engine.get_embedding(test_text)
    print(f"Text: {test_text}")
    print(f"Vector Dim: {len(vec)}")
    print(f"Sample: {vec[:5]}")
