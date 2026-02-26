"""
brain_governance_mixin.py
Governance operations: check, audit, immune, heal, sudo, evolve.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
_BRIDGE_DIR = Path(__file__).parent.resolve()
ROOT_DIR    = _BRIDGE_DIR.parent.parent.resolve()


class BrainGovernanceMixin:
    """Governance operations: check, audit, immune, heal, sudo, evolve."""

    # ------------------------------------------------------------------
    # check
    # ------------------------------------------------------------------
    def check(self) -> str:
        # Phase 3 (RFC-governance-unification-20260226): unified governance check
        # governance-check.py (hyphen) checks are now merged into governance_check.py
        return self._run_script("governance_check.py")

    # ------------------------------------------------------------------
    # audit
    # ------------------------------------------------------------------
    def audit(self) -> str:
        return self._run_script("consistency_audit.py")

    # ------------------------------------------------------------------
    # immune
    # ------------------------------------------------------------------
    def immune(self) -> str:
        return self._run_script("antibody.py")

    # ------------------------------------------------------------------
    # heal
    # ------------------------------------------------------------------
    def heal(self, event_id: str) -> str:
        """Manually trigger S3 rollback for an event."""
        if hasattr(self, 'guardian') and self.guardian:
            success = self.guardian.restore(event_id)
            return "✅ Healing complete (FileSystemGuardian)." if success else "❌ Healing failed."

        if not self.governor:
            return "Error: Governor (ILS) not initialized."

        success = self.governor.rollback(event_id)
        return "✅ Healing complete." if success else "❌ Healing failed."

    # ------------------------------------------------------------------
    # sudo
    # ------------------------------------------------------------------
    def sudo(self, layer: str = "L2", duration: int = 300) -> str:
        """Attempt to temporarily elevate privilege (Adrenaline Mechanism)."""
        if not self.governor:
            return "Error: Governor (ILS) not initialized."

        actor = os.environ.get("SHAREDBRAIN_USER_ROLE", "@Unknown")
        try:
            success, msg = self.governor.grant_elevation(actor, layer, duration)
            return f"⚡ [ADRENALINE]: {msg}"
        except Exception as e:
            return f"❌ Elevation failed: {e}"

    # ------------------------------------------------------------------
    # evolve
    # ------------------------------------------------------------------
    def evolve(self, script_path: str = None) -> str:
        """
        Execute the 9-Step Evolution Loop (SOP-032).
        """
        if script_path:
            return self._run_script("lpp.py", [script_path])

        output = "🧬 [SharedBrain Evolution Cycle - Ω.3.0]\n"
        output += "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"

        # Step 1-2: Detection
        output += "🔍 [Step 1-2] Detecting Deviations against L-3 ARCHE...\n"
        try:
            tools_dir = str(ROOT_DIR / "10-support/02-tools")
            if tools_dir not in sys.path:
                sys.path.append(tools_dir)

            from back_propagation_assistant import analyze_patterns
            analyze_patterns()
            output += "   - Neural reflection triggered successfully.\n"
        except Exception as e:
            output += f"   - Reflection failed: {e}\n"

        # Step 4-5: Verification
        output += "🛡️ [Step 4-5] Running System Integrity Audit...\n"
        audit_results = self._run_script("consistency_audit.py")
        output += f"   - Audit Status: {'PASS' if 'No layer violations' in audit_results else 'FAIL'}\n"

        # Step 8: Refinement
        output += "✨ [Step 8] Refining Axioms via Back-propagation...\n"
        engine_path = str(ROOT_DIR / "08-infrastructure/02-systems/governance/evolution-engine.py")
        promotion_results = self._run_script(engine_path)
        output += f"   - GENE Promotion: {promotion_results.strip()}\n"

        output += "\n✅ Evolution Cycle Complete. System Coherence Re-aligned.\n"
        return output
