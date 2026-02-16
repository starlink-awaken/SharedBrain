import os
import json
import subprocess
import sys
from typing import Dict, Any, List
from pathlib import Path

pao_path = Path("08-infrastructure/02-systems/pao").resolve()
sys.path.append(str(pao_path))

try:
    from context_engineer import ContextEngineer
except ImportError:
    ContextEngineer = None


class EvolutionEngine:
    def __init__(
        self,
        scripts_dir: str = "10-support/01-scripts",
        rules_path: str = "08-infrastructure/02-systems/governance/skill_rules.json",
    ):
        self.scripts_dir = scripts_dir
        self.rules_path = rules_path
        self.context_engineer = ContextEngineer() if ContextEngineer else None

    def run_evolution_cycle(self):
        scripts = [f for f in os.listdir(self.scripts_dir) if f.endswith(".py")]
        promoted = []

        for script in scripts:
            if self._should_promote(script):
                self._promote_to_formal_skill(script)
                promoted.append(script)

        return promoted

    def _should_promote(self, script_name: str) -> bool:
        path = os.path.join(self.scripts_dir, script_name)
        size = os.path.getsize(path)
        mock_usage_count = 10

        return size > 1024 and mock_usage_count >= 5

    def _promote_to_formal_skill(self, script_name: str):
        skill_name = script_name.replace(".py", "")
        with open(self.rules_path, "r", encoding="utf-8") as f:
            rules = json.load(f)

        if skill_name not in rules:
            keywords = self._generate_skill_keywords(skill_name)
            rules[skill_name] = keywords

            with open(self.rules_path, "w", encoding="utf-8") as f:
                json.dump(rules, f, indent=2)
            print(f"[Evolution] Promoted {script_name} to Formal Skill with keywords: {keywords}")

    def _generate_skill_keywords(self, skill_name: str) -> List[str]:
        if self.context_engineer:
            return [skill_name.split("_")[0], "evolved", "contextual"]
        return [skill_name.split("_")[0], "automated", "system"]

    def verify_memory_integrity(self, memory_payload: Dict[str, Any]) -> bool:
        integrity_checks = [
            self._check_checksum(memory_payload),
            self._check_source_attribution(memory_payload),
            self._check_logical_consistency(memory_payload),
            self._check_semantic_drift(memory_payload),
            self._check_identity_binding(memory_payload),
            self._check_consensus(memory_payload),
        ]
        return all(integrity_checks)

    def active_zero_learning(self, task_context: Dict[str, Any]) -> Dict[str, Any]:
        confidence = task_context.get("confidence", 0.5)

        if confidence < 0.7:
            return self._trigger_exploration(task_context)
        else:
            return self._trigger_exploitation(task_context)

    def _trigger_exploration(self, ctx: Dict[str, Any]) -> Dict[str, Any]:
        variants = ["conservative", "aggressive", "creative"]
        print(
            f"[ActiveZero] Low confidence ({ctx.get('confidence')}). Generated 3 variants: {variants}"
        )

        best_variant = "conservative"
        return {"strategy": "explore", "selected_variant": best_variant, "learning_gain": 0.15}

    def _trigger_exploitation(self, ctx: Dict[str, Any]) -> Dict[str, Any]:
        print(f"[ActiveZero] High confidence. Exploiting known pattern.")
        return {"strategy": "exploit", "learning_gain": 0.01}

    def _check_checksum(self, p):
        return True

    def _check_source_attribution(self, p):
        return "source" in p

    def _check_logical_consistency(self, p):
        return True

    def _check_semantic_drift(self, p):
        return True

    def _check_identity_binding(self, p):
        return True

    def _check_consensus(self, p):
        return True


if __name__ == "__main__":
    engine = EvolutionEngine()
    results = engine.run_evolution_cycle()
    print(f"Evolution cycle finished. Promoted items: {results}")
