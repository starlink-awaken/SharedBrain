with open("organs/D-Execution/organs/intent_particle.py") as f:
    content = f.read()

# Fix the field(default="vision", init=False) issue which causes to_dict() not to capture it
# since dataclasses.asdict() might have issues or it's just not in __dict__ if init=False and we used simple __dict__.items()

old_vision_particle_def = """    # 强制覆盖基础类型
    particle_type: str = field(default="vision", init=False)"""

new_vision_particle_def = """    # 强制覆盖基础类型
    particle_type: str = "vision\""""

content = content.replace(old_vision_particle_def, new_vision_particle_def)

with open("organs/D-Execution/organs/intent_particle.py", "w") as f:
    f.write(content)

print("Fixed particle_type definition.")
