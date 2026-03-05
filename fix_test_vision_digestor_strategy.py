with open("tests/unit/organs/D-Execution/test_vision_digestor.py") as f:
    content = f.read()

# Add NONE strategy to vp context_snapshot
content = content.replace(
    'vision_domain="core_system",',
    'vision_domain="core_system",\n            context_snapshot={"metabolic_strategy": "NONE"},',
)

with open("tests/unit/organs/D-Execution/test_vision_digestor.py", "w") as f:
    f.write(content)
