import os
import time
import json
from pathlib import Path
from typing import Dict, List

ROOT_DIR = Path(__file__).parent.parent.parent.parent.resolve()


class ContextInjector:
    def __init__(self):
        self.queue_dir = ROOT_DIR / "07-memory/02-state/neural-link/queue"
        self.queue_dir.mkdir(parents=True, exist_ok=True)

    def inject(self, source: str, content_type: str, content: str, metadata: Dict = None):
        ctx_id = f"ctx_{int(time.time())}"
        payload = {
            "id": ctx_id,
            "source": source,
            "type": content_type,
            "content": content,
            "metadata": metadata or {},
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ"),
        }

        path = self.queue_dir / f"{ctx_id}.json"
        path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        print(f"🔗 [NeuralLink] Context injected: {ctx_id} from {source}")
        return ctx_id


if __name__ == "__main__":
    injector = ContextInjector()
    injector.inject("cli", "text", "User is asking about Neural Link implementation.")
