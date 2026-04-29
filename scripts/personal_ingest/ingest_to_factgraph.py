# ---
# domain: scripts
# layer: tool
# status: compatibility
# ---
"""Compatibility facade for :mod:`workflows.personal_ingest.ingest_to_factgraph`."""
from __future__ import annotations

from pathlib import Path

if __name__ == "__main__":
    import runpy

    runpy.run_path(
        str(Path(__file__).resolve().parents[2] / "workflows/personal_ingest/ingest_to_factgraph.py"),
        run_name="__main__",
    )
else:
    from workflows.personal_ingest.ingest_to_factgraph import inject_jsonld

    __all__ = ["inject_jsonld"]
