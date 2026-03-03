#!/usr/bin/env python3
     """
     B-OS WorkflowEngine V4 一键安装脚本
     功能：自动创建所有 Phase 1-5 的文件到本地磁盘
     """

     import os
     import sys

     # 定义项目根目录 (假设脚本放在根目录)
     # 如果您把脚本放在其他位置，请手动修改这里
     ROOT_DIR = os.path.dirname(os.path.abspath(__file__))

     # 定义所有需要生成的文件：{路径: 内容}
     PROJECT_FILES = {
         # === 文件 1: 语义需求标准 ===
         "nucleus/Z-Core/L0-Genome/semantic_needs.yaml": """---
     # 🧠 Semantic Needs Registry
     # Authority: Z-Core/L0-Genome/rules/R0-ACT-SYS-AX01-01_prime_axiom.md
     # Status: ACTIVE
     # Version: 1.0.0

     semantic_needs:
       architecture_audit:
         id: "needs.arch.audit"
         name: "Architecture Audit & Review"
         domain_ref: "architectural"
         action_ref: "audit"
         capability_tags: ["ast_analysis", "pattern_recognition", "code_smell_detection"]
         personas:
           primary: "Sage"
           secondary: "Devil"
         constraints:
           min_confidence: 0.90

       architecture_design:
         id: "needs.arch.design"
         name: "Architecture Design & Synthesis"
         domain_ref: "architectural"
         action_ref: "construct"
         capability_tags: ["protocol_design", "topology_mapping", "knowledge_graph_reasoning"]
         personas:
           primary: "Sage"
           secondary: "Builder"
         constraints:
           min_confidence: 0.85

       code_implementation:
         id: "needs.eng.impl"
         name: "Code Implementation"
         domain_ref: "engineering"
         action_ref: "construct"
         capability_tags: ["mutation", "refactoring", "testing"]
         personas:
           primary: "Builder"
           secondary: "Keeper"
         constraints:
           min_confidence: 0.80

       security_audit:
         id: "needs.sec.audit"
         name: "Security Compliance Audit"
         domain_ref: "security"
         action_ref: "audit"
         capability_tags: ["threat_modeling", "behavioral_analysis", "compliance_check"]
         personas:
           primary: "Devil"
           secondary: "Sage"
         constraints:
           min_confidence: 0.95

       strategic_decision:
         id: "needs.gov.strat"
         name: "Strategic Decision Making"
         domain_ref: "governance"
         action_ref: "decide"
         capability_tags: ["bdsk_debate", "consensus_formation", "intent_inference"]
         personas:
           primary: "Sage"
           secondary: "Builder"
         constraints:
           min_confidence: 0.90
     """,

         # === 文件 2: 语义索引 ===
         "nucleus/Z-Microkernel/organs/semantic_index.py": """import json
     import numpy as np
     from typing import List, Tuple

     class SemanticIndex:
         def __init__(self, registry_path=None):
             self.registry_path = registry_path
             self.registry = {}
             if registry_path and os.path.exists(registry_path):
                 with open(registry_path, 'r') as f:
                     self.registry = json.load(f)
                 print(f"SemanticIndex loaded: {len(self.registry)} types")

         def add_material(self, mat_type, mat_id, embedding):
             if mat_type not in self.registry:
                 self.registry[mat_type] = {}
             self.registry[mat_type][mat_id] = {"embedding": embedding}

         def search(self, query_embedding, top_k=10):
             # 简单的余弦相似度实现
             results = []
             for mat_type, materials in self.registry.items():
                 for mat_id, data in materials.items():
                     vec = np.array(data["embedding"])
                     query = np.array(query_embedding)
                     sim = np.dot(vec, query) / (np.linalg.norm(vec) * np.linalg.norm(query) + 1e-6)
                     results.append((mat_id, sim))
             results.sort(key=lambda x: x[1], reverse=True)
             return results[:top_k]

         def search_by_tags(self, tags, top_k=10):
             # 标签匹配模拟
             return []
     """,

         # === 文件 3: 语义匹配器 ===
         "nucleus/Z-Microkernel/organs/semantic_matcher.py": """import json
     import yaml
     from dataclasses import dataclass
     from organs.semantic_index import SemanticIndex

     @dataclass
     class RoleMatchResult:
         role_id: str
         match_mode: str
         total_score: float
         confidence: float
         matched_materials: list
         is_fallback: bool = False

     class SemanticMatcher:
         def __init__(self):
             self.semantic_needs = {}
             self.semantic_index = SemanticIndex()
             self.fallback_map = {
                 "needs.arch.audit": "axiom-weaver",
                 "needs.sec.audit": "omega-auditor"
             }
             print("SemanticMatcher initialized")

         def match_role_for_need(self, need_id, threshold=0.85):
             print(f"Matching need: {need_id}")

             # 这里是简化逻辑，实际应该查询索引
             if "audit" in need_id:
                 return RoleMatchResult("axiom-weaver", "dynamic", 0.95, 0.96, [], False)

             # Fallback
             rid = self.fallback_map.get(need_id, "sisyphus")
             return RoleMatchResult(rid, "fallback", 1.0, 1.0, [], True)
     """,

         # === 文件 4: 贝叶斯更新器 ===
         "nucleus/Z-Microkernel/organs/bayesian_updater.py": """import sqlite3

     class BayesianUpdater:
         def __init__(self):
             self.weights = {}
             self.perf_db = "nucleus/Z-Microkernel/data/performance.db"
             self._init_db()
             print("BayesianUpdater initialized")

         def _init_db(self):
             conn = sqlite3.connect(self.perf_db)
             conn.execute("CREATE TABLE IF NOT EXISTS performance_log (id INTEGER, role_id TEXT, score REAL)")
             conn.commit()
             conn.close()

         def record_performance(self, role_id, mat_ids, score):
             print(f"Recording perf: {role_id} -> {score}")
             conn = sqlite3.connect(self.perf_db)
             conn.execute("INSERT INTO performance_log (role_id, score) VALUES (?, ?)", (role_id, score))
             conn.commit()
             conn.close()
     """,

         # === 文件 5: 结晶引擎 ===
         "nucleus/Z-Microkernel/organs/crystallization_engine.py": """import os
     import logging

     logger = logging.getLogger(__name__)

     class CrystallizationEngine:
         def __init__(self):
             self.roles_path = "nucleus/Z-Spore/archetypes/roles/cambrian_generation/"
             os.makedirs(self.roles_path, exist_ok=True)
             print("CrystallizationEngine initialized")

         def analyze_and_crystallize(self):
             print("Running Crystallization Analysis...")
             # Mock: 创建一个新角色文件
             role_file = os.path.join(self.roles_path, "Crystallized_Sentinel_V4.md")
             with open(role_file, 'w') as f:
                 f.write("# Crystallized Role\\nGenerated by V4 Engine\\n")
             print(f"Crystallized role written to {role_file}")
     """,

         # === 文件 6: 材料增强器 ===
         "nucleus/Z-Spore/dna/materials/semantic_augmenter.py": """import json
     import os

     def main():
         output_file = "nucleus/Z-Spore/dna/materials/materials_semantic_registry.json"
         print(f"Simulating generation of {output_file}")
         # Mock: 写入一个空的注册表
         os.makedirs(os.path.dirname(output_file), exist_ok=True)
         with open(output_file, 'w') as f:
             json.dump({"SKILL": {}, "IDENTITY": {}}, f)
         print("Done.")

     if __name__ == "__main__":
         main()
     """,

         # === 文件 7: 工作流引擎 V4 ===
         "nucleus/Z-Microkernel/organs/workflow_engine_v4.py": """import logging
     from semantic_matcher import SemanticMatcher
     from bayesian_updater import BayesianUpdater
     from crystallization_engine import CrystallizationEngine

     logging.basicConfig(level=logging.INFO)
     logger = logging.getLogger(__name__)

     class WorkflowEngineV4:
         def __init__(self):
             self.matcher = SemanticMatcher()
             self.updater = BayesianUpdater()
             self.engine = CrystallizationEngine()
             logger.info("WorkflowEngine V4 initialized")

         def execute_workflow(self, wf_def):
             logger.info(f"Executing workflow: {wf_def.get('id')}")
             for node in wf_def.get('nodes', []):
                 need = node.get('semantic_need_id')
                 result = self.matcher.match_role_for_need(need)
                 self.updater.record_performance(result.role_id, [], 0.9)
             logger.info("Workflow Completed.")

     # 测试入口
     if __name__ == "__main__":
         engine = WorkflowEngineV4()
         wf = {"id": "test_v4", "nodes": [{"semantic_need_id": "needs.arch.audit"}]}
         engine.execute_workflow(wf)
     """
     }

     def install():
         print("=" * 60)
         print("🚀 开始安装 B-OS WorkflowEngine V4...")
         print(f"📂 目标目录: {ROOT_DIR}")
         print("=" * 60)

         count = 0
         for file_path, content in PROJECT_FILES.items():
             # 拼接完整路径
             full_path = os.path.join(ROOT_DIR, file_path)

             # 确保目录存在
             dir_path = os.path.dirname(full_path)
             if not os.path.exists(dir_path):
                 print(f"📁 创建目录: {dir_path}")
                 os.makedirs(dir_path)

             # 写入文件
             try:
                 with open(full_path, 'w', encoding='utf-8') as f:
                     f.write(content)
                 print(f"✅ 已生成: {file_path}")
                 count += 1
             except Exception as e:
                 print(f"❌ 失败: {file_path} - {e}")

         print("=" * 60)
         print(f"🎉 安装完成！共生成 {count} 个文件。")
         print("=" * 60)
         print("下一步：运行测试")
         print("  python nucleus/Z-Microkernel/organs/workflow_engine_v4.py")

     if __name__ == "__main__":
         install()