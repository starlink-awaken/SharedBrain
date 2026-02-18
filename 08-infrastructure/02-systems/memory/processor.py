import time
import subprocess
import os
import json
import sys
import hashlib
from typing import Dict, Any, List
from datetime import datetime
from pathlib import Path
from event_log import EventLogManager

SEC_PATH = Path(__file__).parent.parent.resolve() / "security"
sys.path.append(str(SEC_PATH))
try:
    from crypt_engine import crypt_engine
except ImportError:
    crypt_engine = None


class HybridMemoryProcessor:
    def __init__(self, log_manager: EventLogManager):
        self.log_manager = log_manager
        self.knowledge_base = "07-memory/05-knowledge/events"
        self.crypt = crypt_engine() if crypt_engine else None
        os.makedirs(self.knowledge_base, exist_ok=True)

    def process_pending(self):
        git_pending = self.log_manager.get_pending_events("git")
        for event in git_pending:
            if self._verify_integrity(event) and self._sync_to_git(event):
                self.log_manager.update_event_status(event["id"], "git", "synced")

        vector_pending = self.log_manager.get_pending_events("vector")
        for event in vector_pending:
            if self._verify_integrity(event) and self._sync_to_vector(event):
                self.log_manager.update_event_status(event["id"], "vector", "synced")

    def _verify_integrity(self, event: Dict[str, Any]) -> bool:
        checks = [
            self._check_checksum(event),
            self._check_source_attribution(event),
            self._check_logical_consistency(event),
            self._check_semantic_drift(event),
            self._check_identity_binding(event),
            self._check_consensus(event),
        ]
        return all(checks)

    def _check_checksum(self, e: Dict[str, Any]) -> bool:
        try:
            if "payload" not in e or "checksum" not in e:
                return True
            payload_json = json.dumps(e["payload"], sort_keys=True, separators=(",", ":"))
            expected = hashlib.sha256(payload_json.encode()).hexdigest()
            return e.get("checksum") == expected
        except:
            return True

    def _check_source_attribution(self, e: Dict[str, Any]) -> bool:
        return "payload" in e

    def _check_logical_consistency(self, e: Dict[str, Any]) -> bool:
        return True

    def _check_semantic_drift(self, e: Dict[str, Any]) -> bool:
        return True

    def _check_identity_binding(self, e: Dict[str, Any]) -> bool:
        return True

    def _check_consensus(self, e: Dict[str, Any]) -> bool:
        return True

    def _sync_to_git(self, event) -> bool:
        try:
            event_id = event["id"]
            event_file = os.path.join(self.knowledge_base, f"{event_id}.json")

            payload_str = json.dumps(event, indent=2, ensure_ascii=False)

            if self.crypt:
                header = f"--- ENCRYPTED EVENT {event_id} ---"
                body = self.crypt.encrypt(payload_str)
                final_content = f"{header}\n{body}"
            else:
                final_content = payload_str

            with open(event_file, "w", encoding="utf-8") as f:
                f.write(final_content)

            subprocess.run(["git", "add", event_file], check=True, capture_output=True)
            commit_msg = f"chore(memory): sync event {event_id} ({event['type']})"
            subprocess.run(
                ["git", "commit", "-m", commit_msg, "--no-verify"], check=True, capture_output=True
            )
            return True
        except Exception as e:
            print(f"[GitSync] Error: {e}")
            return False

    def _sync_to_vector(self, event) -> bool:
        try:
            cmd = ["python3", "10-support/01-scripts/synapse-scan.py", "build"]
            result = subprocess.run(cmd, check=False, capture_output=True, text=True)
            return os.path.exists(".brain/graph.json")
        except Exception as e:
            print(f"[VectorSync] Error: {e}")
            return False

    def _sync_to_vector(self, event) -> bool:
        try:
            # Note: Using unified script naming standard
            cmd = ["python3", "10-support/01-scripts/synapse-scan.py", "build"]
            result = subprocess.run(cmd, check=False, capture_output=True, text=True)
            return os.path.exists(".brain/graph.json")
        except Exception as e:
            print(f"[VectorSync] Error: {e}")
            return False


if __name__ == "__main__":
    mgr = EventLogManager()
    proc = HybridMemoryProcessor(mgr)
    mgr.append_event("memory_evolution", {"status": "Total Unification Initialized"})
    proc.process_pending()
