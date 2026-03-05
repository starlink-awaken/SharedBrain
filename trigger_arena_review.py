import re

path = 'organs/D-Execution/organs/agent_orchestrator.py'
with open(path, 'r') as f:
    content = f.read()

# 1. 在 ArterialOrchestrator.__init__ 中初始化 ArenaEngine
new_init_arena = """
        # B-OS Arena — 用于 Final Review 与 智力密度评估 (Phase 4 Task 1)
        self._arena = None
        try:
            import sys
            import os
            root = os.environ.get("BOS_ROOT", os.getcwd())
            arena_path = os.path.join(root, "bin/devtools")
            if arena_path not in sys.path:
                sys.path.insert(0, arena_path)
            from arena_engine import ArenaEngine
            self._arena = ArenaEngine(agent_id="Orchestrator-Master")
        except Exception as e:
            logger.warning(f"⚠️ [Orchestrator] ArenaEngine 初始化失败: {e}")
"""

content = content.replace("self._master_worker = None", "self._master_worker = None" + new_init_arena)

# 2. 在 execute_symphony 结束处触发 review
final_trigger_code = """
        # --- 触发 B-OS Arena 全局审议 (Phase 4 Task 1) ---
        if self._arena:
            review_report = self._arena.perform_final_review(vision_id)
            # 将审议结果存入黑板 (D-Memory)
            uri_report = f"bos://memory/workspace/{vision_id}/final_review"
            try:
                from holo_memory import HoloMemory
                memory = HoloMemory()
                import json
                memory.write(key=uri_report, value=json.dumps(review_report), sacred=True)
                print(f"📝 [Orchestrator] Final Review report persisted to: {uri_report}")
            except Exception as e:
                print(f"⚠️ [Orchestrator] Failed to persist review report: {e}")

        print(f"🏁 [Orchestrator] Symphony Protocol completed for Vision: {vision_id}")"""

content = content.replace("        print(f\"🏁 [Orchestrator] Symphony Protocol completed for Vision: {vision_id}\")", final_trigger_code)

with open(path, 'w') as f:
    f.write(content)
print("Updated ArterialOrchestrator to trigger Arena Final Review")
