import re

path = 'organs/D-Execution/organs/agent_orchestrator.py'
with open(path, 'r') as f:
    content = f.read()

# 1. 注入 AutonomousEvolver
new_init_evolver = """
        # D-Genesis AutonomousEvolver — 用于知识固化 (Phase 4 Task 2)
        self._evolver = None
        try:
            import sys
            import os
            root = os.environ.get("BOS_ROOT", os.getcwd())
            genesis_path = os.path.join(root, "organs/D-Genesis/organs")
            if genesis_path not in sys.path:
                sys.path.insert(0, genesis_path)
            from autonomous_evolver import Evolver
            self._evolver = Evolver
        except Exception as e:
            logger.warning(f"⚠️ [Orchestrator] AutonomousEvolver 注入失败: {e}")
"""

if "self._evolver = None" not in content:
    content = content.replace("self._arena = None", "self._arena = None" + new_init_evolver)

# 2. 在 review 后触发固化
solidify_trigger_code = """
            review_report = self._arena.perform_final_review(vision_id)
            
            # --- 自动触发知识固化 (Phase 4 Task 2) ---
            if self._evolver and review_report.get("verdict") == "PASSED":
                self._evolver.solidify_knowledge_to_archetype(review_report)
"""

if "self._evolver.solidify_knowledge_to_archetype" not in content:
    content = content.replace('review_report = self._arena.perform_final_review(vision_id)', solidify_trigger_code)

with open(path, 'w') as f:
    f.write(content)
print("Updated ArterialOrchestrator to trigger Knowledge Solidification")
