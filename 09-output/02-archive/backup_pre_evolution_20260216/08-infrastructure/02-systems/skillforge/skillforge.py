import os
import sys
import datetime
from typing import List, Dict, Any

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../..")))

# Import Reflex
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../reflex")))
try:
    from reflex import reflex
except ImportError:
    print("Warning: Reflex module not found. SkillForge running in standalone mode.")
    reflex = None

from generator import SkillGenerator
from sandbox import SkillSandbox


class SkillForge:
    """
    SkillForge: The Evolution Engine of SharedBrain.
    Analyzes system activity to generate new capabilities (Skills).
    """

    def __init__(self):
        self.reflex = reflex
        self.generator = SkillGenerator()
        self.sandbox = SkillSandbox()

        if self.reflex:
            self.reflex.on("EVOLUTION", self.on_evolution)
            print("[SkillForge] Listening for EVOLUTION events.")

    def on_evolution(self, payload: Dict[str, Any]):
        print(f"[SkillForge] Received EVOLUTION event: {payload}")
        # In a real scenario, payload would contain observation data
        self.evolve(payload)

    def evolve(self, context: Dict[str, Any] = None):
        print("[SkillForge] Starting Evolution Cycle...")

        # 1. Generate
        pattern = {
            "name": f"AutoSkill_{datetime.datetime.now().strftime('%Y%m%d%H%M')}",
            "description": "Auto-generated skill based on evolution event.",
            "timestamp": datetime.datetime.now().strftime("%Y-%m-%d"),
        }

        generated_skill = self.generator.generate_skill(pattern)

        # 2. Test in Sandbox
        if self.sandbox.test_skill(generated_skill):
            print("[SkillForge] Skill verified in sandbox.")
            # 3. Deploy (For MVP, we just save to drafts)
            self.save_draft(generated_skill)
        else:
            print("[SkillForge] Skill verification failed. Discarding.")

    def save_draft(self, skill_data: Dict[str, str]):
        name = skill_data.get("filename", "draft.md")
        content = skill_data.get("markdown", "")

        output_dir = os.path.abspath(
            os.path.join(os.path.dirname(__file__), "../../../../09-output/03-drafts/skills")
        )
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

        output_file = os.path.join(output_dir, name)
        with open(output_file, "w") as f:
            f.write(content)

        print(f"[SkillForge] Saved verified draft: {output_file}")

        # Notify via Reflex
        if self.reflex:
            self.reflex.dispatch("SKILL_DRAFTED", {"path": output_file})


if __name__ == "__main__":
    forge = SkillForge()
    # Simulate an evolution event
    forge.evolve()
