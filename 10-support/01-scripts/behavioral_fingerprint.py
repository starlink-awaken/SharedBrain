import json
import os
from datetime import datetime


class FingerprintLogger:
    """Records and retrieves agent behavioral patterns."""
    def __init__(self, storage_path: str = '07-memory/02-state/fingerprints.json'):
        self.storage_path = storage_path
        if not os.path.exists(os.path.dirname(self.storage_path)):
            os.makedirs(os.path.dirname(self.storage_path))

    def log_event(self, agent_id: str, action: str, target: str):
        event = {
            'timestamp': str(datetime.now()),
            'agent_id': agent_id,
            'action': action,
            'target': target
        }
        events = self._load_data()
        if agent_id not in events:
            events[agent_id] = []
        events[agent_id].append(event)
        self._save_data(events)

    def get_events(self, agent_id: str):
        data = self._load_data()
        return data.get(agent_id, [])

    def _load_data(self):
        if os.path.exists(self.storage_path):
            try:
                with open(self.storage_path) as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}

    def _save_data(self, data):
        with open(self.storage_path, 'w') as f:
            json.dump(data, f, indent=2)
