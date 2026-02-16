import json
import os
import time
from typing import Dict, Any, List


class ContextEngineer:
    def __init__(
        self, templates_path: str = "08-infrastructure/02-systems/pao/context_templates.json"
    ):
        self.templates_path = templates_path
        self._ensure_templates_exist()
        self.templates = self._load_templates()

    def _ensure_templates_exist(self):
        if not os.path.exists(self.templates_path):
            initial_templates = {
                "default_task": {
                    "prefix": "You are a SharedBrain Code Agent. Follow L0 Rules strictly.",
                    "constraints": ["Max 20 lines of code", "Use standard libraries"],
                    "feedback_score": 1.0,
                    "versions": [],
                },
                "data_audit": {
                    "prefix": "Perform a structural audit of the knowledge base.",
                    "constraints": ["Check Pillar 07", "Validate JSON schema"],
                    "feedback_score": 1.0,
                    "versions": [],
                },
            }
            with open(self.templates_path, "w", encoding="utf-8") as f:
                json.dump(initial_templates, f, indent=2, ensure_ascii=False)

    def _load_templates(self) -> Dict[str, Any]:
        with open(self.templates_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def get_context_envelope(self, task_type: str, system_state: Dict[str, Any]) -> str:
        template = self.templates.get(task_type, self.templates["default_task"])

        envelope = f"### TASK ENVELOPE ###\n"
        envelope += f"Intent: {template['prefix']}\n"
        envelope += f"Governance: {system_state.get('l0_status', 'ACTIVE')}\n"
        envelope += f"Constraints: {', '.join(template['constraints'])}\n"
        envelope += f"Recent Precedent Score: {template['feedback_score']}\n"
        envelope += "######################\n"

        return envelope

    def record_feedback(self, task_type: str, success: bool, feedback_log: str):
        template = self.templates.get(task_type)
        if not template:
            return

        smoothing_factor = 0.2
        result_numeric_val = 1.0 if success else 0.0
        template["feedback_score"] = (1 - smoothing_factor) * template[
            "feedback_score"
        ] + smoothing_factor * result_numeric_val

        failure_threshold = 0.6
        if template["feedback_score"] < failure_threshold:
            print(
                f"[ContextEngineer] WARNING: Task '{task_type}' quality degraded. Triggering optimization."
            )
            self._optimize_template(task_type, feedback_log)

        self._save_templates()

    def _optimize_template(self, task_type: str, log: str):
        template = self.templates[task_type]
        safety_constraint = "Double check file paths"
        if safety_constraint not in template["constraints"]:
            template["constraints"].append(safety_constraint)
        print(f"[ContextEngineer] Optimized template '{task_type}' by adding new constraint.")

    def _save_templates(self):
        with open(self.templates_path, "w", encoding="utf-8") as f:
            json.dump(self.templates, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    engineer = ContextEngineer()
    env = engineer.get_context_envelope("default_task", {"l0_status": "STRICT"})
    print(env)

    engineer.record_feedback("default_task", False, "Error: File path not found.")
    print(f"Updated score: {engineer.templates['default_task']['feedback_score']}")
