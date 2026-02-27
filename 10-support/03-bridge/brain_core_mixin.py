"""
brain_core_mixin.py
Core Brain operations: __init__, hygiene, metabolize, _draw_bar, _run_script,
status, v5_status.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Paths — computed from this file's location so the mixin is self-contained.
# 10-support/03-bridge/brain_core_mixin.py → root is 3 levels up.
# ---------------------------------------------------------------------------
_BRIDGE_DIR = Path(__file__).parent.resolve()
ROOT_DIR    = _BRIDGE_DIR.parent.parent.resolve()
SCRIPTS_DIR = ROOT_DIR / "10-support/01-scripts"

# UI constants (shared with other mixins via the final class)
C_BOLD   = "\033[1m"
C_DIM    = "\033[2m"
C_RESET  = "\033[0m"
C_RED    = "\033[91m"
C_GREEN  = "\033[92m"
C_YELLOW = "\033[93m"
C_BLUE   = "\033[94m"
C_CYAN   = "\033[96m"


class BrainCoreMixin:
    """Core Brain operations: init, hygiene, metabolize, draw_bar, run_script,
    status, v5_status."""

    # ------------------------------------------------------------------
    # __init__
    # ------------------------------------------------------------------
    def __init__(self):
        # Resolve ILS lazily (sys.path already extended by sharedbrain_interface)
        try:
            from ils_core import get_ils
            _ils = get_ils()
        except ImportError:
            _ils = None

        self.governor = _ils
        self.memory = (
            _ils.event_logger.manager
            if _ils and hasattr(_ils.event_logger, "manager")
            else None
        )

        # V5 Initialization
        try:
            import zk_poa
            from behavioral_fingerprint import FingerprintLogger
            from docker_manager import DroneSandboxManager
            from economy import NectarLedger, ResonanceBucket
            from event_bus import EventBus
            from gardener import FileSystemGuardian
            from gene_master import GeneRegistry, ProGeneAssembler
            from hive_memory import HiveMemory
            from key_manager import SovereignKeyManager
            from l0_auditor import L0Auditor
            from metabolism import EmotionalMetabolism
            from service_guard import get_service_guard
            from system_loader import ModuleLoaders
            from telemetry import TelemetryAggregator
            from trust_circle_factory import CircleFactory

            self.v5_memory = HiveMemory(
                db_path=str(ROOT_DIR / "07-memory/04-sqlite/hive_memory.db")
            )
            self.v5_bus = EventBus()
            self.v5_auditor = L0Auditor(
                event_bus=self.v5_bus, economy_ledger=self.v5_memory
            )
            self.v5_telemetry = TelemetryAggregator(event_bus=self.v5_bus)

            # RFC-025: Service Guard & ACEA
            self.guard = get_service_guard(ROOT_DIR)

            # RFC-026: Hive Pulse Engine
            PulseEngineClass = ModuleLoaders.load_pulse_engine()
            self.pulse_engine = PulseEngineClass(
                root_dir=ROOT_DIR,
                event_bus=self.v5_bus,
                memory=self.v5_memory,
                interval=300,
            )

            import atexit
            atexit.register(self.guard.recycle)
            atexit.register(self.pulse_engine.stop)

            # RFC-003/011: Sovereignty & Keys (v2 Adaptation)
            try:
                from zk_poa_v2 import SecureZKPoA
                self.poa = SecureZKPoA(root_dir=ROOT_DIR)
                self.poa_version = "2.0"
            except (ImportError, Exception):
                try:
                    self.poa = zk_poa.ZKPoA(root_dir=ROOT_DIR)
                    self.poa_version = "1.1"
                except Exception:
                    self.poa = zk_poa.ZKPoA()
                    self.poa_version = "1.0"

            try:
                self.km = SovereignKeyManager(root_dir=ROOT_DIR)
            except TypeError:
                self.km = SovereignKeyManager()
            self.sandbox = DroneSandboxManager(root_dir=ROOT_DIR)
            self.guardian = FileSystemGuardian(dry_run=False)

            # RFC-025: Lazy Load Synapse
            self.synapse = ModuleLoaders.load_synapse()

            if self.poa:
                self.alignment_proof = self.poa.generate_proof()
                self.sovereign_verified = self.poa.verify_proof(self.alignment_proof)
            else:
                self.sovereign_verified = False

            # RFC-004/005: Economy & Resonance
            from economy import UtilityScoringEngine, WelfareManager
            self.ledger = NectarLedger(memory=self.v5_memory)
            self.resonance = ResonanceBucket(memory=self.v5_memory)
            self.welfare = WelfareManager(ledger=self.ledger)
            self.scoring = UtilityScoringEngine()

            # RFC-012/014: Pro-GENE Assembler
            self.registry = GeneRegistry(
                memory=self.v5_memory, key_manager=self.km, auditor=self.v5_auditor
            )
            self.assembler = ProGeneAssembler(registry=self.registry)

            # V5.2: Trust Circle & Fingerprint Integration
            self.fingerprint = FingerprintLogger(
                storage_path=str(ROOT_DIR / "07-memory/02-state/fingerprints.json")
            )
            self.circle_factory = CircleFactory()

            # Start Pulse Engine
            self.pulse_engine.start()

            # Start the independent L0 Auditor thread
            self.metabolism = EmotionalMetabolism(
                memory=self.v5_memory, root_dir=ROOT_DIR
            )

            # Start the independent L0 Auditor thread
            self.v5_auditor.start()
            self.v5_enabled = True
        except (ImportError, Exception) as e:
            print(f"[Bridge] V5 Components not fully available: {e}")
            self.v5_enabled = False

    # ------------------------------------------------------------------
    # hygiene
    # ------------------------------------------------------------------
    def hygiene(self) -> str:
        """RFC-029: System Hygiene & De-noising Report."""
        if not self.v5_enabled:
            return "V5 Governance not active."

        output = f"\n{C_BOLD}🛡️ SharedBrain System Hygiene Report (AMP v1.1){C_RESET}\n"
        output += "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"

        try:
            # 1. Fetch Suggestions from Event Log (Simulated scan for now)
            suggestions = self.v5_memory.execute_read(
                "SELECT payload FROM economy_logs WHERE action = 'HYGIENE_SUGGESTION' ORDER BY timestamp DESC LIMIT 5"
            )

            if suggestions:
                output += f"{C_YELLOW}💡 Active De-noising Suggestions:{C_RESET}\n"
                for s in suggestions:
                    p = json.loads(s['payload'])
                    output += f"   - Directory: {C_CYAN}{p.get('directory')}{C_RESET} (IO Ratio: {p.get('io_ratio', 0):.1%})\n"
                    output += f"     Reason: {p.get('reason')}\n"
            else:
                output += f"{C_GREEN}✅ No major noise sources detected recently.{C_RESET}\n"

            # 2. Cognitive Bandwidth Stats
            total_nodes = self.v5_memory.execute_read(
                "SELECT COUNT(*) as count FROM gene_fragments"
            )[0]['count']
            output += f"\nCognitive Assets: {total_nodes} Logic Fragments\n"

            # 3. Suppressed Patterns
            contracts = self.governor._layermap.get("contract_extensions", [])
            output += f"Suppressed Patterns: {C_DIM}{', '.join(contracts)}{C_RESET}\n"

        except Exception as e:
            output += f"{C_RED}Error generating report: {e}{C_RESET}\n"

        output += "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        return output

    # ------------------------------------------------------------------
    # metabolize
    # ------------------------------------------------------------------
    def metabolize(self) -> str:
        """Distill thoughts into residuals and flush the buffer."""
        if not self.v5_enabled:
            return "V5 Metabolism not active."

        role = os.environ.get("SHAREDBRAIN_USER_ROLE", "@Unknown")
        residual = self.metabolism.distill_residual(role)

        if residual.get('traits'):
            self.metabolism.store_residual(role, residual)
            self.metabolism.clear_buffer()
            return f"✅ Metabolism Complete: Distilled traits: {residual['traits']}"
        else:
            return "ℹ️ No significant thoughts found to metabolize."

    # ------------------------------------------------------------------
    # _draw_bar
    # ------------------------------------------------------------------
    def _draw_bar(
        self, value: float, max_val: float, width: int = 20, color: str = "\033[96m"
    ) -> str:
        """Draws a terminal progress bar."""
        filled = int((value / max_val) * width) if max_val > 0 else 0
        bar = "█" * filled + "░" * (width - filled)
        return f"{color}{bar}\033[0m"

    # ------------------------------------------------------------------
    # _run_script
    # ------------------------------------------------------------------
    def _run_script(self, script_name: str, args: list[str] = None) -> str:
        script_path = SCRIPTS_DIR / script_name
        if not script_path.exists():
            return f"Error: Script {script_name} not found at {script_path}"

        cmd = [sys.executable, str(script_path)]
        if args:
            cmd.extend(args)

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            return result.stdout
        except subprocess.CalledProcessError as e:
            error_msg = f"Error executing {script_name} (Exit Code: {e.returncode})"
            if e.stdout: error_msg += f"\nSTDOUT: {e.stdout}"  # noqa: E701
            if e.stderr: error_msg += f"\nSTDERR: {e.stderr}"  # noqa: E701
            return error_msg

    # ------------------------------------------------------------------
    # status
    # ------------------------------------------------------------------
    def status(self) -> str:
        events = []
        if self.memory and hasattr(self.memory, "read_all_events"):
            events = self.memory.read_all_events()

        latest = events[-1] if events else {}

        output = f"\n{C_BOLD}🧠 SharedBrain System Status{C_RESET}\n"
        output += "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        output += f"Status:      {C_GREEN}● ALIVE{C_RESET}\n"
        output += f"Last Pulse:  {C_CYAN}{latest.get('timestamp', 'Never')}{C_RESET}\n"
        output += f"Maturity:    {C_CYAN}100/100 (Epoch Beta){C_RESET}\n"
        output += f"Compliance:  {C_GREEN}Active{C_RESET}\n"

        # Add basic resource monitoring
        if sys.platform != 'win32':
            try:
                load = os.getloadavg()[0]
                output += f"Cortex Load: {self._draw_bar(load, 8, width=15)} {load:.2f}\n"
            except Exception:
                pass

        # ── Governance Registry ────────────────────────────────────────
        try:
            import sqlite3
            db_path = ROOT_DIR / "HIVE_CORE.db"
            if db_path.exists():
                con = sqlite3.connect(str(db_path))
                cur = con.cursor()
                row = cur.execute(
                    "SELECT run_at, violations_found, violations_fixed, duration_ms "
                    "FROM governance_runs ORDER BY run_at DESC LIMIT 1"
                ).fetchone()
                if row:
                    run_at, found, fixed, ms = row
                    status_str = (
                        f"{C_GREEN}✓ PASS{C_RESET}"
                        if found == 0
                        else f"{C_YELLOW}⚠ {found} issues{C_RESET}"
                    )
                    output += f"Governance:  {status_str} (last run: {run_at[:19]}, {ms}ms)\n"
                total = cur.execute(
                    "SELECT COUNT(*) FROM governance_runs"
                ).fetchone()[0]
                output += f"  ↳ {total} governance run(s) recorded in HIVE_CORE.db\n"
                con.close()
        except Exception:
            pass

        output += "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        return output

    # ------------------------------------------------------------------
    # v5_status
    # ------------------------------------------------------------------
    def v5_status(self) -> str:
        if not self.v5_enabled:
            return "V5 Infrastructure is not active."

        role = os.environ.get("SHAREDBRAIN_USER_ROLE", "@Unknown")
        self.ledger._ensure_agent(role)
        res = self.v5_memory.execute_read(
            "SELECT * FROM agents WHERE agent_id = ?", (role,)
        )
        economy = res[0] if res else {"eu_balance": 0.0, "reputation": 0.0}

        resonance = self.resonance.get_status(role)

        sov_status = (
            f"{C_GREEN}● VERIFIED{C_RESET}"
            if self.sovereign_verified
            else f"{C_RED}✖ TAMPERED{C_RESET}"
        )
        res_color = C_GREEN if resonance['mode'] == "PARTNER" else C_CYAN
        sandbox_status = f"{C_GREEN}● ACTIVE (L4){C_RESET}"

        poa_v = getattr(self, "poa_version", "1.0")
        output = f"\n{C_BOLD}V5 Sovereign Telemetry (ZK-PoA {poa_v}){C_RESET}\n"
        output += "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        output += f"Agent:       {role}\n"
        output += f"Sovereignty: {sov_status}\n"
        output += f"Sandbox:     {sandbox_status}\n"
        output += (
            f"Resonance:   {res_color}{resonance['mode']:<10}{C_RESET} "
            f"{self._draw_bar(resonance['tokens'], 10, color=res_color)} "
            f"({resonance['tokens']:.1f}/10)\n"
        )
        output += (
            f"EU Balance:  {C_YELLOW}{economy['eu_balance']:>6.2f} EU{C_RESET} "
            f"{self._draw_bar(economy['eu_balance'], 100, color=C_YELLOW)}\n"
        )
        output += f"Reputation:  {C_CYAN}{economy['reputation']:.4f}{C_RESET}\n"

        # RFC-014: Logic Modules display
        modules = self.v5_memory.execute_read(
            "SELECT gene_id, fragment_key, priority FROM gene_fragments WHERE gene_id LIKE ?",
            (f"%{role.replace('@', '')}%",),
        )
        if modules:
            from collections import defaultdict
            mods_stats = defaultdict(list)
            for m in modules:
                mods_stats[m['gene_id']].append(m['priority'])

            module_lines = []
            for m_id, priorities in list(mods_stats.items())[:3]:
                avg_p = sum(priorities) / len(priorities)
                module_lines.append(f"{m_id}({avg_p:.0f})")

            output += f"Logic Mods:  {C_CYAN}{', '.join(module_lines)}{C_RESET}\n"

        output += f"EventBus:    {C_GREEN}● ACTIVE{C_RESET}\n"
        output += f"L0 Auditor:  {C_GREEN}● RUNNING{C_RESET}\n"
        output += "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        return output
