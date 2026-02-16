from typing import Dict, Any, List


class AutonomyManager:
    def __init__(self):
        self.decision_matrix = {
            "TOOL_SELECTION": "HIGH",
            "PARAM_ADJUSTMENT": "MEDIUM",
            "RESOURCE_ALLOCATION": "LOW",
            "PROTOCOL_CHANGE": "NONE",
        }

    def check_autonomy(self, action_type: str, worker_profile: Dict[str, Any]) -> bool:
        level = self.decision_matrix.get(action_type, "NONE")

        if level == "HIGH":
            return True
        elif level == "MEDIUM":
            return worker_profile.get("trust_score", 0) > 0.7
        elif level == "LOW":
            return worker_profile.get("is_admin", False)
        else:
            return False

    def validate_permission(
        self, skill_name: str, required_perms: List[str], worker_perms: List[str]
    ) -> bool:
        for perm in required_perms:
            if perm not in worker_perms:
                return False
        return True


if __name__ == "__main__":
    autonomy = AutonomyManager()
    profile = {"trust_score": 0.8, "is_admin": False}
    print(f"Can adjust params? {autonomy.check_autonomy('PARAM_ADJUSTMENT', profile)}")
    print(f"Can change protocol? {autonomy.check_autonomy('PROTOCOL_CHANGE', profile)}")
