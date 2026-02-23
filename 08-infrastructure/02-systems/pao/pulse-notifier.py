import os
import json
import time
from pathlib import Path
from typing import Dict, Any


class PulseNotifier:
    """
    Pulse Notification System: Real-time delivery of INT2 suggestions.
    Supports local desktop notifications and IM-style logging.
    """

    def __init__(self, notification_log: str = "09-output/04-visuals/pulse_notifications.jsonl"):
        self.notification_log = notification_log
        os.makedirs(os.path.dirname(self.notification_log), exist_ok=True)

    def notify(self, interrupt_payload: Dict[str, Any]):
        """Delivers the notification to the operator."""
        msg = interrupt_payload.get("msg", "System Pulse Alert")
        suggestions = interrupt_payload.get("suggestions", [])

        print(f"🔔 [PulseNotification] ALERT: {msg}")
        for s in suggestions:
            print(f"  👉 Suggestion: {s}")

        # Persist notification for UI/IM bridge
        self._log_notification(interrupt_payload)

        # Trigger OS-level notification (Platform dependent)
        self._trigger_os_notify(msg)

    def _log_notification(self, payload: Dict[str, Any]):
        entry = {
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "payload": payload,
            "delivered": True,
        }
        with open(self.notification_log, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    def _trigger_os_notify(self, message: str):
        # Implementation for macOS/Linux/Windows notifications
        # For now, we simulate with a terminal bell or specific log
        try:
            if os.name == "posix":  # macOS/Linux
                # Simple terminal bell
                sys.stdout.write("\a")
                sys.stdout.flush()
        except:
            pass


if __name__ == "__main__":
    import sys

    notifier = PulseNotifier()
    notifier.notify(
        {"msg": "Test Notification", "suggestions": ["Verify the new notification system"]}
    )
