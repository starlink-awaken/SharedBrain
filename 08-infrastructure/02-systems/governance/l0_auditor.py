import threading
import time


class L0Auditor(threading.Thread):
    def __init__(self, event_bus=None, economy_ledger=None):
        super().__init__()
        self.event_bus = event_bus
        self.economy_ledger = economy_ledger
        self.daemon = True
        self.running = False
        self.violations_detected = 0

    def run(self):
        self.running = True
        while self.running:
            # Mock listening to event bus
            time.sleep(0.1)

    def stop(self):
        self.running = False

    def check_event(self, event):
        """
        Mock L0 violation check.
        """
        payload = event.get("payload", {})
        if "02-heaven" in str(payload) and event.get("intent") == "WRITE_FILE":
            self.violations_detected += 1
            self.trigger_rollback(event.get("sender"))
            return True
        return False

    def trigger_rollback(self, agent_id):
        """
        Mock rollback trigger.
        """
        if self.event_bus:
            self.event_bus.publish(
                {
                    "sender": "L0Auditor",
                    "receiver": "AgenticWorkflowEngine",
                    "intent": "ROLLBACK_COMMAND",
                    "payload": {"agent_id": agent_id},
                }
            )
