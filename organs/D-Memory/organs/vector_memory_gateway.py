"""
---
Type: Module
Status: ACTIVE
Layer: L3
---
"""
from __future__ import annotations

import hashlib
import hmac
import logging
import os
import time
import uuid

try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except ImportError:
    try:
        from nucleus.Z_Microkernel.gateways.base_membrane import (
            BaseMembrane,  # type: ignore[no-redef]
        )
    except ImportError:
        class BaseMembrane:  # type: ignore[no-redef]
            """Fallback stub when nucleus is not importable."""
            def __init__(self, metadata_path: str = "unknown", **kwargs) -> None:
                pass
            def validate_internal_state(self) -> bool:
                return True

"""
---
Type: Organ
Status: ACTIVE
Version: 0.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: "[!!] AUTO_ADDED_METADATA"
Summary: 'Auto-added metadata for organs/D-Memory/organs/vector_memory_gateway.py'
Tags:
- auto-metadata
Authority: organs/D-Memory/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Vector Memory Gateway ≡ Module
# 内涵 ≝ {Vector, Memory, Gateway}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, VectorMemoryGateway)}
# 功能 ⊢ {Vector_Memory, Memory_Gateway, Gateway_Init}
# =============================================================================


"""
D-Memory: Holographic Vector Memory Gateway
Upgrades the cryptographic gateway to use LanceDB for semantic RAG retrieval,
powered by a lightweight local sentence-transformer.
"""
_log = logging.getLogger(__name__)

try:
    import lancedb
    from sentence_transformers import SentenceTransformer
except ImportError:
    lancedb = None
    SentenceTransformer = None

logger = logging.getLogger("bos.memory.vector_gateway")


class VectorMemoryGateway(BaseMembrane):
    def __init__(self):
        super().__init__(metadata_path="organs/D-Memory/organs/vector_memory_gateway.py")
        self.secret_key = os.environ.get("BOS_MEMORY_SECRET", "dev_secret_key_123").encode()

        # Use BOS_ROOT environment variable if available, otherwise assume we are in organs/D-Memory/organs
        from pathlib import Path

        bos_root = os.environ.get("BOS_ROOT")
        if not bos_root:
            # Fallback: resolve from current file location
            # current: organs/D-Memory/organs/vector_memory_gateway.py
            # root: ../../../
            bos_root = str(Path(__file__).parent.parent.parent.parent.resolve())

        # Use a directory within the workspace for data, avoiding permission issues with ~/.bos-mcp
        self.base_dir = os.path.join(bos_root, "organs", "D-Memory", "data", "vector_memories")

        try:
            os.makedirs(self.base_dir, exist_ok=True)
        except OSError as e:
            logger.error(f"Failed to create vector memory directory at {self.base_dir}: {e}")

        self.active_tokens = {}

        # Lazy load the embedding model to save memory until actually needed
        self._model = None
        self._db_cache = {}

    def _get_model(self):
        if self._model is None:
            if SentenceTransformer is None:
                raise RuntimeError("sentence-transformers not installed.")
            logger.info("🧠 Loading lightweight local embedding model (all-MiniLM-L6-v2)...")
            self._model = SentenceTransformer("all-MiniLM-L6-v2")
        return self._model

    def _get_table(self, role: str):
        if lancedb is None:
            raise RuntimeError("lancedb not installed.")

        safe_role = role.lower().replace(" ", "_").replace("-", "_")

        if safe_role not in self._db_cache:
            db_path = os.path.join(self.base_dir, safe_role)
            db = lancedb.connect(db_path)

            # Define schema if table doesn't exist
            # [Evolution V4] Fixed DeprecationWarning: use list_tables()
            if "memories" not in db.list_tables():
                import pyarrow as pa

                # The model all-MiniLM-L6-v2 produces 384-dimensional vectors
                schema = pa.schema(
                    [
                        pa.field("id", pa.string()),
                        pa.field("vector", pa.list_(pa.float32(), 384)),
                        pa.field("content", pa.string()),
                        pa.field("timestamp", pa.float64()),
                    ]
                )
                table = db.create_table("memories", schema=schema)
            else:
                table = db.open_table("memories")

            self._db_cache[safe_role] = table

        return self._db_cache[safe_role]

    def _ensure_index(self, table: Any) -> None:
        """根据数据规模自动应用/更新 IVF-PQ 索引 (PB-5)."""
        count = table.count_rows()
        # 阈值设定为 1000 条记录
        if count >= 1000:
            try:
                # 检查是否已有索引
                # LanceDB 目前不直接暴露简单的 check_index，我们尝试创建，已有则跳过或覆盖
                # 为 384 维向量优化：num_partitions=256, num_sub_vectors=96 (384/4)
                logger.info(f"⚡ [D-Memory-VSS] Optimizing index for {count} records...")
                table.create_index(
                    metric="L2",
                    num_partitions=256,
                    num_sub_vectors=96,
                    replace=True
                )
                logger.info("✅ [D-Memory-VSS] IVF-PQ index created/updated.")
            except Exception as e:  # noqa: BLE001 - Index creation failures should be logged but not crash the gateway
                logger.warning(f"Failed to create index: {e}")

    def _generate_token(self, worker_id: str, role: str) -> str:
        payload = f"{worker_id}:{role}:{time.time()}"
        signature = hmac.new(self.secret_key, payload.encode(), hashlib.sha256).hexdigest()
        token = f"{payload}:{signature}"

        self.active_tokens[token] = {
            "worker_id": worker_id,
            "role": role,
            "expiry": time.time() + 3600,
        }
        return token

    def issue_access_pass(self, worker_id: str, role: str) -> tuple[str, str]:
        token = self._generate_token(worker_id, role)
        uri = f"bos://memory/vss/{role.lower().replace(' ', '_').replace('-', '_')}"

        # Ensure table exists
        self._get_table(role)

        logger.info(
            f"🔑 [D-Memory-VSS] Issued vector cryptographic pass for {worker_id} (Role: {role})"
        )
        return uri, token

    def _verify_token(self, token: str, uri: str) -> dict:
        if token not in self.active_tokens:
            raise PermissionError("Invalid or forged memory token.")

        session = self.active_tokens[token]
        if time.time() > session["expiry"]:
            del self.active_tokens[token]
            raise PermissionError("Memory token expired.")

        expected_uri = (
            f"bos://memory/vss/{session['role'].lower().replace(' ', '_').replace('-', '_')}"
        )
        if not uri.startswith(expected_uri):
            raise PermissionError("Token does not grant access to this memory URI.")

        return session

    def write_memory(self, uri: str, token: str, content: str) -> str:
        session = self._verify_token(token, uri)

        # Generate embedding vector
        model = self._get_model()
        vector = model.encode(content).tolist()

        mem_id = uuid.uuid4().hex[:8]
        table = self._get_table(session["role"])

        table.add([{"id": mem_id, "vector": vector, "content": content, "timestamp": time.time()}])

        # [Evolution V4] 自动应用/更新索引
        self._ensure_index(table)

        return mem_id

    def search_memory(self, uri: str, token: str, query: str, limit: int = 3) -> list[dict]:
        """Performs a semantic vector search against past memories."""
        session = self._verify_token(token, uri)

        model = self._get_model()
        query_vector = model.encode(query).tolist()

        table = self._get_table(session["role"])

        try:
            # Execute vector search
            results = table.search(query_vector).limit(limit).to_list()

            # Format results
            formatted = []
            for r in results:
                formatted.append(
                    {
                        "id": r["id"],
                        "content": r["content"],
                        "timestamp": r["timestamp"],
                        "distance": r.get("_distance", 0.0),
                    }
                )
            return formatted
        except (TypeError, ValueError, AttributeError, RuntimeError) as e:
            logger.error(f"Search failed: {e}")
            return []

    def validate_internal_state(self) -> bool:
        """Return True if the vector gateway is operational."""
        return True


# Global singleton
global_vector_gateway = VectorMemoryGateway()
