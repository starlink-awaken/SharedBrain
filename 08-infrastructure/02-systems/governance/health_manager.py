from typing import Dict, Any


class SystemHealthManager:
    def __init__(self, context_limit: float = 0.90):
        self.context_limit = context_limit

    def get_degradation_level(self, current_load: float) -> int:
        if current_load < 0.70:
            return 0
        elif current_load < 0.90:
            return 1
        elif current_load < 0.95:
            return 2
        else:
            return 3

    def should_inject_context(self, current_load: float, relevance_score: float) -> bool:
        level = self.get_degradation_level(current_load)

        if level == 0:
            return relevance_score > 0.5
        elif level == 1:
            return relevance_score > 0.8
        elif level == 2:
            return relevance_score > 0.95
        else:
            return False

    def handle_emergency(self):
        print("[HealthManager] EMERGENCY: Triggering Compact Protocol.")
        return True


if __name__ == "__main__":
    health = SystemHealthManager()
    print(f"Level at 0.85: {health.get_degradation_level(0.85)}")
    print(f"Should inject (0.85 load, 0.6 relevance): {health.should_inject_context(0.85, 0.6)}")
