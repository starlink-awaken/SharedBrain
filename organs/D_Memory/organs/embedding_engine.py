from __future__ import annotations

import logging
import os

import numpy as np

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError as exc:
    raise RuntimeError(
        "EmbeddingEngine requires BaseMembrane; refusing to degrade silently "
        "to an in-module stub."
    ) from exc


"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for embedding_engine.py'
Tags:
- auto-metadata
Authority: organs/D-Memory/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Embedding Engine ≡ Engine
# 内涵 ≝ {Embedding, Engine}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, EmbeddingEngine)}
# 功能 ⊢ {Embedding_Engine, Init_Embedding, Validate_Engine}
# =============================================================================


_log = logging.getLogger(__name__)


class EmbeddingEngine(BaseMembrane):
    _instance = None
    _model = None

    def __new__(cls) -> EmbeddingEngine:
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def _load_model(self) -> None:
        if self._model is None:
            try:
                from sentence_transformers import SentenceTransformer

                # Use a small, fast model by default
                model_name = os.environ.get("BOS_EMBEDDING_MODEL", "all-MiniLM-L6-v2")
                _log.info("🧠 [EmbeddingEngine] Loading model {model_name}...")
                self._model = SentenceTransformer(model_name)
            except ImportError:
                _log.info(
                    "⚠️ [EmbeddingEngine] sentence-transformers not installed. Embeddings disabled."
                )
                self._model = "DISABLED"

    def get_embedding(self, text: str) -> np.ndarray | None:
        self._load_model()
        if self._model == "DISABLED" or not text:
            return None

        # sentence-transformers returns a numpy array
        embedding = self._model.encode(text)
        return embedding
