import os
import random
import time
import json
from typing import List, Dict, Any


class WorkerAllocator:
    """
    WorkerAllocator: Dynamic resource allocation for tasks.
    Now enhanced with Heartbeat-based health checks and Hive-CCI integration.
    """

    def __init__(self, hive_path: str):
        self.hive_path = hive_path
        self.inbox_path = os.path.join(hive_path, "Inbox")
        self.okr_path = os.path.join(
            os.path.dirname(hive_path), "../../04-governance/04-hive-org/role_okrs.json"
        )
        # Heartbeat timeout: 10 minutes
        self.heartbeat_timeout = 600

    def get_available_workers(self) -> List[Dict[str, Any]]:
        """
        List healthy workers from the Hive Inbox with their CCI scores.
        """
        if not os.path.exists(self.inbox_path):
            return [{"id": "@-keeper", "cci": 0.5}]

        # Load CCI scores
        cci_data = {}
        if os.path.exists(self.okr_path):
            try:
                with open(self.okr_path, "r") as f:
                    cci_data = json.load(f).get("roles", {})
            except Exception:
                pass

        workers = []
        now = time.time()

        for f in os.listdir(self.inbox_path):
            file_path = os.path.join(self.inbox_path, f)
            if (now - os.path.getmtime(file_path)) > self.heartbeat_timeout:
                continue

            name = None
            if f.startswith("worker-") and f.endswith(".md"):
                name = f.replace("worker-", "").replace(".md", "")
            elif f.startswith("@-") and f.endswith(".md"):
                name = f.replace(".md", "")

            if name:
                # Add CCI score for weighting
                score = cci_data.get(name, cci_data.get(f"@{name}", {})).get("cci_score", 0.5)
                workers.append({"id": name, "cci": score})

        return workers if workers else [{"id": "@-keeper", "cci": 0.5}]

    def allocate(self, task_type: str, context: Dict[str, Any] = None) -> str:
        """
        Allocate a worker for a task using CCI-weighted bidding.
        """
        workers = self.get_available_workers()
        worker_ids = [w["id"] for w in workers]

        # Domain mapping
        specialists = {
            "rfc": ["claude", "open-code", "trae"],
            "code": ["antigravity", "codex", "copilot", "qwen"],
            "infra": ["builder", "kiro", "droid"],
            "security": ["devil", "sage"],
            "task": ["keeper", "trae-cn"],
        }

        # Match task type to specialists
        eligible = []
        for domain, list_of_workers in specialists.items():
            if domain in task_type.lower():
                eligible.extend([w for w in workers if w["id"] in list_of_workers])

        pool = eligible if eligible else workers

        # Weighted selection based on CCI
        if pool:
            # Simple weighted random: higher CCI = higher probability
            total_cci = sum(w["cci"] for w in pool)
            if total_cci > 0:
                r = random.uniform(0, total_cci)
                upto = 0
                for w in pool:
                    if upto + w["cci"] >= r:
                        return w["id"]
                    upto += w["cci"]
            return pool[0]["id"]

        return "@-keeper"
