import os
import json
import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any

# 🎯 Path Resolution for SharedBrain
def resolve_root() -> Path:
    current = Path(__file__).resolve()
    for parent in current.parents:
        if (parent / "00-origin").exists() and (parent / "08-infrastructure").exists():
            return parent
    return current.parents[3]

ROOT_DIR = resolve_root()
CORE_PATH = ROOT_DIR / "08-infrastructure/02-systems/core"
if str(CORE_PATH) not in sys.path:
    sys.path.insert(0, str(CORE_PATH))

try:
    from system_loader import SystemLoader
    ModelRouter = SystemLoader.load(
        candidates=["cortex.hybrid.router", "router"],
        symbol="ModelRouter",
        required=False
    )
except ImportError:
    ModelRouter = None

KNOWLEDGE_DIR = ROOT_DIR / "07-memory/05-knowledge"
OUTPUT_DIR = KNOWLEDGE_DIR / "distilled"

class KnowledgeDistillerV2:
    """
    KnowledgeDistillerV2: Aggregates granular knowledge fragments into Whitepapers.
    """

    def __init__(self):
        self.router = ModelRouter() if ModelRouter else None
        os.makedirs(OUTPUT_DIR, exist_ok=True)

    def run(self):
        print(f"🧠 [Distiller V2] Aggregating knowledge fragments from {KNOWLEDGE_DIR}...")
        
        # Group by directory (topic)
        topics = {}
        for root, dirs, files in os.walk(KNOWLEDGE_DIR):
            root_path = Path(root)
            if root_path == OUTPUT_DIR or "archive" in root_path.parts:
                continue
                
            topic = root_path.name
            if topic == "05-knowledge":
                topic = "general"
                
            md_files = [f for f in files if f.endswith(".md") and f != "INDEX.md"]
            if md_files:
                if topic not in topics:
                    topics[topic] = []
                for f in md_files:
                    topics[topic].append(root_path / f)

        for topic, files in topics.items():
            if len(files) < 2:
                continue
            self._distill_topic(topic, files)

    def _distill_topic(self, topic: str, files: List[Path]):
        print(f"📝 Distilling topic: {topic} ({len(files)} files)...")
        
        combined_content = ""
        for f in sorted(files):
            try:
                content = f.read_text(encoding="utf-8")
                # Remove frontmatter if present
                if content.startswith("---"):
                    parts = content.split("---", 2)
                    if len(parts) >= 3:
                        content = parts[2]
                
                combined_content += f"\n\n## Source: {f.name}\n{content.strip()}"
            except Exception as e:
                print(f"⚠️ Error reading {f}: {e}")

        if not combined_content:
            return

        if not self.router:
            print(f"⚠️ ModelRouter not available. Merging fragments for {topic} manually.")
            synthesis = f"# SharedBrain System Whitepaper: {topic.title()}\n\n"
            synthesis += "Automated merge of knowledge fragments.\n\n"
            synthesis += combined_content
        else:
            prompt = f"""You are the SharedBrain Knowledge Architect.
Synthesize the following collection of granular knowledge fragments into a single, cohesive 'System Whitepaper' for the topic: '{topic}'.
Ensure the output is well-structured, removes redundancies, and highlights core architectural or conceptual insights.

Knowledge Fragments:
{combined_content[:15000]} 

Output in Markdown format with a professional tone. Include standard frontmatter (Type: Knowledge, Layer: L4)."""
            
            try:
                print(f"🚦 Routing {topic} to LLM...")
                synthesis = self.router.route(prompt, layer="L3")
            except Exception as e:
                print(f"❌ LLM Routing failed for {topic}: {e}")
                synthesis = f"# Distillation Error\n\nFailed to call LLM: {e}\n\n{combined_content}"

        timestamp_str = datetime.now().strftime('%Y%m%d')
        filename = f"system-whitepaper-{topic.lower()}-{timestamp_str}.md"
        output_path = OUTPUT_DIR / filename
        
        if not synthesis.startswith("---"):
            synthesis = f"""---
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: 07-memory/05-knowledge/INDEX.md
Created: '{datetime.now().strftime('%Y-%m-%d')}'
Layer: L4
Constraint: RECOMMENDED
Type: Knowledge
---

{synthesis}"""

        output_path.write_text(synthesis, encoding="utf-8")
        print(f"✅ Whitepaper saved to: {output_path}")

if __name__ == "__main__":
    KnowledgeDistillerV2().run()
