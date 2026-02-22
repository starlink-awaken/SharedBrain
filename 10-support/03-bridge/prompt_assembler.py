import os
import time
from typing import List, Dict

class PromptAssembler:
    """
    Assembles prompts for the Cortex following the Cache-Aware guidelines:
    1. Static System Prompt (Constitution)
    2. Project SSOT / Capability Map
    3. Session Context / Recent History
    4. Current Task / <system-reminder>
    """
    
    def __init__(self, root_dir: str = "."):
        self.root_dir = root_dir
        self.soul_path = os.path.join(root_dir, "SOUL.md")
        # Fixed path after PARA refactor
        self.features_path = os.path.join(root_dir, "06-context/30-areas/capabilities/SYSTEM_FEATURES.md")

    def get_static_prefix(self) -> str:
        """Returns the stable part of the prompt to maximize KV-cache hits."""
        try:
            with open(self.soul_path, "r") as f:
                soul = f.read()
            
            with open(self.features_path, "r") as f:
                features = f.read()
        except FileNotFoundError as e:
            return f"Error loading prompt prefix: {e}"
            
        return f"# SYSTEM CONSTITUTION\n{soul}\n\n# SYSTEM CAPABILITIES\n{features}"

    def assemble(self, history: List[Dict], current_task: str) -> str:
        prefix = self.get_static_prefix()
        
        # Add dynamic reminder for time/date to keep prefix static
        date_str = time.strftime("%Y-%m-%d %H:%M:%S")
        reminder = f"<system-reminder>Current Time: {date_str}</system-reminder>"
        
        # Format history
        history_str = "\n".join([f"{m['role'].upper()}: {m['content']}" for m in history])
        
        return f"{prefix}\n\n# SESSION HISTORY\n{history_str}\n\n# CURRENT TASK\n{reminder}\n{current_task}"

if __name__ == "__main__":
    assembler = PromptAssembler()
    print("--- ASSEMBLED PROMPT (PREVIEW) ---")
    print(assembler.assemble([], "Implement Task 2.3"))
