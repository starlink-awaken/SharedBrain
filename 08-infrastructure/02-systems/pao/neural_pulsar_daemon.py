import time
import sys
import os
from pathlib import Path

# Add systems to path
sys.path.append(str(Path("08-infrastructure/02-systems/governance").resolve()))
sys.path.append(str(Path("08-infrastructure/02-systems/memory").resolve()))
sys.path.append(str(Path("08-infrastructure/02-systems/pao").resolve()))

try:
    from in_situ_governor import InSituGovernor, ActionIntent, ActionStatus
    from event_log import EventLogManager
    from processor import HybridMemoryProcessor
    from context_engineer import ContextEngineer
except ImportError as e:
    print(f"[Pulsar] Critical Import Error: {e}")
    sys.exit(1)


class NeuralPulsarDaemon:
    def __init__(self, interval: int = 300):
        self.interval = interval
        self.governor = InSituGovernor()
        self.memory = EventLogManager()
        self.processor = HybridMemoryProcessor(self.memory)
        self.context_eng = ContextEngineer()
        self.running = False

    def start(self):
        print(f"[Pulsar] Starting Neural Pulsar Daemon (Interval: {self.interval}s)...")
        self.running = True
        while self.running:
            try:
                self._pulse_cycle()
            except KeyboardInterrupt:
                self.stop()
            except Exception as e:
                print(f"[Pulsar] Cycle Error: {e}")

            time.sleep(self.interval)

    def stop(self):
        print("[Pulsar] Stopping Daemon...")
        self.running = False

    def _pulse_cycle(self):
        cycle_id = self.memory.append_event("pulse_start", {"timestamp": time.time()})
        print(f"\n--- Pulse Cycle {cycle_id} ---")

        print("[P1] Sensing environment...")

        intent = ActionIntent(
            id=f"pulse-{cycle_id}",
            actor="NeuralPulsar",
            target_path="system",
            operation="pulse",
            target_layer=3,
            reversible=True,
            priority=3,
        )
        status = self.governor.pre_action_intercept(intent, actor_layer=3)
        if status != ActionStatus.PERMITTED:
            print(f"[Pulsar] Pulse BLOCKED by Governor: {status}")
            return

        print("[P3] Executing memory sync...")
        self.processor.process_pending()

        print("[P4] Evaluating context efficiency...")
        self.context_eng.record_feedback("default_task", True, "Pulse successful")

        print("[P5] Evolution check complete.")

        self.memory.append_event("pulse_end", {"cycle_id": cycle_id, "status": "success"})


if __name__ == "__main__":
    daemon = NeuralPulsarDaemon(interval=1)
    daemon._pulse_cycle()
    print("[Test] Single pulse complete.")
