import json
import logging
import os

import numpy as np

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:  # pragma: no cover
    try:
        from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
    except ImportError:
        from base_membrane import BaseMembrane


"""
---
Type: Infrastructure
Status: ACTIVE
Version: 0.0.0
Owner: '@Sisyphus'
Layer: L0-L2
Constraint: "[!!] AUTO_ADDED_METADATA"
Summary: 'Auto-added metadata for nucleus/Z-Microkernel/organs/semantic_index.py'
Tags:
- auto-metadata
Authority: organs/D-Execution/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Semantic Index ≡ Module
# 内涵 ≝ {Semantic, Index}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, SemanticIndex)}
# 功能 ⊢ {Semantic_Index, Init_Semantic, Validate_Index}
# =============================================================================


_log = logging.getLogger(__name__)

class SemanticIndex(BaseMembrane):
    def __init__(self, registry_path=None):
        super().__init__(metadata_path="organs/D-Execution/organs/semantic_index.py")
        self.registry_path = registry_path
        self.registry = {}
        if registry_path and os.path.exists(registry_path):
            with open(registry_path) as f:
                self.registry = json.load(f)
            _log.info("SemanticIndex loaded: {len(self.registry)} types")

    def add_material(self, mat_type, mat_id, embedding):
        if mat_type not in self.registry:
            self.registry[mat_type] = {}
        self.registry[mat_type][mat_id] = {"embedding": embedding}

    def search(self, query_embedding, top_k=10):
        # 简单的余弦相似度实现
        results = []
        for _mat_type, materials in self.registry.items():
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
