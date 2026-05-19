from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Search Service ≡ Service
# 内涵 ≝ {Search, Service}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, SearchService)}
# 功能 ⊢ {Search_Service, Init_Search, Validate_Service}
# =============================================================================

# ---
# domain: D-Memory
# layer: organ
# status: active
# ---
"""
SharedBrain 搜索服务

提供混合检索能力：BM25关键词 + 向量语义检索
"""


import json
from pathlib import Path

from nucleus.Z_Spore.interfaces.memory_sovereignty import MemorySovereigntyContext

try:
    import chromadb
    from chromadb.config import Settings
except ImportError:  # pragma: no cover - optional dependency for vector paths only
    chromadb = None
    Settings = None


class SearchService:
    """混合搜索服务"""

    def __init__(
        self,
        knowledge_dir: str = "knowledge",
        vector_db_path: str = "docs/docs/knowledge/_meta/vectors"
    ) -> None:
        self.knowledge_dir = Path(knowledge_dir)
        self.meta_dir = self.knowledge_dir / "_meta"

        self.client = None
        self.collection = None
        if chromadb is not None and Settings is not None:
            # 初始化ChromaDB
            self.client = chromadb.PersistentClient(
                path=vector_db_path,
                settings=Settings(anonymized_telemetry=False)
            )

            # 获取或创建collection
            self.collection = self.client.get_or_create_collection(
                name="sharedbrain",
                metadata={"description": "SharedBrain knowledge base"}
            )

    def add_document(self, doc_id: str, content: str, metadata: dict[str, object]) -> None:
        """添加文档到向量库"""
        if self.collection is None:
            raise RuntimeError("chromadb dependency is required for add_document")

        # 这里需要调用嵌入模型，暂时用占位符
        # 实际实现需要集成 sentence-transformers
        embedding = self._get_embedding(content)

        self.collection.add(
            ids=[doc_id],
            embeddings=[embedding],
            documents=[content],
            metadatas=[metadata]
        )

    def search(
        self,
        query: str,
        top_k: int = 5,
        search_type: str = "hybrid",
        context: MemorySovereigntyContext | None = None,
    ) -> list[dict]:
        """
        搜索知识库

        Args:
            query: 搜索查询
            top_k: 返回结果数量
            search_type: "vector", "bm25", "hybrid"

        Returns:
            搜索结果列表
        """
        if search_type == "vector":
            results = self._vector_search(query, top_k)
        elif search_type == "bm25":
            results = self._bm25_search(query, top_k)
        else:  # hybrid
            results = self._hybrid_search(query, top_k)

        if context is None:
            return results

        results = [result for result in results if self._is_result_visible(result, context)]
        context_payload = context.to_dict()
        return [{**result, "sovereignty_context": context_payload} for result in results]

    def _vector_search(self, query: str, top_k: int) -> list[dict]:
        """向量语义检索"""
        if self.collection is None:
            raise RuntimeError("chromadb dependency is required for vector search")

        query_embedding = self._get_embedding(query)

        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k
        )

        return self._format_results(results)

    def _bm25_search(self, query: str, top_k: int) -> list[dict]:
        """BM25关键词检索（简化版）"""
        # 实际实现需要完整的BM25算法
        # 这里用简单的关键词匹配作为占位符
        query_terms = query.lower().split()

        index = self._load_index()
        scores = {}

        for filepath, meta in index.items():
            content = meta.get("content", "")
            score = sum(1 for term in query_terms if term in content.lower())
            if score > 0:
                scores[filepath] = score

        # 排序并返回top_k
        sorted_results = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        return [{"path": p, "score": s} for p, s in sorted_results[:top_k]]

    def _hybrid_search(self, query: str, top_k: int) -> list[dict]:
        """混合检索：融合向量检索和BM25"""
        # 获取两种检索结果
        vector_results = self._vector_search(query, top_k * 2)
        bm25_results = self._bm25_search(query, top_k * 2)

        # 融合打分
        combined_scores = {}

        # 向量结果权重 0.6
        for i, result in enumerate(vector_results):
            score = (top_k * 2 - i) / (top_k * 2) * 0.6
            path = result.get("path", "")
            combined_scores[path] = combined_scores.get(path, 0) + score

        # BM25结果权重 0.4
        for result in bm25_results:
            path = result["path"]
            score = result.get("score", 0) * 0.4
            combined_scores[path] = combined_scores.get(path, 0) + score

        # 排序返回
        sorted_results = sorted(combined_scores.items(), key=lambda x: x[1], reverse=True)
        return [{"path": p, "score": s} for p, s in sorted_results[:top_k]]

    def _get_embedding(self, text: str) -> list[float]:
        """获取文本嵌入（占位符）"""
        # 实际实现需要调用 sentence-transformers
        # 这里返回一个固定向量作为占位符
        return [0.0] * 384

    def _load_index(self) -> dict:
        """加载索引"""
        index_path = self.meta_dir / "index.json"
        if index_path.exists():
            with open(index_path, encoding="utf-8") as f:
                return json.load(f)
        return {}

    def _format_results(self, chroma_results: dict) -> list[dict]:
        """格式化ChromaDB结果"""
        formatted = []

        for i, doc_id in enumerate(chroma_results["ids"][0]):
            formatted.append({
                "id": doc_id,
                "content": chroma_results["documents"][0][i],
                "metadata": chroma_results["metadatas"][0][i],
                "distance": chroma_results["distances"][0][i] if "distances" in chroma_results else 0
            })

        return formatted

    def _is_result_visible(
        self,
        result: dict,
        context: MemorySovereigntyContext,
    ) -> bool:
        """Return whether the result is visible inside the supplied sovereignty context."""
        metadata = result.get("metadata", {}) if isinstance(result.get("metadata"), dict) else {}
        owner_id = str(
            metadata.get("owner_id", result.get("owner_id", ""))
        )
        governance_scope = str(
            metadata.get("governance_scope", result.get("governance_scope", ""))
        )
        if governance_scope:
            return context.can_access(owner_id=owner_id, governance_scope=governance_scope)

        path = str(result.get("path", ""))
        if path:
            for scope in context.visible_scopes():
                if scope and (path.startswith(f"{scope}/") or f"/{scope}/" in path):
                    return True
            return owner_id == context.owner_id if owner_id else True

        return context.can_access(owner_id=owner_id, governance_scope=governance_scope)
