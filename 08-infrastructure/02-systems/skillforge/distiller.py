import json
import os
import time
from typing import Dict, List, Any


class SkillDistiller:
    """
    RFC-009 Completion: SKILLRL - Skill Experience Distiller (L3).
    Implements experience-based pruning of the Skill Registry.
    Differentiates success/failure patterns to refine system intelligence.
    """

    def __init__(
        self, registry_path: str = "08-infrastructure/02-systems/skillforge/registry/community"
    ):
        self.registry_path = registry_path
        self.stats_file = "08-infrastructure/02-systems/skillforge/skill_stats.json"
        self._load_stats()

    def _load_stats(self):
        if os.path.exists(self.stats_file):
            with open(self.stats_file, "r") as f:
                self.stats = json.load(f)
        else:
            self.stats = {}

    def log_execution(self, skill_id: str, success: bool, coherence_gain: float):
        """Updates skill performance metrics."""
        if skill_id not in self.stats:
            self.stats[skill_id] = {"success": 0, "fail": 0, "total": 0, "avg_gain": 0.0}

        s = self.stats[skill_id]
        s["total"] += 1
        if success:
            s["success"] += 1
            # Weighted average for gain
            s["avg_gain"] = (s["avg_gain"] * (s["success"] - 1) + coherence_gain) / s["success"]
        else:
            s["fail"] += 1

        self._save_stats()

    def prune_low_performers(self, threshold: float = 0.3):
        """Identifies and marks low-efficiency skills for removal."""
        candidates = []
        for skill_id, data in self.stats.items():
            if data["total"] > 5:  # Sample size check
                reliability = data["success"] / data["total"]
                if reliability < threshold:
                    candidates.append(skill_id)
                    print(
                        f"🗑️ [SKILLRL] Flagging low-performer: {skill_id} (Reliability: {reliability:.2f})"
                    )
        return candidates

    def _save_stats(self):
        with open(self.stats_file, "w") as f:
            json.dump(self.stats, f, indent=2)
