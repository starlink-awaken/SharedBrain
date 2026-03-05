with open("organs/D-Execution/organs/intent_digestor.py") as f:
    content = f.read()

# Let's replace the EXACT block

old_block = """        # 2. 决策：动态还是静态
        if use_llm and self.gateway:
            sub_particles = self._dynamic_decomposition(root_particle)
        else:
            sub_particles = self._static_decomposition(root_particle)"""

new_block = """        # 2. 决策：动态还是静态
        from intent_particle import VisionParticle
        if isinstance(root_particle, VisionParticle):
            sub_particles = self._vision_decomposition(root_particle)
        elif use_llm and self.gateway:
            sub_particles = self._dynamic_decomposition(root_particle)
        else:
            sub_particles = self._static_decomposition(root_particle)"""

if old_block in content:
    content = content.replace(old_block, new_block)
    with open("organs/D-Execution/organs/intent_digestor.py", "w") as f:
        f.write(content)
    print("Fixed!")
else:
    print("Block not found!")
