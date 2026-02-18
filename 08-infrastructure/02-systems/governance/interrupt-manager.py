import os
import json
import time
from typing import Dict, Any, List, Optional
from enum import IntEnum


class InterruptLevel(IntEnum):
    INT3 = 3
    INT2 = 2
    INT1 = 1
    INT0 = 0


class InterruptManager:
    def __init__(self, queue_path: str = "07-memory/02-state/interrupt_queue.json"):
        self.queue_path = queue_path
        self._ensure_queue_exists()

    def _ensure_queue_exists(self):
        if not os.path.exists(self.queue_path):
            with open(self.queue_path, "w", encoding="utf-8") as f:
                json.dump([], f)

    def raise_interrupt(self, level: InterruptLevel, source: str, payload: Dict[str, Any]):
        with open(self.queue_path, "r", encoding="utf-8") as f:
            queue = json.load(f)

        interrupt = {
            "id": f"INT-{int(time.time())}",
            "level": int(level),
            "source": source,
            "payload": payload,
            "timestamp": time.time(),
            "status": "pending",
        }
        queue.append(interrupt)
        queue.sort(key=lambda x: x["level"])

        with open(self.queue_path, "w", encoding="utf-8") as f:
            json.dump(queue, f, indent=2)
        return interrupt["id"]

    def check_for_preemption(self, current_level: int) -> Optional[Dict[str, Any]]:
        with open(self.queue_path, "r", encoding="utf-8") as f:
            queue = json.load(f)

        pending = [i for i in queue if i["status"] == "pending"]
        if not pending:
            return None

        highest_priority = pending[0]
        if highest_priority["level"] < current_level:
            return highest_priority
        return None

    def resolve_interrupt(self, interrupt_id: str):
        with open(self.queue_path, "r", encoding="utf-8") as f:
            queue = json.load(f)

        for i in queue:
            if i["id"] == interrupt_id:
                i["status"] = "resolved"
                break

        with open(self.queue_path, "w", encoding="utf-8") as f:
            json.dump(queue, f, indent=2)


if __name__ == "__main__":
    mgr = InterruptManager()
    mgr.raise_interrupt(InterruptLevel.INT1, "SystemMonitor", {"msg": "Memory Leak Detected"})
    preempt = mgr.check_for_preemption(3)
    print(f"Preemption detected: {preempt['payload'] if preempt else 'None'}")
