import re

path = 'organs/D-Execution/organs/agent_orchestrator.py'
with open(path, 'r') as f:
    content = f.read()

# 1. 在 review 后根据表现调整经济杠杆
economy_trigger_code = """
            # --- 自动触发知识固化 (Phase 4 Task 2) ---
            if self._evolver and review_report.get("verdict") == "PASSED":
                self._evolver.solidify_knowledge_to_archetype(review_report)
                
            # --- 联动 D-Economy 调整权重 (Phase 4 Task 3) ---
            try:
                import sys
                import os
                root = os.environ.get("BOS_ROOT", os.getcwd())
                economy_path = os.path.join(root, "organs/D-Economy/organs")
                if economy_path not in sys.path:
                    sys.path.insert(0, economy_path)
                from energy_ledger import Ledger
                
                # 为 Master 和参与的 Worker 增加经济杠杆
                if self._master_worker:
                    delta = 0.1 if review_report.get("verdict") == "PASSED" else -0.05
                    Ledger.adjust_worker_leverage(self._master_worker, delta)
            except Exception as e:
                logger.warning(f"⚠️ [Orchestrator] 经济杠杆调整失败: {e}")
"""

if "Ledger.adjust_worker_leverage" not in content:
    content = content.replace('            # --- 自动触发知识固化 (Phase 4 Task 2) ---\n            if self._evolver and review_report.get("verdict") == "PASSED":\n                self._evolver.solidify_knowledge_to_archetype(review_report)', economy_trigger_code)

with open(path, 'w') as f:
    f.write(content)
print("Updated ArterialOrchestrator to trigger Economy Adjustment")
