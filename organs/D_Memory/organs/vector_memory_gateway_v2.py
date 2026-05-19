from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""


import hashlib
import hmac
import logging
import os
import time
from typing import Any

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:

    class BaseMembrane:  # type: ignore[no-redef]
        """Fallback stub when nucleus is not importable."""

        def __init__(self, metadata_path: str = "unknown", **kwargs: object) -> None:
            pass

        def validate_internal_state(self) -> bool:
            return True


"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: "[!!] AUTO_ADDED_METADATA"
Summary: 'Vector Memory Gateway with pluggable backends'
Tags:
- vector-memory
- semantic-search
- multi-backend
Authority: organs/D-Memory/AGENTS.md
---
"""

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Vector Memory Gateway ≡ Module
# 内涵 ≝ {Vector, Memory, Gateway, Backend}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, VectorMemoryGatewayV2)}
# 功能 ⊢ {Vector_Memory, Memory_Gateway, Backend_Abstraction, Auto_Fallback}
# =============================================================================


"""
D-Memory: Holographic Vector Memory Gateway (Backend-Agnostic)

Upgraded to support multiple vector storage backends with automatic fallback:
- LanceDB: High-performance semantic search (optional, requires dependencies)
- NumPy: Zero-dependency deterministic hash search (default, always available)

This eliminates LanceDB as a hard dependency while preserving functionality.
"""
_log = logging.getLogger(__name__)

# Import backend factory for automatic backend selection
from organs.D_Memory.organs.vector_backends.factory import create_vector_backend, get_backend_info

logger = logging.getLogger("bos.memory.vector_gateway")


class VectorMemoryGatewayV2(BaseMembrane):
    """Vector memory gateway with pluggable backends."""

    def __init__(self, backend_preference: str | None = None) -> None:
        """
        Initialize the vector memory gateway.

        Args:
            backend_preference: Force specific backend ("lancedb", "numpy", or "auto")
                             If None, reads from BOS_VECTOR_BACKEND env var
        """
        super().__init__(metadata_path="organs/D-Memory/organs/vector_memory_gateway_v2.py")
        self.secret_key = os.environ.get("BOS_MEMORY_SECRET", "dev_secret_key_123").encode()

        # Determine base directory
        from pathlib import Path

        bos_root = os.environ.get("BOS_ROOT")
        if not bos_root:
            bos_root = str(Path(__file__).parent.parent.parent.parent.resolve())

        # Use a directory within the workspace for data
        self.base_dir = os.path.join(bos_root, "organs", "D-Memory", "data", "vector_memories_v2")

        try:
            os.makedirs(self.base_dir, exist_ok=True)
        except OSError as e:
            logger.error(f"Failed to create vector memory directory at {self.base_dir}: {e}")

        self.active_tokens = {}
        self.backends: dict[str, Any] = {}

        # Log backend availability
        backend_info = get_backend_info()
        logger.info(f"📊 Vector Backend Info: {backend_info}")

        # Set default backend preference
        self.backend_preference = backend_preference or os.environ.get("BOS_VECTOR_BACKEND", "auto")

    def _get_backend(self, role: str) -> object:
        """
        Get or create backend for the specified role.

        Args:
            role: Role name for table isolation

        Returns:
            VectorStoreBackend instance
        """
        if role not in self.backends:
            db_path = os.path.join(self.base_dir, role.lower().replace(" ", "_").replace("-", "_"))
            self.backends[role] = create_vector_backend(
                dimension=384,
                db_path=db_path,
                role=role,
                backend_preference=self.backend_preference,
            )
            logger.info(f"✅ Created {self.backends[role].__class__.__name__} backend for role '{role}'")

        return self.backends[role]

    def _generate_token(self, worker_id: str, role: str) -> str:
        """Generate an access token."""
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
        """
        Issue a cryptographic access pass for vector memory operations.

        Args:
            worker_id: Identifier for the worker
            role: Role name for memory isolation

        Returns:
            Tuple of (uri, token)
        """
        token = self._generate_token(worker_id, role)
        uri = f"bos://memory/vss/{role.lower().replace(' ', '_').replace('-', '_')}"

        # Ensure backend exists for this role
        self._get_backend(role)

        logger.info(f"🔑 [D-Memory-VSS] Issued vector cryptographic pass for {worker_id} (Role: {role})")
        return uri, token

    def _verify_token(self, token: str, uri: str) -> dict:
        """Verify an access token."""
        if token not in self.active_tokens:
            raise PermissionError("Invalid or forged memory token.")

        session = self.active_tokens[token]
        if time.time() > session["expiry"]:
            del self.active_tokens[token]
            raise PermissionError("Memory token expired.")

        expected_uri = f"bos://memory/vss/{session['role'].lower().replace(' ', '_').replace('-', '_')}"
        if not uri.startswith(expected_uri):
            raise PermissionError("Token does not grant access to this memory URI.")

        return session

    def write_memory(self, uri: str, token: str, content: str) -> str:
        """
        Write a memory to vector storage.

        Args:
            uri: Memory URI
            token: Access token
            content: Content to store

        Returns:
            Memory entry ID
        """
        session = self._verify_token(token, uri)
        backend = self._get_backend(session["role"])

        # Generate embedding using backend's text_to_vector
        import uuid

        mem_id = uuid.uuid4().hex[:8]
        vector = backend.text_to_vector(content)

        backend.add(entry_id=mem_id, vector=vector, content=content, metadata={})

        return mem_id

    def search_memory(self, uri: str, token: str, query: str, limit: int = 3) -> list[dict]:
        """
        Search for similar memories using vector similarity.

        Args:
            uri: Memory URI
            token: Access token
            query: Search query text
            limit: Maximum number of results

        Returns:
            List of search results
        """
        session = self._verify_token(token, uri)
        backend = self._get_backend(session["role"])

        # Generate query embedding
        query_vector = backend.text_to_vector(query)

        # Search using backend
        results = backend.search(query_vector=query_vector, limit=limit)

        # Format results to match original API
        formatted = []
        for r in results:
            formatted.append(
                {
                    "id": r.entry_id,
                    "content": r.content,
                    "similarity": r.similarity,
                    "distance": r.distance,
                }
            )
        return formatted

    def get_backend_health(self, role: str = "default") -> dict:
        """
        Get health status of a backend.

        Args:
            role: Role name to check

        Returns:
            Health status dictionary
        """
        try:
            backend = self._get_backend(role)
            return backend.health_check()
        except Exception as e:  # noqa: BLE001
            return {
                "status": "unhealthy",
                "error": str(e),
                "backend": "unknown",
            }

    def validate_internal_state(self) -> bool:
        """Return True if the vector gateway is operational."""
        return True


# Global singleton (for backward compatibility)
global_vector_gateway_v2 = VectorMemoryGatewayV2()
