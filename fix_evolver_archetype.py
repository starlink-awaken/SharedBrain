import re

path = 'organs/D-Genesis/organs/autonomous_evolver.py'
with open(path, 'r') as f:
    content = f.read()

archetype_solidification_code = """
    # --- 知识固化与 Archetype 提取 (Phase 4 Task 2) ---
    
    def solidify_knowledge_to_archetype(self, review_report: dict) -> dict:
        \"\"\"
        将成功跑通的任务经验、架构规范固化为 Z-Spore 下的 Archetype。
        \"\"\"
        vision_id = review_report.get("vision_id", "UNKNOWN")
        score = review_report.get("metrics", {}).get("holographic_score", 0.0)
        
        print(f"🧬 [Genesis] 正在固化愿景 {vision_id} 的知识到 Archetype (Score: {score})...")
        
        if score < 2.0:
            print(f"⚠️ [Genesis] 智力密度分值过低 ({score})，跳过固化。")
            return {"status": "skipped", "reason": "score_too_low"}
            
        try:
            # 1. 构造 Archetype 目录
            archetype_name = f"archetype_{vision_id.lower().replace('-', '_')}"
            z_spore_path = os.path.join(os.environ.get("BOS_ROOT", "."), "nucleus/Z-Spore/archetypes/history")
            os.makedirs(z_spore_path, exist_ok=True)
            
            # 2. 生成元数据文件
            archetype_data = {
                "id": archetype_name,
                "origin_vision": vision_id,
                "solidification_time": time.time() if 'time' in globals() else None,
                "performance_score": score,
                "knowledge_tags": ["auto_solidified", "phase4_evolution"],
                "review_metrics": review_report.get("metrics", {})
            }
            
            output_file = os.path.join(z_spore_path, f"{archetype_name}.json")
            import json
            with open(output_file, 'w') as f:
                json.dump(archetype_data, f, indent=4)
                
            print(f"✅ [Genesis] 知识已成功固化至: nucleus/Z-Spore/archetypes/history/{archetype_name}.json")
            return {"status": "success", "archetype_id": archetype_name, "path": output_file}
            
        except Exception as e:
            print(f"❌ [Genesis] 知识固化失败: {e}")
            return {"status": "error", "message": str(e)}
"""

if "def solidify_knowledge_to_archetype" not in content:
    # 插入到 class 内部
    insertion_point = content.find("def validate_internal_state")
    if insertion_point != -1:
        content = content[:insertion_point] + archetype_solidification_code + "\n    " + content[insertion_point:]
        with open(path, 'w') as f:
            f.write(content)
        print("Updated AutonomousEvolver with Solidification logic")
    else:
        print("Could not find insertion point in AutonomousEvolver")
