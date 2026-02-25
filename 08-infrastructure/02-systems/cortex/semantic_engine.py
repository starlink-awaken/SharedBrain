"""
🧠 SemanticSovereigntyEngine (Ring 2) — 100% 离线语义主权引擎
负责本地模型交互、向量计算与 RFC-027 向量缓存。
使用 urllib 替代 requests 以减少核心依赖。
"""

import json
import os
import hashlib
import urllib.request
import urllib.error
from pathlib import Path
from typing import List, Optional, Dict, Any

class SemanticSovereigntyEngine:
    """
    100% Offline Semantic Sovereignty (Track 6).
    Interfaces with local models (BGE-M3 / Qwen) via Ollama.
    Now with RFC-027 Vector Caching.
    """
    
    def __init__(self, model_name: str = "bge-m3", root_dir: Optional[Path] = None):
        self.model_name = model_name
        self.ollama_url = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
        self.is_offline = os.environ.get("SHAREDBRAIN_OFFLINE", "1") == "1"
        
        # RFC-027: Vector Cache Setup
        self.root_dir = root_dir or Path(__file__).resolve().parent.parent.parent.parent
        self.cache_path = self.root_dir / ".brain/vectors.json"
        self._cache = {}
        self._load_cache()

    def _load_cache(self):
        if self.cache_path.exists():
            try:
                with open(self.cache_path, "r", encoding="utf-8") as f:
                    self._cache = json.load(f)
            except Exception as e:
                print(f"[Semantic] Failed to load vector cache: {e}")
                self._cache = {}

    def _save_cache(self):
        self.cache_path.parent.mkdir(parents=True, exist_ok=True)
        try:
            with open(self.cache_path, "w", encoding="utf-8") as f:
                json.dump(self._cache, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"[Semantic] Failed to save vector cache: {e}")

    def get_embedding(self, text: str, use_cache: bool = True) -> List[float]:
        """Fetches embedding vector, using cache if enabled."""
        if not text:
            return []
            
        # Create hash for identification
        content_hash = hashlib.sha256(text.encode("utf-8")).hexdigest()
        
        if use_cache and content_hash in self._cache:
            return self._cache[content_hash]["vector"]

        # Call Ollama if not in cache or forced
        try:
            url = f"{self.ollama_url}/api/embeddings"
            data = json.dumps({
                "model": self.model_name,
                "prompt": text
            }).encode("utf-8")
            
            req = urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json'})
            with urllib.request.urlopen(req, timeout=15) as response:
                if response.status == 200:
                    result = json.loads(response.read().decode("utf-8"))
                    vector = result["embedding"]
                    
                    # Store in cache
                    self._cache[content_hash] = {
                        "vector": vector,
                        "text_preview": text[:50],
                        "model": self.model_name
                    }
                    return vector
        except Exception as e:
            print(f"[Semantic] Local model error ({self.model_name}): {e}")
            return [0.0] * 1024 # BGE-M3 default dimension

    def sync_cache(self):
        """Persist current memory cache to disk."""
        self._save_cache()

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
