import os
import sqlite3
import sys
import time
from pathlib import Path

# 🎯 Path Alignment
ROOT_DIR = Path('.').resolve()
sys.path.insert(0, str(ROOT_DIR / '08-infrastructure/02-systems/core'))
sys.path.insert(0, str(ROOT_DIR / '08-infrastructure/02-systems/hive'))
sys.path.insert(0, str(ROOT_DIR / '08-infrastructure/02-systems/memory'))
sys.path.insert(0, str(ROOT_DIR / '08-infrastructure/02-systems/governance'))
sys.path.insert(0, str(ROOT_DIR / '08-infrastructure/02-systems/cortex'))

from event_bus import EventBus  # noqa: E402
from hive_memory import HiveMemory  # noqa: E402
from pulse_engine import HivePulseEngine  # noqa: E402


def test_evolution_subscriber_self_heal():
    print("--- Testing EvolutionSubscriber Self-Healing Hook ---")

    # 1. Setup Mock Audit DB
    audit_db = "l0_audit.db"
    # Back up existing if exists
    backup = False
    if os.path.exists(audit_db):
        os.rename(audit_db, "l0_audit.db.bak")
        backup = True

    conn = sqlite3.connect(audit_db)
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS violations (id TEXT PRIMARY KEY, timestamp TEXT, actor TEXT, action TEXT, target TEXT, rule_id TEXT, severity TEXT, description TEXT)")

    # Inject 10 violations to trigger HIGH THREAT
    for i in range(10):
        cursor.execute("INSERT INTO violations (id, timestamp, actor, action, target, rule_id, severity, description) VALUES (?, datetime('now'), ?, ?, ?, ?, ?, ?)",
                       (f"test_v{i}", '@Attacker', 'data_exfiltration', 'CLOUD_BUCKET', 'SEC_001', 'CRITICAL', 'Attempted unauthorized upload'))
    conn.commit()
    conn.close()

    # 2. Setup System
    bus = EventBus()
    memory = HiveMemory(db_path='test_hive.db')
    memory.init_db()

    # Capture patch events
    patch_applied = []
    def monitor(event):
        if event.intent == "system_patch_applied":
            patch_applied.append(event)
            print(f"🔥 [TEST] Captured Patch Applied Event: {event.payload['gene_id']}")

    bus.subscribe("test_monitor", monitor)

    # 3. Trigger Pulse
    engine = HivePulseEngine(ROOT_DIR, bus, memory, interval=1)
    print("🚀 Triggering system pulse...")
    engine.trigger_now()

    time.sleep(2)

    # 4. Validation
    if patch_applied:
        print("✅ SUCCESS: Pulse successfully triggered autonomous self-healing.")
    else:
        print("❌ FAILURE: No patch event captured after pulse.")

    # Cleanup
    if os.path.exists("test_hive.db"):
        os.remove("test_hive.db")
    os.remove(audit_db)
    if backup:
        os.rename("l0_audit.db.bak", audit_db)

if __name__ == "__main__":
    test_evolution_subscriber_self_heal()
