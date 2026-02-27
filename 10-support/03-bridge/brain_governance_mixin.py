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

    # ------------------------------------------------------------------
    # PDD Engine (RFC-020)
    # ------------------------------------------------------------------

    def _pdd_db(self):
        """Return an open sqlite3 connection to HIVE_CORE.db."""
        import sqlite3
        return sqlite3.connect(str(ROOT_DIR / "HIVE_CORE.db"))

    def pdd_status(self, filter_mode: str = "active") -> str:
        """Show RFC / Task / Retro dashboard from HIVE_CORE.db."""
        from datetime import datetime
        try:
            con = self._pdd_db()
            cur = con.cursor()

            # Status counts
            counts = dict(cur.execute(
                "SELECT status, COUNT(*) FROM rfcs GROUP BY status"
            ).fetchall())
            total = sum(counts.values())

            now_str = datetime.now().strftime("%Y-%m-%d")
            out = f"\nPDD Status — {now_str}\n"
            out += "══════════════════════════════════════════\n"
            summary_parts = []
            for st in ["DRAFT", "REVIEW", "ACTIVE", "IMPLEMENTED", "CLOSED", "PLANNED", "BLOCKED", "SUPERSEDED"]:
                n = counts.get(st, 0)
                if n:
                    summary_parts.append(f"{n} {st}")
            out += f"RFC Summary ({total} total): {', '.join(summary_parts)}\n\n"

            # RFC table
            if filter_mode == "all":
                where = ""
            elif filter_mode == "draft":
                where = "WHERE status IN ('DRAFT','WIP','REVIEW')"
            else:  # active (default) = non-closed, non-superseded
                where = "WHERE status NOT IN ('IMPLEMENTED','CLOSED','SUPERSEDED','PLANNED')"

            rows = cur.execute(
                f"SELECT id, status, title, file_path FROM rfcs {where} ORDER BY id"
            ).fetchall()

            if rows:
                out += f"{'RFC ID':<12} {'Status':<14} {'Title'}\n"
                out += f"{'─'*12} {'─'*14} {'─'*35}\n"
                for rfc_id, status, title, fp in rows:
                    title_short = title[:40] + "…" if len(title) > 40 else title
                    fp_short = f"  → {fp}" if fp else ""
                    out += f"{rfc_id:<12} {status:<14} {title_short}{fp_short}\n"
            else:
                out += "(no RFCs match filter)\n"

            # Task summary
            task_counts = dict(cur.execute(
                "SELECT status, COUNT(*) FROM tasks GROUP BY status"
            ).fetchall())
            if task_counts:
                out += f"\nTASKS: "
                out += "  ".join(f"{task_counts.get(s, 0)} {s}" for s in ["pending","in_progress","done","blocked"])
                out += "\n"

            con.close()
            return out
        except Exception as e:
            return f"❌ pdd-status failed: {e}"

    def pdd_propose(self, title: str, rfc_type: str = "RFC", layer: str = "L4") -> str:
        """Create a new RFC: allocate ID, generate MD file, register in DB."""
        import re
        from datetime import datetime

        if not title:
            return "Usage: brain propose <title> [--type RFC|Protocol] [--layer L0-L4]"

        try:
            con = self._pdd_db()
            cur = con.cursor()

            # Find max numeric RFC ID
            ids = [row[0] for row in cur.execute(
                "SELECT id FROM rfcs WHERE id REGEXP '^RFC-[0-9]+$' OR id GLOB 'RFC-[0-9][0-9][0-9]'"
            ).fetchall()]
        except Exception:
            ids = []
        
        try:
            con2 = self._pdd_db()
            cur2 = con2.cursor()
            con2.create_function("REGEXP", 2, lambda pattern, string: bool(__import__('re').match(pattern, string or "")))
            rows = cur2.execute("SELECT id FROM rfcs").fetchall()
            nums = []
            for (rid,) in rows:
                m = re.match(r'^RFC-(\d+)$', rid)
                if m:
                    nums.append(int(m.group(1)))
            next_num = max(nums) + 1 if nums else 20
            new_id = f"RFC-{next_num:03d}"

            now = datetime.now().isoformat()
            slug = re.sub(r'[^a-z0-9]+', '-', title.lower()).strip('-')[:40]
            rel_path = f"04-governance/01-rfc/drafts/{new_id}-{slug}.md"
            abs_path = ROOT_DIR / rel_path

            # Create MD from template
            template_path = ROOT_DIR / "04-governance/01-rfc/RFC-TEMPLATE.md"
            if template_path.exists():
                content = template_path.read_text(encoding="utf-8")
                content = content.replace("RFC-XXX", new_id).replace("[Proposal Title]", title)
            else:
                content = f"---\nType: {rfc_type}\nStatus: DRAFT\nVersion: 0.1.0\nOwner: '@Prime'\nAuthority: 04-governance/INDEX.md\nCreated: {now[:10]}\nUpdated: {now[:10]}\nLayer: {layer}\nMaturity: 0\n---\n\n# {new_id}: {title}\n\n## 1. Summary\n\n## 2. Motivation\n\n## 3. Design\n\n## 4. Implementation\n\n## 5. Success Criteria\n"

            abs_path.parent.mkdir(parents=True, exist_ok=True)
            abs_path.write_text(content, encoding="utf-8")

            cur2.execute("""
                INSERT OR IGNORE INTO rfcs (id, title, status, type, owner, layer, created_at, updated_at, file_path)
                VALUES (?, ?, 'DRAFT', ?, '@Prime', ?, ?, ?, ?)
            """, (new_id, title, rfc_type, layer, now, now, rel_path))
            con2.commit()
            con2.close()
            return f"✅ {new_id} created: {rel_path}\n   Registered in HIVE_CORE.db (status: DRAFT)"
        except Exception as e:
            return f"❌ propose failed: {e}"

    def pdd_close(self, rfc_id: str) -> str:
        """Close an RFC: verify all tasks done, update DB, create retro stub."""
        from datetime import datetime
        from pathlib import Path

        if not rfc_id:
            return "Usage: brain close <rfc-id>"
        rfc_id = rfc_id.upper()

        try:
            con = self._pdd_db()
            cur = con.cursor()
            row = cur.execute("SELECT id, title, status FROM rfcs WHERE id=?", (rfc_id,)).fetchone()
            if not row:
                return f"❌ RFC not found in DB: {rfc_id}. Use 'brain propose' to register first."

            _, title, current_status = row
            if current_status == "CLOSED":
                return f"⚠️  {rfc_id} is already CLOSED."

            # Check pending tasks
            pending = cur.execute(
                "SELECT id, title FROM tasks WHERE rfc_id=? AND status NOT IN ('done','blocked')",
                (rfc_id,)
            ).fetchall()
            if pending:
                lines = "\n".join(f"  - {t[0]}: {t[1]}" for t in pending)
                return f"❌ Cannot close {rfc_id}: {len(pending)} task(s) not done:\n{lines}"

            now = datetime.now().isoformat()
            cur.execute("UPDATE rfcs SET status='CLOSED', updated_at=? WHERE id=?", (now, rfc_id))

            # Create retro stub
            date_str = now[:10].replace("-", "")
            retro_id = f"RETRO-{rfc_id}"
            retro_rel = f"09-output/01-reports/retro-{rfc_id}-{date_str}.md"
            retro_abs = ROOT_DIR / retro_rel
            retro_content = f"---\nType: Retro\nStatus: DRAFT\nVersion: 1.0.0\nOwner: '@Prime'\nAuthority: 09-output/INDEX.md\nCreated: {now[:10]}\nUpdated: {now[:10]}\nLayer: L4\nMaturity: 0\n---\n\n# Retro: {rfc_id} — {title}\n\n## What Worked\n\n## What Didn't\n\n## Lessons Learned\n\n## Follow-up Actions\n"
            retro_abs.parent.mkdir(parents=True, exist_ok=True)
            retro_abs.write_text(retro_content, encoding="utf-8")

            cur.execute("""
                INSERT OR IGNORE INTO retros (id, rfc_id, created_at, file_path)
                VALUES (?, ?, ?, ?)
            """, (retro_id, rfc_id, now, retro_rel))
            con.commit()
            con.close()
            return (f"✅ {rfc_id} CLOSED\n"
                    f"   Retro created: {retro_rel}\n"
                    f"   Fill in lessons and commit.")
        except Exception as e:
            return f"❌ close failed: {e}"
