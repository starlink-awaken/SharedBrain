
import os
import sys
from pathlib import Path

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Add nucleus/organs to sys.path for legacy imports
sys.path.insert(0, str(PROJECT_ROOT / "nucleus/Z-Microkernel/organs"))
sys.path.insert(0, str(PROJECT_ROOT / "nucleus/Z-Spore/init"))

# Add specific domain organ paths if needed (legacy tests rely on this)
# But ideally tests should use absolute imports: `from organs.D_Execution.organs...`
# For now, let's add them to be safe
for domain in ["D-Economy", "D-Execution", "D-Genesis", "D-Immunity", "D-Memory", "D-Excretion"]:
    sys.path.insert(0, str(PROJECT_ROOT / "organs" / domain / "organs"))

print(f"Added {PROJECT_ROOT} to sys.path")
