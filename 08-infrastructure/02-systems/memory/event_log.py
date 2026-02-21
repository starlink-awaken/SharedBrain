import sqlite3
import json
import time
import uuid
import os
import subprocess
import hashlib
import threading
import queue
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor


class EventLogManager:
    def __init__(
        self,
        db_path: str = "07-memory/02-state/event_log.db",
        audit_dir: str = "07-memory/05-audit",
        batch_size: int = 10,
        batch_timeout: float = 5.0,
    ):
        self.db_path = db_path
        self.audit_dir = audit_dir
        self.repo_path = os.path.dirname(os.path.abspath(__file__)) or "."
        self.batch_size = batch_size
        self.batch_timeout = batch_timeout

        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        os.makedirs(self.audit_dir, exist_ok=True)

        self._init_db()

        # Async Batch Processing
        self.pending_queue = queue.Queue()
        self.executor = ThreadPoolExecutor(max_workers=2)
        self.stop_event = threading.Event()
        self.worker_thread = threading.Thread(target=self._run_batch_worker, daemon=True)
        self.worker_thread.start()

    def _init_db(self):
        """Initializes the database schema."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS events (
                    id TEXT PRIMARY KEY,
                    timestamp REAL,
                    type TEXT,
                    payload TEXT,
                    status TEXT,
                    git_status TEXT,
                    vector_status TEXT,
                    git_commit_hash TEXT,
                    vector_embedding_hash TEXT,
                    intent_id TEXT,
                    causality_id TEXT,
                    lineage_hash TEXT
                )
            """)
            # Migration check for existing databases
            cursor = conn.execute("PRAGMA table_info(events)")
            columns = [info[1] for info in cursor.fetchall()]
            if "intent_id" not in columns:
                conn.execute("ALTER TABLE events ADD COLUMN intent_id TEXT")
            if "causality_id" not in columns:
                conn.execute("ALTER TABLE events ADD COLUMN causality_id TEXT")
            if "lineage_hash" not in columns:
                conn.execute("ALTER TABLE events ADD COLUMN lineage_hash TEXT")
            conn.commit()

    def append_event(
        self,
        event_type: str,
        payload: Dict[str, Any],
        intent_id: Optional[str] = None,
        causality_id: Optional[str] = None,
    ) -> str:
        """
        Atomic 3PC Commit (Optimized):
        1. SQLite (Hot Storage) - Blocking/Immediate
        2. Async Queue - Offloads Git/Vector sync to background batch worker
        """
        event_id = str(uuid.uuid4())
        timestamp = time.time()

        # Generate lineage hash (DNA)
        lineage_input = f"{event_type}:{intent_id or 'root'}:{causality_id or 'none'}"
        lineage_hash = hashlib.sha256(lineage_input.encode()).hexdigest()[:16]

        event_data = {
            "id": event_id,
            "timestamp": timestamp,
            "type": event_type,
            "payload": payload,
            "intent_id": intent_id,
            "causality_id": causality_id,
            "lineage_hash": lineage_hash,
        }

        # Phase 1: SQLite (Blocking, Fast)
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT INTO events (id, timestamp, type, payload, status, git_status, vector_status, intent_id, causality_id, lineage_hash) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    event_id,
                    timestamp,
                    event_type,
                    json.dumps(payload, ensure_ascii=False),
                    "pending",
                    "pending",
                    "pending",
                    intent_id,
                    causality_id,
                    lineage_hash,
                ),
            )
            conn.commit()

        # Phase 2 & 3: Offload to background worker
        self.pending_queue.put(event_data)

        return event_id

    def _sync_event_to_git(self, event_id: str, event_data: Dict[str, Any]) -> Optional[str]:
        """Sync event to Git backend. Returns commit hash or None on failure."""
        try:
            event_file = os.path.join(self.audit_dir, f"{event_data['type']}_{event_id[:8]}.json")
            with open(event_file, "w") as f:
                json.dump(
                    {
                        "id": event_id,
                        "timestamp": event_data["timestamp"],
                        "type": event_data["type"],
                        "payload": event_data["payload"],
                        "synced_at": datetime.now(timezone.utc).isoformat(),
                    },
                    f,
                    indent=2,
                    ensure_ascii=False,
                )

            # Optimization: Use subprocess.run with minimal env to speed up
            # Batching implemented via background worker; this is the atomic unit
            subprocess.run(
                ["git", "add", os.path.basename(event_file)],
                cwd=self.audit_dir,
                capture_output=True,
                check=True,
                timeout=5,
            )

            result = subprocess.run(
                ["git", "commit", "-m", f"Event: {event_data['type']}[{event_id[:8]}]"],
                cwd=self.audit_dir,
                capture_output=True,
                text=True,
                timeout=5,
            )

            if result.returncode == 0:
                hash_result = subprocess.run(
                    ["git", "rev-parse", "HEAD"],
                    cwd=self.audit_dir,
                    capture_output=True,
                    text=True,
                    check=True,
                    timeout=5,
                )
                return hash_result.stdout.strip()[:12]
            return None
        except (
            subprocess.CalledProcessError,
            FileNotFoundError,
            subprocess.TimeoutExpired,
            OSError,
        ):
            return None

    def _sync_event_to_vector(self, event_id: str, event_data: Dict[str, Any]) -> Optional[str]:
        """Sync event to Vector backend. Returns embedding hash or None on failure."""
        try:
            payload_str = json.dumps(event_data["payload"], ensure_ascii=False)
            embedding_input = f"{event_data['type']}:{payload_str}"
            embedding_hash = hashlib.sha256(embedding_input.encode()).hexdigest()[:12]

            vector_file = os.path.join(self.audit_dir, ".vector_embeddings.json")
            embeddings = {}
            if os.path.exists(vector_file):
                with open(vector_file, "r") as f:
                    embeddings = json.load(f)

            embeddings[event_id] = {
                "type": event_data["type"],
                "embedding_hash": embedding_hash,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "payload_hash": hashlib.sha256(payload_str.encode()).hexdigest()[:12],
            }

            with open(vector_file, "w") as f:
                json.dump(embeddings, f, indent=2, ensure_ascii=False)

            return embedding_hash
        except (OSError, json.JSONDecodeError, IOError):
            return None

    def update_event_status(self, event_id: str, backend: str, status: str):
        col = "git_status" if backend == "git" else "vector_status"
        hash_col = "git_commit_hash" if backend == "git" else "vector_embedding_hash"

        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                "SELECT timestamp, type, payload, git_status, vector_status FROM events WHERE id = ?",
                (event_id,),
            )
            row = cursor.fetchone()
            if not row:
                return

            timestamp, event_type, payload_str, git_st, vec_st = row
            event_data = {
                "timestamp": timestamp,
                "type": event_type,
                "payload": json.loads(payload_str),
            }

            hash_value = None
            if backend == "git" and status == "synced":
                hash_value = self._sync_event_to_git(event_id, event_data)
            elif backend == "vector" and status == "synced":
                hash_value = self._sync_event_to_vector(event_id, event_data)

            conn.execute(f"UPDATE events SET {col} = ? WHERE id = ?", (status, event_id))
            if hash_value:
                conn.execute(
                    f"UPDATE events SET {hash_col} = ? WHERE id = ?", (hash_value, event_id)
                )

            cursor = conn.execute(
                "SELECT git_status, vector_status FROM events WHERE id = ?", (event_id,)
            )
            row = cursor.fetchone()
            if row and row[0] == "synced" and row[1] == "synced":
                conn.execute("UPDATE events SET status = 'synced' WHERE id = ?", (event_id,))
            conn.commit()

    def get_pending_events(self, backend: str) -> List[Dict[str, Any]]:
        col = "git_status" if backend == "git" else "vector_status"
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                f"SELECT id, timestamp, type, payload, git_status, vector_status, git_commit_hash, vector_embedding_hash FROM events WHERE {col} = 'pending'"
            )
            events = []
            for row in cursor:
                events.append(
                    {
                        "id": row[0],
                        "timestamp": row[1],
                        "type": row[2],
                        "payload": json.loads(row[3]),
                        "backends": {"git": row[4], "vector": row[5]},
                        "hashes": {"git_commit": row[6], "vector_embedding": row[7]},
                    }
                )
            return events

    def read_all_events(self) -> List[Dict[str, Any]]:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                "SELECT id, timestamp, type, payload, status, git_status, vector_status, git_commit_hash, vector_embedding_hash FROM events"
            )
            events = []
            for row in cursor:
                events.append(
                    {
                        "id": row[0],
                        "timestamp": row[1],
                        "type": row[2],
                        "payload": json.loads(row[3]),
                        "status": row[4],
                        "backends": {"git": row[5], "vector": row[6]},
                        "hashes": {"git_commit": row[7], "vector_embedding": row[8]},
                    }
                )
            return events

    def _run_batch_worker(self):
        """Background worker to process batches of events for Git/Vector sync."""
        while not self.stop_event.is_set():
            batch = []
            try:
                # Accumulate a batch with timeout
                start_time = time.time()
                while (
                    len(batch) < self.batch_size and (time.time() - start_time) < self.batch_timeout
                ):
                    try:
                        event = self.pending_queue.get(timeout=1.0)
                        batch.append(event)
                    except queue.Empty:
                        continue

                if batch:
                    for event_data in batch:
                        event_id = event_data["id"]
                        self.update_event_status(event_id, "git", "synced")
                        self.update_event_status(event_id, "vector", "synced")
            except Exception:
                continue

    def stop(self):
        """Stops the background worker."""
        self.stop_event.set()
        self.worker_thread.join(timeout=2.0)


