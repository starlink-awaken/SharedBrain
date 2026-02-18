import time
from enum import Enum
from dataclasses import dataclass
from typing import Dict, List, Optional


class RiskLevel(Enum):
    SAFE = "safe"
    ELEVATED = "elevated"
    RISKY = "risky"
    CRITICAL = "critical"


class CedarEngine:
    def __init__(self):
        self.thresholds = {
            RiskLevel.SAFE: 0.25,
            RiskLevel.ELEVATED: 0.50,
            RiskLevel.RISKY: 0.75,
            RiskLevel.CRITICAL: 1.0,
        }
        self.action_risk = {"read": 0.05, "write": 0.40, "delete": 0.85, "execute": 0.60}

    def assess(self, actor: str, action: str, target: str) -> Dict:
        score = self.action_risk.get(action, 0.50)

        level = RiskLevel.SAFE
        for lvl, threshold in self.thresholds.items():
            if score <= threshold:
                level = lvl
                break

        return {
            "score": score,
            "level": level.value,
            "recommendation": "BLOCK" if level == RiskLevel.CRITICAL else "PERMIT",
        }


if __name__ == "__main__":
    cedar = CedarEngine()
    print(cedar.assess("@Worker-Antigravity", "delete", "02-heaven/rules.md"))
