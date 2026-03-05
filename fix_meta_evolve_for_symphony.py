with open("organs/D-Logos/organs/meta_evolve.py") as f:
    content = f.read()

# We need to expose a method in MetaEvolveEngine to breakdown VisionParticle to Symphony Tasks
# based on plan.md Phase 2 Task 2.

vision_breakdown_code = """
    def breakdown_vision_to_symphony(self, vision_particle_dict: dict) -> dict:
        \"\"\"
        对接 D-Logos 的元演化能力（MetaEvolve），将 VisionParticle 自动展开为分形的 Symphony 任务流（立项->架构->实现）。
        \"\"\"
        # 1. 抽取基础信息
        vision_id = vision_particle_dict.get("id", "UNKNOWN-VISION")
        vision_intent = vision_particle_dict.get("intent", "Unknown Intent")

        # 2. 构建 Symphony 任务流 DAG
        # Anchoring (立项)
        p_anchoring = {
            "id": f"INTENT-{vision_id}-ANCHORING",
            "parent_id": vision_id,
            "root_id": vision_id,
            "intent": f"[Anchoring] 立项与范围界定 - {vision_intent}",
            "stage": "ingested",
            "symphony_phase": 1,
            "required_capabilities": ["vision_analysis", "planning"],
            "dependencies": []
        }

        # Scaffolding (架构)
        p_scaffolding = {
            "id": f"INTENT-{vision_id}-SCAFFOLDING",
            "parent_id": vision_id,
            "root_id": vision_id,
            "intent": f"[Scaffolding] 架构设计与契约制定 - {vision_intent}",
            "stage": "ingested",
            "symphony_phase": 2,
            "required_capabilities": ["architect", "system_design"],
            "dependencies": [p_anchoring["id"]]
        }

        # Implementation (实现)
        p_implementation = {
            "id": f"INTENT-{vision_id}-IMPLEMENTATION",
            "parent_id": vision_id,
            "root_id": vision_id,
            "intent": f"[Implementation] 核心代码实现 - {vision_intent}",
            "stage": "ingested",
            "symphony_phase": 3,
            "required_capabilities": ["coding", "engineering"],
            "dependencies": [p_scaffolding["id"]]
        }

        # Polishing (打磨/验收)
        p_polishing = {
            "id": f"INTENT-{vision_id}-POLISHING",
            "parent_id": vision_id,
            "root_id": vision_id,
            "intent": f"[Polishing] 质量打磨与测试验收 - {vision_intent}",
            "stage": "ingested",
            "symphony_phase": 4,
            "required_capabilities": ["testing", "qa", "code_review"],
            "dependencies": [p_implementation["id"]]
        }

        return {
            "vision_id": vision_id,
            "symphony_dag": [
                p_anchoring,
                p_scaffolding,
                p_implementation,
                p_polishing
            ]
        }
"""

if "def breakdown_vision_to_symphony" not in content:
    # Insert it right after the class definition
    content = content.replace(
        "class MetaEvolveEngine(BaseMembrane):\n",
        "class MetaEvolveEngine(BaseMembrane):\n" + vision_breakdown_code,
    )

    with open("organs/D-Logos/organs/meta_evolve.py", "w") as f:
        f.write(content)
    print("Added breakdown_vision_to_symphony to MetaEvolveEngine")
else:
    print("breakdown_vision_to_symphony already exists")
