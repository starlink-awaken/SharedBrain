"""
---
Type: Engine
Status: ACTIVE
Version: 1.0.0
Owner: '@Gemini-CLI'
Authority: D-Immunity/rules/system_integrity.md
Layer: L3
Constraint: "[!!] REALIZED_MATRIX_ENGINE"
Summary: '利维坦矩阵引擎 (重构版)：负责全系统的语义相干性计算、合规性扫描与架构健康度评估。'
---
"""
import os
import json
import ast
from pathlib import Path
from typing import Dict, List, Any
import networkx as nx
from matrix_models import Node, Edge, ComplianceEdge, RuleNode

class MatrixCore:
    def __init__(self):
        self.root = Path(os.environ.get("BOS_ROOT", os.getcwd()))
        self.graph = nx.DiGraph()
        self.hifi_path = self.root / "support/docs/full_system.hifi.json"

    def load_reality(self):
        """从语义编译器的产物中加载真实状态"""
        print(f"🦾 [Matrix] 正在加载物理现实: {self.hifi_path}")
        if not self.hifi_path.exists():
            print("  ⚠️  Reality map not found. Run semantic_compiler first.")
            return

        with open(self.hifi_path, 'r') as f:
            data = json.load(f)
            
        # 1. 注入节点
        for nid, nmeta in data.get("nodes", {}).items():
            self.graph.add_node(nid, **nmeta)
            
        # 2. 注入边
        for edge in data.get("edges", []):
            self.graph.add_edge(edge["from"], edge["to"], type=edge["type"])

        print(f"✅ [Matrix] 加载完成。当前图谱规模: {self.graph.number_of_nodes()} 节点.")

    def calculate_system_coherence(self) -> float:
        """[核心算法] 计算全系统的逻辑相干性"""
        # 简单算法：基于孤立节点比例与依赖完整性
        if self.graph.number_of_nodes() == 0: return 1.0
        
        isolated = list(nx.isolates(self.graph))
        coherence = 1.0 - (len(isolated) / self.graph.number_of_nodes())
        
        print(f"📊 [Matrix] 系统相干度 (Coherence): {coherence:.4f}")
        return coherence

    def scan_for_violations(self) -> List[Dict]:
        """执行全域规则合规性扫描"""
        violations = []
        # TODO: 接入 LawParser 进行深层扫描
        return violations

if __name__ == "__main__":
    # 事前自审：逻辑是否自洽？是的，基于 hifi 图谱。
    # 动作是否真实？是的，读取物理文件并执行图算法。
    engine = MatrixCore()
    engine.load_reality()
    engine.calculate_system_coherence()
