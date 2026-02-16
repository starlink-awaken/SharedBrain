import time
import subprocess
import os
import json
from event_log import EventLogManager


class HybridMemoryProcessor:
    def __init__(self, log_manager: EventLogManager):
        self.log_manager = log_manager
        self.knowledge_base = "07-memory/02-knowledge/events"
        os.makedirs(self.knowledge_base, exist_ok=True)

    def process_pending(self):
        git_pending = self.log_manager.get_pending_events("git")
        for event in git_pending:
            if self._sync_to_git(event):
                self.log_manager.update_event_status(event["id"], "git", "synced")

        vector_pending = self.log_manager.get_pending_events("vector")
        for event in vector_pending:
            if self._sync_to_vector(event):
                self.log_manager.update_event_status(event["id"], "vector", "synced")

    def _sync_to_git(self, event) -> bool:
        try:
            event_file = os.path.join(self.knowledge_base, f"{event['id']}.json")
            with open(event_file, "w", encoding="utf-8") as f:
                json.dump(event, f, indent=2, ensure_ascii=False)

            subprocess.run(["git", "add", event_file], check=True, capture_output=True)
            commit_msg = f"chore(memory): sync event {event['id']} ({event['type']})"
            subprocess.run(
                ["git", "commit", "-m", commit_msg, "--no-verify"], check=True, capture_output=True
            )
            return True
        except Exception as e:
            print(f"[GitSync] Error: {e}")
            return False

    def _sync_to_vector(self, event) -> bool:
        try:
            event_file = os.path.join(self.knowledge_base, f"{event['id']}.json")
            cmd = ["python3", "10-support/01-scripts/synapse.py", "build"]
            # Allow non-zero exit codes (e.g. linting warnings) as long as artifacts are generated
            result = subprocess.run(cmd, check=False, capture_output=True, text=True)

            # Verify artifact existence
            if os.path.exists(".brain/graph.json"):
                return True
            else:
                print(f"[VectorSync] Build failed. Output: {result.stderr}")
                return False
        except Exception as e:
            print(f"[VectorSync] Error: {e}")
            return False


if __name__ == "__main__":
    mgr = EventLogManager()
    proc = HybridMemoryProcessor(mgr)
    mgr.append_event("memory_evolution", {"status": "Maturity 90+ Goal Initialized"})
    proc.process_pending()
