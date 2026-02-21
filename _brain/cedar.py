import time
import sqlite3
import json
import os
from enum import Enum
from dataclasses import dataclass
from typing import Dict, List, Optional
from pathlib import Path


class RiskLevel(Enum):
    SAFE = "safe"
    ELEVATED = "elevated"
    RISKY = "risky"
    CRITICAL = "critical"


class CedarEngine:
    """
    S5 Risk Engine: Dynamics and Precedent Warning.
    Analyzes historical violations to adjust real-time risk scores.
    """
    def __init__(self, db_path: str = "07-memory/02-state/event_log.db"):
        self.db_path = db_path
        self.thresholds = {
            RiskLevel.SAFE: 0.25,
            RiskLevel.ELEVATED: 0.50,
            RiskLevel.RISKY: 0.75,
            RiskLevel.CRITICAL: 1.0,
        }
        self.action_risk = {
            "read": 0.05, 
            "write": 0.40, 
            "delete": 0.85, 
            "execute": 0.60,
            "mkdir": 0.30,
            "rename": 0.50
        }

    def _get_precedent_score(self, target: str) -> float:
        """
        S5: Analyzes event_log for recent violations on the target path.
        Checks the JSON payload for the 'target' field.
        """
        if not os.path.exists(self.db_path):
            return 0.0

        try:
            # Normalize target for search
            target_clean = target.replace("'", "''")
            
            # Look back 24 hours
            one_day_ago = time.time() - (24 * 3600)
            
            with sqlite3.connect(self.db_path) as conn:
                # In our schema, 'target' is a key inside the 'payload' JSON string.
                # Query: type='layer_violation' AND payload contains target_path
                query = """
                    SELECT COUNT(*) FROM events 
                    WHERE type = 'layer_violation' 
                    AND payload LIKE ? 
                    AND timestamp > ?
                """
                # Use LIKE to find the target path inside the JSON string
                pattern = f"%{target_clean}%"
                cursor = conn.execute(query, (pattern, one_day_ago))
                count = cursor.fetchone()[0]
                
                # Formula: 0.15 risk increment per violation, maxed at 0.6
                return min(count * 0.15, 0.6)
        except Exception as e:
            print(f"[CEDAR_ERROR] Failed to query precedents: {e}")
            return 0.0

    def get_success_rate(self, actor: str) -> float:
        """Calculates success rate (CCI) for an actor: 1 - (violations / total_actions)."""
        if not os.path.exists(self.db_path):
            return 1.0

        try:
            with sqlite3.connect(self.db_path) as conn:
                # Count total relevant actions by this actor in the last 7 days
                seven_days_ago = time.time() - (7 * 24 * 3600)
                
                # Total actions (audit or violation)
                total_query = """
                    SELECT COUNT(*) FROM events 
                    WHERE (type = 'audit' OR type = 'layer_violation' OR type = 'governance')
                    AND payload LIKE ? 
                    AND timestamp > ?
                """
                actor_pattern = f"%{actor}%"
                cursor = conn.execute(total_query, (actor_pattern, seven_days_ago))
                total = cursor.fetchone()[0] or 0
                
                if total == 0:
                    return 1.0 # New agents start with clean slate
                
                # Violation count
                violation_query = """
                    SELECT COUNT(*) FROM events 
                    WHERE type = 'layer_violation' 
                    AND payload LIKE ? 
                    AND timestamp > ?
                """
                cursor = conn.execute(violation_query, (actor_pattern, seven_days_ago))
                violations = cursor.fetchone()[0] or 0
                
                return max(0.0, 1.0 - (violations / total))
        except Exception as e:
            print(f"[CEDAR_ERROR] Failed to calculate success rate: {e}")
            return 0.5 # Penalty for system error

    def assess(self, actor: str, action: str, target: str) -> Dict:
        # 1. Base action risk
        base_score = self.action_risk.get(action, 0.50)
        
        # 2. Add precedent risk (S5)
        precedent_score = self._get_precedent_score(target)
        
        # 3. Final Score (Bounded at 1.0)
        final_score = min(base_score + precedent_score, 1.0)

        # 4. Determine Level
        level = RiskLevel.SAFE
        for lvl, threshold in self.thresholds.items():
            if final_score <= threshold:
                level = lvl
                break
        else:
            level = RiskLevel.CRITICAL

        # 5. Generate Warnings
        warnings = []
        if precedent_score > 0:
            warnings.append(f"PRECEDENT_WARNING: Recent violations detected on target path ({int(precedent_score/0.15)} events).")
        
        if final_score >= 0.8:
            warnings.append("RISK_ALERT: High destructive potential detected.")

        return {
            "score": round(final_score, 3),
            "base_score": base_score,
            "precedent_score": precedent_score,
            "level": level.value,
            "warnings": warnings,
            "recommendation": "BLOCK" if level == RiskLevel.CRITICAL else "PERMIT",
        }


if __name__ == "__main__":
    cedar = CedarEngine()
    print(json.dumps(cedar.assess("@Worker-Test", "write", "02-heaven/test.md"), indent=2))
