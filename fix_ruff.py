with open("organs/D-Execution/organs/intent_digestor.py") as f:
    content = f.read()

# Add import for VisionParticle at the top where intent_particle is imported
content = content.replace(
    "from intent_particle import IntentParticle, MetabolicStage",
    "from intent_particle import IntentParticle, MetabolicStage, VisionParticle",
)

# And in digest, we can use it normally now
# The _vision_decomposition definition has `root: "VisionParticle"`, replace with `root: VisionParticle` (without quotes)
content = content.replace(
    'def _vision_decomposition(self, root: "VisionParticle") -> list[IntentParticle]:',
    "def _vision_decomposition(self, root: VisionParticle) -> list[IntentParticle]:",
)

with open("organs/D-Execution/organs/intent_digestor.py", "w") as f:
    f.write(content)
print("Fixed ruff error")
