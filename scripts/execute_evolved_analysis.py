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
# Execute Evolved Analysis ≡ Module
# 内涵 ≝ {Execute, Evolved, Analysis}
# 外延 ≝ {e | e ∈ Scripts ∧ implements(e, ExecuteEvolvedAnalysis)}
# 功能 ⊢ {Execute_Evolved, Evolved_Analysis, Analysis_Init}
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

    print("🔬 Executing Longevity Sentinel Analysis (Evolved Tool Loop)...")

    # 1. Hot-reload (Setup process state)
    tool_path = Path("organs/D_Execution/organs/plugins/dynamic/telomere_scorer.py")
    spec = importlib.util.spec_from_file_location("telomere_scorer", tool_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    schema = ToolSchema(
        name="telomere_health_scorer",
        description="Evolved longevity scoring tool.",
        parameters=[
            ParameterSchema(name="telomere_length", type="number", description="kb"),
            ParameterSchema(name="epigenetic_age", type="number", description="years"),
            ParameterSchema(name="chronological_age", type="number", description="years")
        ]
    )

    registry = get_default_registry()
    registry.register(schema, module.execute_tool)

    # 2. Execute Analysis on Research Sample
    # Sample: A heavy coffee drinker from the conflicted dataset
    patient_params = {
        "telomere_length": 6.8,      # Low (accelerated decay)
        "epigenetic_age": 55.0,      # Higher than chronological
        "chronological_age": 48.0
    }

    print(f"Sample Input: {patient_params}")

    result = registry.invoke("telomere_health_scorer", patient_params)

    if not result.is_error:
        print("\n✅ Evolved Analysis Successful!")
        print(f"Final Score: {result.content['score']}")
        print(f"Status: {result.content['biomarker_status']}")
        print(f"Age Delta: {result.content['age_delta']} years")
        print(f"Telomere Contribution: {result.content['telomere_contribution']}")
    else:
        print(f"❌ Analysis Failed: {result.error_message}")
        sys.exit(1)

if __name__ == "__main__":
    main()
