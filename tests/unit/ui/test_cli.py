# ---
# domain: ui
# layer: unit test
# status: active
# ---
"""
Compatibility tests for the legacy root UI CLI wrapper.
"""

from __future__ import annotations

from organs.D_KnowledgeIntegration.ui import cli as knowledge_cli
from ui import cli as legacy_cli


def test_legacy_wrapper_reexports_canonical_main() -> None:
    assert legacy_cli.main is knowledge_cli.main
