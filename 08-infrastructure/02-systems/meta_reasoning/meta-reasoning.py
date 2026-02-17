"""
Meta-Reasoning Engine: The Self-Optimization Core.
Location: 08-infrastructure/02-systems/meta_reasoning/meta_reasoning.py
Description: Analyzes system performance and proposes improvements to Playbooks and Prompts.
"""

import os
import yaml
from pathlib import Path
from typing import List, Dict, Any


class MetaReasoningEngine:
    def __init__(self, root_dir: str):
        self.root_dir = Path(root_dir)
        self.feedback_dir = self.root_dir / "07-memory/01-feedback"
        self.sops_dir = self.root_dir / "04-governance/04-sops"
        self.proposals_dir = self.root_dir / "09-output/03-drafts/optimizations"
        self._ensure_dirs()

    def _ensure_dirs(self):
        if not self.proposals_dir.exists():
            self.proposals_dir.mkdir(parents=True, exist_ok=True)

    def analyze_and_optimize(self):
        """Main loop: Analyze feedback -> Generate proposals."""
        print("[MetaReasoning] Analyzing feedback for optimization opportunities...")

        # 1. Gather Metrics (Simulated)
        failures = self._scan_failures()
        print(f"[MetaReasoning] Found {len(failures)} failure patterns.")

        # 2. Generate Proposals
        if failures:
            self._generate_proposal(failures)
        else:
            print("[MetaReasoning] System operating within nominal parameters.")

    def _scan_failures(self) -> List[Dict]:
        """Scan feedback files for error patterns."""
        failures = []
        if not self.feedback_dir.exists():
            return []

        for file in self.feedback_dir.glob("*.md"):
            try:
                with open(file, "r") as f:
                    content = f.read()
                    if "Error" in content or "FAILED" in content:
                        failures.append(
                            {
                                "source": file.name,
                                "type": "ExecutionError",
                                "context": content[:200],  # Snippet
                            }
                        )
            except Exception:
                continue
        return failures

    def _generate_proposal(self, failures: List[Dict]):
        """Generate an optimization proposal."""
        proposal_id = f"OPT-{len(os.listdir(self.proposals_dir)) + 1}"
        filename = f"{proposal_id}.md"
        filepath = self.proposals_dir / filename

        content = f"""---
Type: Proposal
Status: DRAFT
Target: NeuroFlow
Generated: {os.path.basename(__file__)}
---

# Optimization Proposal {proposal_id}

## 1. Problem Analysis
Detected {len(failures)} execution errors in recent feedback.
Common patterns:
"""
        for f in failures[:5]:
            content += f"- **{f['source']}**: {f['type']}\n"

        content += """
## 2. Proposed Changes
- **Refine Playbook**: Add error handling steps to `refactor-flow.yaml`.
- **Update Prompts**: Clarify instructions for 'Analyst' agent.

## 3. Expected Impact
- Reduce error rate by 20%.
"""

        with open(filepath, "w") as f:
            f.write(content)

        print(f"[MetaReasoning] Generated proposal: {filepath}")


if __name__ == "__main__":
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
    engine = MetaReasoningEngine(root)
    engine.analyze_and_optimize()
