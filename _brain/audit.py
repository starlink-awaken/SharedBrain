import os
import json
import time
from pathlib import Path
from typing import Dict, Any

ROOT_DIR = Path(__file__).parent.parent.resolve()


class AuditManager:
    def __init__(self):
        self.log_dir = ROOT_DIR / "07-memory/02-state/audit_logs"
        self.log_dir.mkdir(parents=True, exist_ok=True)

    def log_action(self, actor_id: str, command: str, impact: str, result: Any):
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        entry = {
            "timestamp": timestamp,
            "actor_id": actor_id,
            "command": command,
            "impact_level": impact,
            "result": str(result),
        }

        log_file = self.log_dir / f"audit_{time.strftime('%Y%m%d')}.jsonl"
        with open(log_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")

        print(f"🛡️ [Audit] {timestamp} | {actor_id} | {command} | {impact}")


if __name__ == "__main__":
    audit = AuditManager()
    audit.log_action("system", "init_audit", "LOW", "Success")
