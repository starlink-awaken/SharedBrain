import re

with open("tests/unit/organs/D-Execution/test_vision_digestor.py") as f:
    content = f.read()

# Update the test to reflect the 4 Symphony phases
new_test = """        self.assertEqual(
            len(particles), 4, "Vision should be decomposed into 4 standard Symphony lifecycle particles"
        )

        anchoring, scaffolding, implementation, polishing = particles

        # Check intents generated correctly
        self.assertIn("[Anchoring]", anchoring.intent)
        self.assertIn("[Scaffolding]", scaffolding.intent)
        self.assertIn("[Implementation]", implementation.intent)
        self.assertIn("[Polishing]", polishing.intent)

        # Check topology
        self.assertEqual(anchoring.parent_id, vp.id)
        self.assertEqual(scaffolding.parent_id, vp.id)

        self.assertIn(anchoring.id, scaffolding.dependencies)
        self.assertIn(scaffolding.id, implementation.dependencies)
        self.assertIn(implementation.id, polishing.dependencies)

        # Check required capabilities inheritance
        self.assertIn("vision_analysis", anchoring.required_capabilities)
        self.assertIn("architect", scaffolding.required_capabilities)"""

pattern = re.compile(
    r'        self\.assertEqual\(\n            len\(particles\), 3, "Vision should be decomposed into 3 standard lifecycle particles"\n        \).*?self\.assertIn\("architect", arch\.required_capabilities\)',
    re.DOTALL,
)
content = pattern.sub(new_test, content)

with open("tests/unit/organs/D-Execution/test_vision_digestor.py", "w") as f:
    f.write(content)
