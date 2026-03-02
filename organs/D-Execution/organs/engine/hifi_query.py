"""
---
Type: Engine
Status: ACTIVE
Version: 1.0.0
Owner: '@Gemini-CLI'
Authority: Z-Spore/dna/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
Constraint: "[!!] HIFI_QUERY_ACTIVE"
Summary: 'Hifi 图谱查询器：为 Worker 提供无需读取源码即可理解系统结构与逻辑的接口。'
---
"""
import json
import os
from pathlib import Path
from typing import Dict, List, Any, Optional

class HifiQuery:
    def __init__(self, hifi_path: str = "support/docs/full_system.hifi.json"):
        self.root = Path(os.environ.get("BOS_ROOT", os.getcwd()))
        self.hifi_path = self.root / hifi_path
        self.graph = self._load_graph()

    def _load_graph(self) -> Dict:
        if not self.hifi_path.exists(): return {}
        with open(self.hifi_path, 'r') as f:
            return json.load(f)

    def get_node_info(self, node_id: str) -> Optional[Dict]:
        """获取节点的符号信息与摘要"""
        return self.graph.get("nodes", {}).get(node_id)

    def find_dependencies(self, node_id: str) -> List[str]:
        """查找指定节点的所有下游依赖"""
        deps = []
        for edge in self.graph.get("edges", []):
            if edge["from"] == node_id and edge["type"] == "DEPENDS_ON":
                deps.append(edge["to"])
        return deps

    def search_by_summary(self, keyword: str) -> List[str]:
        """根据摘要关键词搜索节点"""
        results = []
        for nid, node in self.graph.get("nodes", {}).items():
            if keyword.lower() in node.get("summary", "").lower():
                results.append(nid)
        return results

if __name__ == "__main__":
    # 事后反思：我是否降低了认知负担？是的，通过结构化查询代替了文件全量读取。
    query = HifiQuery()
    results = query.search_by_summary("Audit")
    print(f"🔍 [Hifi] 匹配到 'Audit' 的节点: {results}")
