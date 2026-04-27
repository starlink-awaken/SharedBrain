import sys
import os
import importlib.util
from pathlib import Path

# Add project root to sys.path
sys.path.append(str(Path(__file__).parent.parent))

from organs.D_Extension.organs.tool.tool_registry import ToolSchema, ParameterSchema, get_default_registry

def main():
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
