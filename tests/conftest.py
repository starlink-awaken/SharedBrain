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
# Conftest ≡ Test
# 内涵 ≝ {Conftest}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, Conftest)}
# 功能 ⊢ {Init_Conftest, Execute_Conftest, Validate_Conftest}
# =============================================================================

import os
import sys
from pathlib import Path

import pytest

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Add nucleus/organs to sys.path for legacy imports
sys.path.insert(0, str(PROJECT_ROOT / "nucleus/Z-Microkernel/organs"))
sys.path.insert(0, str(PROJECT_ROOT / "nucleus/Z-Spore/init"))
sys.path.insert(0, str(PROJECT_ROOT / "nucleus/Z-Spore/engine"))

# Add config/ to sys.path so plugins.examples.* can still be imported
sys.path.insert(0, str(PROJECT_ROOT / "config"))

# Add specific domain organ paths if needed (legacy tests rely on this)
# But ideally tests should use absolute imports: `from organs.D_Execution.organs...`
# For now, let's add them to be safe
for domain in ["D-Economy", "D-Execution", "D-Genesis", "D-Immunity", "D-Memory", "D-Excretion"]:
    sys.path.insert(0, str(PROJECT_ROOT / "organs" / domain / "organs"))


@pytest.fixture(autouse=True)
def _restore_bos_root_and_graph_singleton():
    """Restore BOS_ROOT env var, FactGraph singleton, and EmbeddingEngine singleton after every test.

    Many tests mutate os.environ["BOS_ROOT"], the module-level ``Graph``
    singleton in ``fact_graph.py``, and the ``EmbeddingEngine`` singleton's
    ``_model`` without restoring them in their tearDown, which poisons
    subsequent tests.  This fixture saves and restores all three automatically.
    """
    # Save original BOS_ROOT
    orig_bos_root = os.environ.get("BOS_ROOT")

    # Save original Graph.db_path if the module is already loaded
    graph_module = sys.modules.get("fact_graph")
    orig_graph_db = getattr(graph_module, "Graph", None)
    orig_graph_db_path = getattr(orig_graph_db, "db_path", None) if orig_graph_db is not None else None

    # Save original EmbeddingEngine._model if the module is already loaded
    emb_module = sys.modules.get("embedding_engine")
    emb_class = getattr(emb_module, "EmbeddingEngine", None) if emb_module is not None else None
    emb_instance = getattr(emb_class, "_instance", None) if emb_class is not None else None
    orig_emb_model = getattr(emb_instance, "_model", None) if emb_instance is not None else None

    yield

    # Restore BOS_ROOT
    if orig_bos_root is None:
        os.environ.pop("BOS_ROOT", None)
    else:
        os.environ["BOS_ROOT"] = orig_bos_root

    # Restore Graph.db_path if the singleton was loaded
    graph_module = sys.modules.get("fact_graph")
    if graph_module is not None:
        graph_obj = getattr(graph_module, "Graph", None)
        if graph_obj is not None and orig_graph_db_path is not None:
            graph_obj.db_path = orig_graph_db_path

    # Restore EmbeddingEngine._model if it was mutated
    emb_module = sys.modules.get("embedding_engine")
    if emb_module is not None:
        emb_cls = getattr(emb_module, "EmbeddingEngine", None)
        if emb_cls is not None:
            inst = getattr(emb_cls, "_instance", None)
            if inst is not None:
                inst._model = orig_emb_model

