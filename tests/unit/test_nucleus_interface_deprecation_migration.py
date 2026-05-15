from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Copilot"
Layer: tests/unit
Summary: Regression coverage for external imports migrated off nucleus.interfaces.
Authority: tests/unit/AGENTS.md
---
"""

import sys
import warnings


def test_verify_eu_preallocation_main_avoids_nucleus_interfaces_deprecation_warning() -> None:
    sys.modules.pop("nucleus.interfaces.synapse", None)
    sys.modules.pop("nucleus.interfaces", None)

    import scripts.verify_eu_preallocation as mod

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", DeprecationWarning)
        mod.main()

    messages = [
        str(warning.message)
        for warning in caught
        if issubclass(warning.category, DeprecationWarning)
    ]
    assert all("nucleus.interfaces is deprecated" not in message for message in messages), messages
