import re

path = 'bin/devtools/arena_engine.py'
with open(path, 'r') as f:
    content = f.read()

# 1. 增加对 FactGraph 的依赖注入 (Lazy)
review_logic = """
    # --- 全局审议机制 (Phase 4 Task 1) ---
    
    def _get_fact_graph(self):
        \"\"\"获取事实图谱单例\"\"\"
        try:
            import os
            import sys
            root = os.environ.get("BOS_ROOT", os.getcwd())
            memory_path = os.path.join(root, "organs/D-Memory/organs")
            if memory_path not in sys.path:
                sys.path.insert(0, memory_path)
            from fact_graph import Graph
            return Graph
        except ImportError:
            return None

    def perform_final_review(self, vision_id: str) -> dict:
        \"\"\"
        扩展 B-OS Arena 的复盘机制：触发基于图谱事实的全局审议 (Final Review)。
        通过递归查询事实图谱，评估整个愿景执行链条的质量与 EU 效率。
        \"\"\"
        print(f"🏛️  [Arena] 正在对愿景 {vision_id} 执行全局审议 (Final Review)...")
        graph = self._get_fact_graph()
        if not graph:
            return {"status": "error", "message": "FactGraph not available"}
            
        # 1. 获取该愿景下的所有事实 (递归查询产物链)
        facts = graph.recursive_query(start_entity=vision_id, max_depth=5, direction="forward")
        
        # 2. 统计审议指标
        artifacts = [f for f in facts if f['pred'] == 'produces']
        experiences = [f for f in facts if f['pred'] == 'learned']
        errors = [f for f in facts if f['pred'] == 'failed_with']
        
        # 3. 计算智力密度初稿 (基于图谱节点)
        # 智力密度 ≈ (产物数 + 经验数) / (1 + 错误数)
        score = (len(artifacts) * 2.0 + len(experiences) * 1.5) / (1.0 + len(errors))
        
        review_report = {
            "vision_id": vision_id,
            "audit_timestamp": time.time(),
            "metrics": {
                "artifact_count": len(artifacts),
                "experience_count": len(experiences),
                "error_count": len(errors),
                "holographic_score": round(score, 4)
            },
            "verdict": "PASSED" if score > 1.0 else "NEEDS_IMPROVEMENT",
            "critical_path": [f"{f['sub']} --({f['pred']})--> {f['obj']}" for f in facts[:10]]
        }
        
        print(f"✅ [Arena] 全局审议完成。分形分值: {review_report['metrics']['holographic_score']}")
        return review_report
"""

if "def perform_final_review" not in content:
    # 插入到 ArenaEngine 类中
    # 找到 class ArenaEngine: 的位置
    match = re.search(r'class ArenaEngine:', content)
    if match:
        insertion_point = content.find('def', match.end())
        content = content[:insertion_point] + review_logic + "\n    " + content[insertion_point:]
        with open(path, 'w') as f:
            f.write(content)
        print("Updated ArenaEngine with Final Review logic")
    else:
        print("ArenaEngine class not found")
