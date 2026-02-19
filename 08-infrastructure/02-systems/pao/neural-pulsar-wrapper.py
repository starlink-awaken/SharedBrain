#!/usr/bin/env python3
"""
Neural Pulsar Daemon Wrapper — Lightweight system heartbeat
Provides 5-minute pulse without requiring full system bootstrap
"""

import os
import sys
import time
import json
from pathlib import Path
from datetime import datetime

ROOT_DIR = Path(__file__).resolve().parent.parent.parent.parent
sys.path.insert(0, str(ROOT_DIR / "08-infrastructure/02-systems/core"))
sys.path.insert(0, str(ROOT_DIR / "08-infrastructure/02-systems/memory"))
sys.path.insert(0, str(ROOT_DIR / "08-infrastructure/02-systems/governance"))

LOG_DIR = ROOT_DIR / "08-infrastructure/02-systems/pao/logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)
LOG_FILE = LOG_DIR / "neural-pulsar.log"


def log_heartbeat(pulse_num: int):
    """Log a heartbeat pulse"""
    timestamp = datetime.utcnow().isoformat()

    try:
        from event_log import EventLogManager

        mgr = EventLogManager()
        mgr.log_event(
            event_type="pulsar:heartbeat",
            severity="INFO",
            message=f"Neural Pulsar pulse #{pulse_num}",
            metadata={"pulse": pulse_num},
        )
    except Exception as e:
        pass

    log_entry = {
        "timestamp": timestamp,
        "pulse": pulse_num,
        "status": "🫀 ALIVE",
        "coherence_check": "pending",
        "autonomy_loop": "sense→align→act→eval→evolve",
    }

    with open(LOG_FILE, "a") as f:
        f.write(json.dumps(log_entry) + "\n")

    print(f"[{timestamp}] Pulse #{pulse_num}: ALIVE", file=sys.stderr)


def main():
    """Run the Neural Pulsar daemon (heartbeat only, no full bootstrap)"""
    pulse_num = 0

    print(f"🫀 Neural Pulsar daemon started (PID: {os.getpid()})", file=sys.stderr)
    print(f"📝 Logging to: {LOG_FILE}", file=sys.stderr)

    try:
        while True:
            pulse_num += 1
            log_heartbeat(pulse_num)
            time.sleep(300)  # 5-minute heartbeat
    except KeyboardInterrupt:
        print(f"\n⏹️  Neural Pulsar stopped (total pulses: {pulse_num})", file=sys.stderr)
        sys.exit(0)
    except Exception as e:
        print(f"❌ Neural Pulsar error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
