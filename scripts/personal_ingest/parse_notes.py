# ---
# domain: scripts
# layer: tool
# status: compatibility
# ---
"""Compatibility facade for :mod:`workflows.personal_ingest.parse_notes`."""
from __future__ import annotations

from pathlib import Path

if __name__ == "__main__":
    import runpy

    runpy.run_path(
        str(Path(__file__).resolve().parents[2] / "workflows/personal_ingest/parse_notes.py"),
        run_name="__main__",
    )
else:
    from workflows.personal_ingest.parse_notes import parse_file, parse_markdown, to_jsonld

    __all__ = ["parse_file", "parse_markdown", "to_jsonld"]
