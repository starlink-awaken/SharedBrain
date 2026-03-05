import re

with open("organs/D-Execution/organs/intent_digestor.py") as f:
    content = f.read()

new_vision_logic = """
    def _vision_decomposition(self, root: VisionParticle) -> list[IntentParticle]:
        \"\"\"将顶层 VisionParticle 通过 D-Logos 的 MetaEvolveEngine 拆解为 Symphony 任务流。\"\"\"
        try:
            import sys
            import os
            from pathlib import Path
            root_path = Path(os.getcwd())
            d_logos_path = str(root_path / "organs/D-Logos/organs")
            if d_logos_path not in sys.path:
                sys.path.insert(0, d_logos_path)

            from meta_evolve import MetaEvolveEngine
            engine = MetaEvolveEngine()

            # 使用 MetaEvolveEngine 进行分形拆解
            breakdown_result = engine.breakdown_vision_to_symphony(root.to_dict())

            particles = []
            for p_dict in breakdown_result["symphony_dag"]:
                p = IntentParticle.from_dict(p_dict)
                particles.append(p)

            return particles

        except Exception as e:
            print(f"⚠️ [Digestor] MetaEvolveEngine 拆解失败，降级到静态拆解: {e}")
            # Fallback static decomposition
            p_arch = IntentParticle(
                intent=f"[{root.vision_domain}] Architecture Design for {root.intent}",
                parent_id=root.id,
                root_id=root.root_id,
                estimated_eu=root.estimated_eu * 0.3,
                required_capabilities=["architect", "planning"]
            )

            p_impl = IntentParticle(
                intent=f"[{root.vision_domain}] Core Implementation for {root.intent}",
                parent_id=root.id,
                root_id=root.root_id,
                dependencies=[p_arch.id],
                estimated_eu=root.estimated_eu * 0.5,
                required_capabilities=["coding", "engineering"]
            )

            p_test = IntentParticle(
                intent=f"[{root.vision_domain}] Validation & Acceptance for {root.intent}",
                parent_id=root.id,
                root_id=root.root_id,
                dependencies=[p_impl.id],
                estimated_eu=root.estimated_eu * 0.2,
                required_capabilities=["testing", "qa"]
            )

            return [p_arch, p_impl, p_test]
"""

# replace the old _vision_decomposition
old_vision_logic_start = (
    "def _vision_decomposition(self, root: VisionParticle) -> list[IntentParticle]:"
)
old_vision_logic_end = "return [p_arch, p_impl, p_test]"

# We'll just regex replace the whole method
pattern = re.compile(
    r"    def _vision_decomposition\(self, root: VisionParticle\) -> list\[IntentParticle\]:.*?return \[p_arch, p_impl, p_test\]",
    re.DOTALL,
)
content = pattern.sub(new_vision_logic.strip("\n"), content)

with open("organs/D-Execution/organs/intent_digestor.py", "w") as f:
    f.write(content)

print("Updated IntentDigestor to use MetaEvolveEngine for VisionParticle")
