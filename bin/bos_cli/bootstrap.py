from __future__ import annotations

"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: L0
Summary: Shared import bootstrap helpers for BOS CLI modules.
Authority: bin/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Bootstrap ≡ Module
# 内涵 ≝ {Bootstrap}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Bootstrap)}
# 功能 ⊢ {Init_Bootstrap, Execute_Bootstrap, Validate_Bootstrap}
# =============================================================================



from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def ensure_project_root_on_sys_path() -> Path:
    """Return the project root so callers can resolve paths relative to it.

    .. deprecated::
        This function previously injected the project root into ``sys.path``
        so that ``bin/*.py`` scripts could use package imports (``from nucleus
        import ...``) without an editable install.  That behaviour is now
        removed because ``sys.path`` manipulation is unsafe and fragile.

        Install the project in development mode instead::

            pip install -e /path/to/SharedBrain

        After that, ``nucleus``, ``organs``, ``bin``, and ``config`` are
        importable from anywhere without manual path hacks.
    """
    return PROJECT_ROOT