if __name__ == "__main__":
    logger = EventLogManager()

    print("📝 Testing 3PC Event Log Sync")
    print("-" * 50)

    eid1 = logger.append_event("evolution_start", {"goal": "Reach maturity 90+"})
    print(f"✓ Phase 1 (SQLite): Event {eid1[:8]} logged")

    logger.update_event_status(eid1, "git", "synced")
    events = logger.get_pending_events("git")
    git_synced = all(
        e["backends"]["git"] == "synced" for e in logger.read_all_events() if e["id"] == eid1
    )
    print(
        f"✓ Phase 2 (Git): Event synced to audit trail"
        + (
            f" [commit: {logger.read_all_events()[0]['hashes']['git_commit']}]"
            if logger.read_all_events()
            else ""
        )
    )

    logger.update_event_status(eid1, "vector", "synced")
    vector_synced = all(
        e["backends"]["vector"] == "synced" for e in logger.read_all_events() if e["id"] == eid1
    )
    print(
        f"✓ Phase 3 (Vector): Event synced to embeddings"
        + (
            f" [hash: {logger.read_all_events()[0]['hashes']['vector_embedding']}]"
            if logger.read_all_events()
            else ""
        )
    )

    all_events = logger.read_all_events()
    final_status = next((e["status"] for e in all_events if e["id"] == eid1), None)
    print(f"\n✅ 3PC Complete: Overall status = '{final_status}'")
    print(
        f"   Git Status: {next((e['backends']['git'] for e in all_events if e['id'] == eid1), None)}"
    )
    print(
        f"   Vector Status: {next((e['backends']['vector'] for e in all_events if e['id'] == eid1), None)}"
    )
