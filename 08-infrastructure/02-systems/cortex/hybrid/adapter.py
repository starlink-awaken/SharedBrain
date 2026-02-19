"""
Hybrid Cortex: Model Adapter Interface.
Location: 08-infrastructure/02-systems/cortex/hybrid/adapter.py
Description: Abstract base class for model adapters.
"""

import requests
import json
import time
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional


class ModelAdapter(ABC):
    @abstractmethod
    def generate(self, prompt: str, **kwargs) -> str:
        pass

    @abstractmethod
    def get_metadata(self) -> Dict[str, Any]:
        pass


class OllamaAdapter(ModelAdapter):
    def __init__(self, model_name: str, host: str = "localhost", port: int = 11434):
        self.model_name = model_name
        self.base_url = f"http://{host}:{port}/api/generate"

    def generate(self, prompt: str, **kwargs) -> str:
        payload = {
            "model": self.model_name,
            "prompt": prompt,
            "stream": False,
            "options": kwargs.get("options", {}),
        }
        try:
            response = requests.post(self.base_url, json=payload, timeout=30)
            response.raise_for_status()
            return response.json().get("response", "")
        except Exception as e:
            raise RuntimeError(f"Ollama call failed: {e}")

    def get_metadata(self) -> Dict[str, Any]:
        return {"name": self.model_name, "type": "local", "provider": "ollama"}


class OpenAICompatibleAdapter(ModelAdapter):
    def __init__(self, model_name: str, base_url: str, api_key: str = "lm-studio"):
        self.model_name = model_name
        self.base_url = base_url
        self.api_key = api_key

    def generate(self, prompt: str, **kwargs) -> str:
        payload = {
            "model": self.model_name,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": kwargs.get("temperature", 0.7),
        }
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        try:
            response = requests.post(
                f"{self.base_url}/chat/completions", json=payload, headers=headers, timeout=60
            )
            response.raise_for_status()
            return response.json()["choices"][0]["message"]["content"]
        except Exception as e:
            raise RuntimeError(f"OpenAI-compatible call failed: {e}")

    def get_metadata(self) -> Dict[str, Any]:
        return {"name": self.model_name, "type": "compatible", "url": self.base_url}


class GroupAdapter(ModelAdapter):
    def __init__(self, tier_name: str, config_path: str):
        self.tier_name = tier_name
        self.config = self._load_config(config_path)
        self.adapters = self._init_adapters()

    def _load_config(self, path: str) -> Dict:
        import yaml

        with open(path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)

    def _init_adapters(self) -> List[Dict]:
        group = self.config["tiers"][self.tier_name]["group"]
        adapters = []
        for item in sorted(group, key=lambda x: x["priority"]):
            adapter = None
            provider = item["provider"]
            if "ollama" in provider:
                host = "localhost" if "mac" in provider else "192.168.1.100"
                adapter = OllamaAdapter(item["id"], host=host)
            elif "lmstudio" in provider:
                host = "localhost" if "mac" in provider else "192.168.1.100"
                port = item.get("port", 1234)
                adapter = OpenAICompatibleAdapter(item["id"], base_url=f"http://{host}:{port}/v1")

            if adapter:
                adapters.append({"id": item["id"], "instance": adapter})
        return adapters

    def generate(self, prompt: str, **kwargs) -> str:
        errors = []
        for entry in self.adapters:
            try:
                return entry["instance"].generate(prompt, **kwargs)
            except Exception as e:
                errors.append(f"{entry['id']}: {e}")
                continue
        raise RuntimeError(f"All models in tier {self.tier_name} failed: {errors}")

    def get_metadata(self) -> Dict[str, Any]:
        return {"tier": self.tier_name, "active_models": [a["id"] for a in self.adapters]}
