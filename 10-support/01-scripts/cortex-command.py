import sys
import os
import time
from pathlib import Path

# Add systems to path
sys.path.append(str(Path("08-infrastructure/02-systems/pao").resolve()))
sys.path.append(str(Path("08-infrastructure/02-systems/governance").resolve()))
sys.path.append(str(Path("08-infrastructure/02-systems/memory").resolve()))

try:
    from neural_pulsar_daemon import NeuralPulsarDaemon
except ImportError:
    # Fallback if paths are tricky in this env
    print("Error: Could not import NeuralPulsarDaemon. Check paths.")
    sys.exit(1)


def issue_command(query):
    print(f"🧠 [Cortex Command] User: '{query}'")

    bulletin_path = "08-infrastructure/01-hive/Bulletin.md"
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
    entry = f"\n- [{timestamp}] **TASK**: {query} (Status: PENDING)"

    with open(bulletin_path, "a") as f:
        f.write(entry)
    print(f"📨 Request logged to {bulletin_path}")

    print("⚡ Triggering Neural Pulsar cycle...")
    daemon = NeuralPulsarDaemon(interval=0)
    daemon._pulse_cycle()

    print("✅ Command processed.")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 cortex_command.py <query>")
        sys.exit(1)

    issue_command(sys.argv[1])
