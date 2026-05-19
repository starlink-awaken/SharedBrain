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
# Hot Reload Telomere Scorer ≡ Module
# 内涵 ≝ {Hot, Reload, Telomere, Scorer}
# 外延 ≝ {e | e ∈ Scripts ∧ implements(e, HotReloadTelomereScorer)}
# 功能 ⊢ {Hot_Reload, Reload_Telomere, Telomere_Init}
# =============================================================================

import importlib.util
import sys
from pathlib import Path

if __package__ in {None, ""}:
    _bootstrap_path = Path(__file__).with_name("bootstrap.py")
    _bootstrap_spec = importlib.util.spec_from_file_location("scripts_bootstrap", _bootstrap_path)
    assert _bootstrap_spec is not None
    assert _bootstrap_spec.loader is not None
    _bootstrap_module = importlib.util.module_from_spec(_bootstrap_spec)
    _bootstrap_spec.loader.exec_module(_bootstrap_module)
    ensure_project_root_on_sys_path = _bootstrap_module.ensure_project_root_on_sys_path
else:
    from .bootstrap import ensure_project_root_on_sys_path


def main():
    ensure_project_root_on_sys_path()
    from organs.D_Extension.organs.tool.tool_registry import (
        ParameterSchema,
        ToolSchema,
        get_default_registry,
    )

    print("🔥 Hot-reloading evolved tool 'telomere_scorer.py'...")

    tool_path = Path("organs/D_Execution/organs/plugins/dynamic/telomere_scorer.py")
    if not tool_path.exists():
        print(f"Error: {tool_path} not found.")
        sys.exit(1)

    # 1. Dynamically load the tool module
    spec = importlib.util.spec_from_file_location("telomere_scorer", tool_path)
    if spec is None or spec.loader is None:
        print("Error: Could not load spec for tool.")
        sys.exit(1)

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    # 2. Define schema for LLM tool-calling
    schema = ToolSchema(
        name="telomere_health_scorer",
        description="Calculates a longevity score based on telomere length and biological aging biomarkers.",
        parameters=[
            ParameterSchema(name="telomere_length", type="number", description="Current telomere length in kilobases (kb)."),
            ParameterSchema(name="epigenetic_age", type="number", description="Computed biological age from epigenetic clocks."),
            ParameterSchema(name="chronological_age", type="number", description="Actual age in years.")
        ]
    )

    # 3. Register in the global default registry
    registry = get_default_registry()
    registry.register(schema, module.execute_tool)

    # 4. Verify registration
    if "telomere_health_scorer" in registry._tools:
        print("✅ Success: 'telomere_health_scorer' hot-reloaded and verified in registry.")
    else:
        print("❌ Failure: Tool registration failed.")
        sys.exit(1)

if __name__ == "__main__":
    main()
