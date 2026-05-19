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
# Test Symphony Suite ≡ Test
# 内涵 ≝ {Test, Symphony, Suite}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestSymphonySuite)}
# 功能 ⊢ {Test_Symphony, Symphony_Suite, Suite_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: test
# status: active
# ---

"""
Wrapper that exposes the internal Symphony Protocol test suite
through the main tests/ tree so pytest can discover and run them.

The symphony tests live at organs/D-Execution/organs/symphony/tests/
but are not collected because testpaths=["tests"].  Re-exporting
their test classes here gives full coverage for both the test files
themselves and the modules they exercise.
"""

from organs.D_Execution.organs.symphony.tests.test_agent_matcher import *  # noqa: F401,F403
from organs.D_Execution.organs.symphony.tests.test_models import *  # noqa: F401,F403
from organs.D_Execution.organs.symphony.tests.test_stage_manager import *  # noqa: F401,F403
from organs.D_Execution.organs.symphony.tests.test_state_machine import *  # noqa: F401,F403
from organs.D_Execution.organs.symphony.tests.test_trigger_engine import *  # noqa: F401,F403
