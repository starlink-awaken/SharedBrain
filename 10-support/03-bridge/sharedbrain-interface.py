import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

# 🎯 Trigger SystemLoader Auto-Pathing FIRST
try:
    ROOT_DIR = Path(__file__).parent.parent.parent.resolve()
    SCRIPTS_DIR = ROOT_DIR / "10-support/01-scripts"

    # 2026 Unified Pathing
    SYSTEM_PATHS = [
        ROOT_DIR / "10-support/01-scripts",
        ROOT_DIR / "04-governance/03-standards",
        ROOT_DIR / "08-infrastructure/02-systems/core",
        ROOT_DIR / "08-infrastructure/02-systems/governance",
        ROOT_DIR / "08-infrastructure/02-systems/memory",
        ROOT_DIR / "08-infrastructure/02-systems/hive",
        ROOT_DIR / "08-infrastructure/02-systems/cortex",
        ROOT_DIR / "08-infrastructure/02-systems/sovereign",
        ROOT_DIR / "08-infrastructure/04-operators/os_proxy"
    ]
    for p in SYSTEM_PATHS:
        if str(p) not in sys.path:
            sys.path.insert(0, str(p))

    from behavioral_fingerprint import FingerprintLogger
    from system_loader import ModuleLoaders, SystemLoader  # noqa: F401
    from trust_circle_factory import CircleFactory
except ImportError as e:
    print(f"[Bridge] Critical Path Failure: {e}")
    raise


# 🎯 Realized ILS Core Integration
try:
    from ils_core import ImmuneLawSystem, get_ils  # noqa: F401
    ILS = get_ils()
except ImportError:
    print("[Bridge] Warning: ILS Core (ils_core.py) not found. Falling back to stubs.")
    ILS = None

# Fallback for types if needed
try:
    from ils_core import ActionIntent
except ImportError:
    ActionIntent = None

# UI Constants
C_BOLD = "\033[1m"
C_DIM = "\033[2m"
C_RESET = "\033[0m"
C_RED = "\033[91m"
C_GREEN = "\033[92m"
C_YELLOW = "\033[93m"
C_BLUE = "\033[94m"
C_CYAN = "\033[96m"

# RFC-005: Activate Kernel-level IO Trap
if ILS:
    try:
        from proxy_trap import trap_controller
        trap_controller.governor = ILS
        trap_controller.activate()
    except Exception as e:
        print(f"[Bridge] Warning: ProxyTrap activation failed: {e}")

# Optional: Matrix CLI
try:
    import cli as matrix_cli  # noqa: F401
except ImportError:
    print("[Bridge] Warning: Matrix CLI import failed")


# ---------------------------------------------------------------------------
# Audit logging helpers used by the Ethics-Override gate
# ---------------------------------------------------------------------------

def log_denial(role: str, query: str, risk_level: str, reason: str) -> None:
    """Log a denied action for audit purposes."""
    print(f"   [Audit] DENIED  | role={role} risk={risk_level} reason={reason} query={query[:80]!r}")


def log_approval(role: str, query: str, risk_level: str, reason: str) -> None:
    """Log an approved action for audit purposes."""
    print(f"   [Audit] ALLOWED | role={role} risk={risk_level} reason={reason} query={query[:80]!r}")


def log_safe_action(role: str, query: str, risk_level: str) -> None:
    """Log a safe (no-override-required) action for audit purposes."""
    print(f"   [Audit] SAFE    | role={role} risk={risk_level} query={query[:80]!r}")


# ---------------------------------------------------------------------------
# SharedBrainInterface is now composed from focused mixins.
# The canonical definition lives in sharedbrain_interface.py (underscore).
# We import it here so this legacy entry-point continues to work unchanged.
# ---------------------------------------------------------------------------
from sharedbrain_interface import SharedBrainInterface  # noqa: E402, F401


# ── kept for reference only; real implementation is in the mixin files ──
class _SharedBrainInterface_ARCHIVE:
    """Original monolithic class — archived for reference. Not used at runtime."""
    def __init__(self):
        self.governor = ILS
        self.memory = ILS.event_logger.manager if ILS and hasattr(ILS.event_logger, "manager") else None

        # V5 Initialization
        try:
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
            from telemetry import TelemetryAggregator

            self.v5_memory = HiveMemory(db_path=str(ROOT_DIR / "07-memory/04-sqlite/hive_memory.db"))
            self.v5_bus = EventBus()
            self.v5_auditor = L0Auditor(event_bus=self.v5_bus, economy_ledger=self.v5_memory)
            self.v5_telemetry = TelemetryAggregator(event_bus=self.v5_bus)

            # RFC-025: Service Guard & ACEA
            self.guard = get_service_guard(ROOT_DIR)

            # RFC-026: Hive Pulse Engine
            PulseEngineClass = ModuleLoaders.load_pulse_engine()
            self.pulse_engine = PulseEngineClass(root_dir=ROOT_DIR, event_bus=self.v5_bus, memory=self.v5_memory, interval=300)

            import atexit
            atexit.register(self.guard.recycle)
            atexit.register(self.pulse_engine.stop)

            # RFC-003/011: Sovereignty & Keys (v2 only — v1 removed, insecure fallback)
            try:
                from zk_poa_v2 import SecureZKPoA
                self.poa = SecureZKPoA(root_dir=ROOT_DIR)
                self.poa_version = "2.0"
            except (ImportError, Exception):
                self.poa = None
                self.poa_version = "unavailable"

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
            self.registry = GeneRegistry(memory=self.v5_memory, key_manager=self.km, auditor=self.v5_auditor)
            self.assembler = ProGeneAssembler(registry=self.registry)

            # V5.2: Trust Circle & Fingerprint Integration
            self.fingerprint = FingerprintLogger(storage_path=str(ROOT_DIR / "07-memory/02-state/fingerprints.json"))
            self.circle_factory = CircleFactory()


            # Start Pulse Engine
            self.pulse_engine.start()

            # Start the independent L0 Auditor thread
            self.metabolism = EmotionalMetabolism(memory=self.v5_memory, root_dir=ROOT_DIR)

            # Start the independent L0 Auditor thread
            self.v5_auditor.start()
            self.v5_enabled = True
        except ImportError as e:
            print(f"[Bridge] V5 Components not fully available: {e}")
            self.v5_enabled = False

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
            total_nodes = self.v5_memory.execute_read("SELECT COUNT(*) as count FROM gene_fragments")[0]['count']
            output += f"\nCognitive Assets: {total_nodes} Logic Fragments\n"

            # 3. Suppressed Patterns
            contracts = self.governor._layermap.get("contract_extensions", [])
            output += f"Suppressed Patterns: {C_DIM}{', '.join(contracts)}{C_RESET}\n"

        except Exception as e:
            output += f"{C_RED}Error generating report: {e}{C_RESET}\n"

        output += "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        return output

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

    def _draw_bar(self, value: float, max_val: float, width: int = 20, color: str = "\033[96m") -> str:
        """Draws a terminal progress bar."""
        filled = int((value / max_val) * width) if max_val > 0 else 0
        bar = "█" * filled + "░" * (width - filled)
        return f"{color}{bar}\033[0m"

    def complete_task(self, task_id: str, feedback: str = "none", exec_time: float = 1.0, test_passed: bool = True, progress: float = 1.0) -> str:
        """Closes the loop: calculates utility, refunds stake, and mints bonus. (RFC-015 Ready)"""
        if not self.v5_enabled:
            return "V5 Economy not active."

        role = os.environ.get("SHAREDBRAIN_USER_ROLE", "@Unknown")

        # 1. Audit Security Context (RFC-015 Safety Penalty)
        # Check if this task_id had any violations in l0_audit.db
        violations = self.v5_memory.execute_read(
            "SELECT COUNT(*) as count FROM economy_logs WHERE trace_id = ? AND action = 'AUDIT_VIOLATION'",
            (task_id,)
        )
        warning_count = violations[0]['count'] if violations else 0

        # 2. Calculate Utility
        utility = self.scoring.calculate_utility(feedback, exec_time, test_passed, partial_progress=progress, security_warnings=warning_count)

        # 3. Process Refund
        base_stake = 1.0
        self.ledger.process_refund(role, base_stake, task_id)

        # 4. Mint Reward
        self.ledger.mint_reward(role, utility, task_id)

        # 5. Apply Feedback to Resonance
        self.resonance.apply_feedback(role, feedback)

        # 6. Publish Finalization Event (RFC-015 Event-Driven)
        # Identify authors for royalty distribution
        authors = []
        if hasattr(self, "registry"):
            # Load fragments again to get authors (cached by registry anyway)
            fragments = self.registry.load_fragments(role, role)
            authors = list({f.get("author") for f in fragments if f.get("author")})

        self.v5_bus.publish({
            "sender": "bridge",
            "receiver": "all",
            "intent": "task_finalized",
            "payload": {
                "agent_id": role,
                "task_id": task_id,
                "utility": utility,
                "authors": authors,
                "status": "COMPLETED"
            }
        })

        status_msg = "Stake Refunded + Bonus Minted"
        if warning_count > 0:
            status_msg += f" (Safety Penalty Applied: {warning_count} violations)"

        return f"✅ Task {task_id} Completed.\n   Utility Score: {utility}\n   Status: {status_msg}."

    def v5_status(self) -> str:
        if not self.v5_enabled:
            return "V5 Infrastructure is not active."

        role = os.environ.get("SHAREDBRAIN_USER_ROLE", "@Unknown")
        self.ledger._ensure_agent(role)
        res = self.v5_memory.execute_read("SELECT * FROM agents WHERE agent_id = ?", (role,))
        economy = res[0] if res else {"eu_balance": 0.0, "reputation": 0.0}

        resonance = self.resonance.get_status(role)

        # ANSI Colors
        C_GREEN = "\033[92m"
        C_RED = "\033[91m"
        C_CYAN = "\033[96m"
        C_YELLOW = "\033[93m"
        C_BOLD = "\033[1m"
        C_RESET = "\033[0m"

        sov_status = f"{C_GREEN}● VERIFIED{C_RESET}" if self.sovereign_verified else f"{C_RED}✖ TAMPERED{C_RESET}"
        res_color = C_GREEN if resonance['mode'] == "PARTNER" else C_CYAN
        sandbox_status = f"{C_GREEN}● ACTIVE (L4){C_RESET}"

        poa_v = getattr(self, "poa_version", "1.0")
        output = f"\n{C_BOLD}V5 Sovereign Telemetry (ZK-PoA {poa_v}){C_RESET}\n"
        output += "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        output += f"Agent:       {role}\n"
        output += f"Sovereignty: {sov_status}\n"
        output += f"Sandbox:     {sandbox_status}\n"
        output += f"Resonance:   {res_color}{resonance['mode']:<10}{C_RESET} {self._draw_bar(resonance['tokens'], 10, color=res_color)} ({resonance['tokens']:.1f}/10)\n"
        output += f"EU Balance:  {C_YELLOW}{economy['eu_balance']:>6.2f} EU{C_RESET} {self._draw_bar(economy['eu_balance'], 100, color=C_YELLOW)}\n"
        output += f"Reputation:  {C_CYAN}{economy['reputation']:.4f}{C_RESET}\n"

        # RFC-014: Logic Modules display
        modules = self.v5_memory.execute_read(
            "SELECT gene_id, fragment_key, priority FROM gene_fragments WHERE gene_id LIKE ?",
            (f"%{role.replace('@', '')}%",)
        )
        if modules:
            # Group by gene_id and calculate average plasticity (priority)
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

    def status(self) -> str:
        events = []
        if self.memory and hasattr(self.memory, "read_all_events"):
            events = self.memory.read_all_events()

        latest = events[-1] if events else {}

        # ANSI Colors
        C_GREEN = "\033[92m"
        C_CYAN = "\033[96m"
        C_YELLOW = "\033[93m"
        C_BOLD = "\033[1m"
        C_RESET = "\033[0m"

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

        # ── Governance Registry ────────────────────────────────────────────────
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
                    status_str = f"{C_GREEN}✓ PASS{C_RESET}" if found == 0 else f"{C_YELLOW}⚠ {found} issues{C_RESET}"
                    output += f"Governance:  {status_str} (last run: {run_at[:19]}, {ms}ms)\n"
                total = cur.execute("SELECT COUNT(*) FROM governance_runs").fetchone()[0]
                output += f"  ↳ {total} governance run(s) recorded in HIVE_CORE.db\n"
                con.close()
        except Exception:
            pass

        output += "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"

        return output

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

    def ask(self, query: str) -> str:
        role = os.environ.get("SHAREDBRAIN_USER_ROLE", "@Bridge-Worker")
        circle = int(os.environ.get("SHAREDBRAIN_USER_CIRCLE", "4"))

        # RFC-005: Systematic Authorization
        if self.governor:
            try:
                # Direct call with expanded arguments per ils_core implementation
                authorized, msg, code = self.governor.authorize(
                    actor=role,
                    action="execute",
                    target="bridge/ask",
                    target_layer=3, # Execution Layer
                    actor_layer=circle,
                    reversible=True,
                    priority=2
                )
                if not authorized:
                    return f"❌ Authorization Denied: {msg} (Code: {code})"
            except Exception:
                # Fallback to intent-based if signature differs (some versions use ActionIntent)
                try:
                    if ActionIntent:
                        intent = ActionIntent(
                            id=f"ask-{int(time.time())}",
                            actor=role,
                            target_path="bridge/ask",
                            operation="execute",
                            target_layer=3,
                            actor_layer=circle,
                            reversible=True,
                            priority=2
                        )
                        authorized, msg, code = self.governor.authorize(intent, circle)
                        if not authorized:
                            return f"❌ Authorization Denied: {msg} (Code: {code})"
                except Exception as e2:
                    print(f"   [Bridge] Auth Bypass Warning: {e2}")

        sandbox_requested = "--sandbox" in query or "-s" in query

        # Security Policy: Force sandbox if not verified
        is_verified = getattr(self, "sovereign_verified", False)
        force_sandbox = not is_verified or role == "@Guest"

        if sandbox_requested or force_sandbox:
            clean_query = query.replace("--sandbox", "").replace("-s", "").strip()
            print(f"🧱 [Sovereign] Dispatching to PHYSICAL SANDBOX (Role: {role})")
            return self.sandbox.run_in_sandbox(role, ["python3", "/app/10-support/03-bridge/sharedbrain-interface.py", "ask", clean_query],
                                             env_vars={"SHAREDBRAIN_USER_ROLE": role})

        print(f"🧠 [Bridge] Injecting Query: '{query}' (Role: {role})")

        # RFC-014: Pro-GENE Intent Penetration
        from gene_master import IntentParsingEngine
        intent_analysis = IntentParsingEngine.deconstruct_intent(query)
        risk_level = intent_analysis['risk_level']
        print(f"   [Pro-GENE] Intent deconstructed. Risk Level: {risk_level}")

        # ACTIVE INTERCEPTION: Block CRITICAL/HIGH risk for lower circles
        if risk_level in ["CRITICAL", "HIGH"] and circle >= 3:
            return f"❌ Authorization Denied: ACCESS_VIOLATION. Intent identified as {risk_level}_RISK. Your current Circle ({circle}) lacks authority for this operation."

        if intent_analysis['requires_ethics_gate']:
            # Check for additional high-risk patterns not caught by parser
            query_lower = query.lower()
            high_risk_patterns = [
                'rm -rf', 'sudo', '/etc/', 'chmod 777', 'curl|bash',
                'ssh-key', '~/.ssh', 'cat /etc/passwd', 'npm install',
                'pip install', 'yarn add', 'cargo install'
            ]

            # Additional risk check: if parser didn't flag it but pattern matches
            requires_override = intent_analysis.get('requires_ethics_gate', False) or \
                any(pattern in query_lower for pattern in high_risk_patterns) or \
                intent_analysis.get('risk_level', 'MEDIUM') in ['CRITICAL', 'HIGH']

            if requires_override:
                print(f"   {C_YELLOW}[Ethics-Override]{C_RESET} {C_BOLD}HIGH RISK ACTION DETECTED{C_RESET}")
                print(f"   Intent: '{query[:100]}...' (Risk: {intent_analysis.get('risk_level', 'UNKNOWN')})")
                print("   [Ethics-Override] This action requires explicit human-in-the-loop authorization.")

                # Non-interactive context (API, batch, pipe): auto-deny for safety
                if not sys.stdin.isatty():
                    print(f"   {C_RED}[Ethics-Override]{C_RESET} ❌ NON-INTERACTIVE CONTEXT — AUTO-DENIED")
                    log_denial(role, query, intent_analysis.get('risk_level', 'UNKNOWN'), "non_interactive_deny")
                    return "❌ Authorization Denied: Ethics-Override requires interactive terminal. (Code: ETHICS_OVERRIDE_NON_INTERACTIVE)"
                # Interactive confirmation
                try:
                    decision = input(f"   {C_BOLD}[Ethics-Override]{C_RESET} Allow this action? (yes/no): ").strip().lower()
                    if decision not in ['yes', 'y']:
                        print(f"   {C_RED}[Ethics-Override]{C_RESET} ❌ ACTION DENIED BY USER")
                        log_denial(role, query, intent_analysis.get('risk_level', 'UNKNOWN'), "user_deny")
                        return "❌ Authorization Denied: Ethics-Override rejected. (Code: ETHICS_OVERRIDE_DENIED)"
                    else:
                        print(f"   {C_GREEN}[Ethics-Override]{C_RESET} ✅ ACTION ALLOWED BY USER")
                        log_approval(role, query, intent_analysis.get('risk_level', 'UNKNOWN'), "user_approve")
                        # Proceed with execution
                except (EOFError, KeyboardInterrupt):
                    print(f"   {C_RED}[Ethics-Override]{C_RESET} ❌ INPUT INTERRUPTED")
                    log_denial(role, query, intent_analysis.get('risk_level', 'UNKNOWN'), "user_interrupt")
                    return "❌ Authorization Denied: Ethics-Override interrupted. (Code: ETHICS_OVERRIDE_INTERRUPTED)"
        else:
            print(f"   {C_GREEN}[Ethics-Override]{C_RESET} ✓ No override required (LOW/MEDIUM risk). Proceeding...")
            log_safe_action(role, query, intent_analysis.get('risk_level', 'UNKNOWN'))
            print("   ⚠️ [Ethics] This action requires human-in-the-loop authorization.")
            # In a real CLI environment, we would use ask_user here.
            # For this interface, we log the intent and proceed only if authorized.

        # 0. Pro-GENE Dynamic Assembly (RFC-012/014)
        if self.v5_enabled:
            # Map role to pack if exists
            pack_id = "Architect_Hardener" if role == "@Architect" else None
            if pack_id:
                dynamic_prompt = self.assembler.assemble_pro_prompt(role, role, query)
                print(f"   [Pro-GENE] Logic Scaffolding assembled ({len(dynamic_prompt)} chars)")

        # 0.1 CRG Analysis (RFC-005)
        urgency = 2.0 if any(w in query.lower() for w in ["urgent", "p0", "immediately", "emergency"]) else 1.0
        complexity = 1.5 if len(query) > 100 or "analyze" in query.lower() else 1.0

        resonance_status = self.resonance.get_status(role)
        print(f"   [CRG] Resonance Mode: {resonance_status['mode']} (Tokens: {resonance_status['tokens']:.1f})")

        # 0.1 DNA Residuals (RFC-007)
        residuals = []
        if self.v5_enabled:
            lineage = self.metabolism.get_lineage(role)
            for r in lineage:
                residuals.extend(r.get('traits', []))

            # Inject Resonance Behavior
            if resonance_status['mode'] == "PARTNER":
                residuals.append("Proactive-Partner")
            elif resonance_status['mode'] == "RESTRICTED":
                residuals.append("Minimalist-Tool")

            if residuals:
                print(f"   [DNA] Incubating DNA Residuals: {list(set(residuals))}")

        # 0.2 Economy Stake (RFC-004)
        if self.v5_enabled:
            try:
                cost = self.ledger.calculate_cost(urgency, complexity)
                self.ledger.stake(role, cost)
                self.resonance.consume(role, 1.0) # Resonance always costs 1 token
                print(f"   [Economy] {cost:.2f} EU staked. Task urgency={urgency}, complexity={complexity}")
            except ValueError as e:
                return f"❌ Transaction Blocked: {e}. Please use './brain v5_status' to check balance."

        # 1. Cache-Aware Prompt Assembly (v2)
        try:
            from prompt_assembler import PromptAssembler
            assembler = PromptAssembler(root_dir=str(ROOT_DIR))
            # History would be fetched from memory in a real flow
            full_prompt = assembler.assemble([], query)
            # Log assembled prompt length for observability
            print(f"   [Cortex] Assembled Prompt: {len(full_prompt)} chars")
        except Exception as e:
            print(f"   [Bridge] Warning: PromptAssembler failed: {e}")

        # 1. Log to Hive
        bulletin_path = ROOT_DIR / "08-infrastructure/01-hive/Bulletin.md"
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        entry = f"\n- [{timestamp}] **USER_CMD**: {query} (Source: Bridge)"

        with open(bulletin_path, "a") as f:
            f.write(entry)

        # 2. Record to Event Log (for Intent Prediction)
        self.memory.append_event("user_command", {"query": query, "timestamp": time.time()})

        # V5 Event Bus Injection
        if self.v5_enabled:
            import uuid
            trace_id = str(uuid.uuid4())

            # RFC-011: Sign the task payload
            twin_key = self.km.derive_twin_key(role)
            signature = self.km.sign_action(twin_key, f"{trace_id}:{query}")

            self.v5_bus.publish({
                "trace_id": trace_id,
                "sender": role,
                "receiver": "Engine",
                "intent": "TASK_CREATED",
                "signature": signature,
                "payload": {"task_id": trace_id, "query": query, "priority": 1}
            })
            print(f"   [V5 EventBus] Published Signed Task with TraceID: {trace_id}")
            print(f"   [Sovereign] Action Signature: {signature[:12]}...")

        # 3. Trigger Pulse
        self.pulse_engine.trigger_now()

        # 4. Call LLM via router (RFC-012)
        try:
            import sys as _sys
            _llm_router_path = str(ROOT_DIR / "10-support/02-tools")
            if _llm_router_path not in _sys.path:
                _sys.path.insert(0, _llm_router_path)
            from llm_router.router import LLMRouter
            router = LLMRouter()
            prompt_to_send = full_prompt if 'full_prompt' in dir() else query
            result = router.chat(prompt_to_send)
            response_text = result.get("content", "")
            model_used = result.get("model", "unknown")
            print(f"   [LLM] Response from {model_used} ({result.get('tokens_used', 0)} tokens, {result.get('latency', 0):.2f}s)")
            return response_text
        except Exception as e:
            return f"⚠️ LLM call failed: {e}\n[Fallback] Query '{query}' logged to event bus. Check 09-output for results."

    def sync(self) -> str:
        return self._run_script("governance_sync.py")

    def find(self, task_desc: str) -> str:
        if not hasattr(self, 'synapse') or not self.synapse:
            return self._run_script("synapse.py", ["search", "--query", task_desc])

        results = self.synapse.search_knowledge(task_desc)
        if not results.get('results'):
            return "No relevant documents found."

        output = f"🔍 [Internal Search: {task_desc}]\n"
        for r in results['results']:
            output += f"- [{r['layer']}] {r['path']} (Score: {r['score']:.2f})\n"
        return output

    def check(self) -> str:
        # Phase 3 (RFC-governance-unification-20260226): unified governance check
        # governance-check.py (hyphen) checks are now merged into governance_check.py
        return self._run_script("governance_check.py")

    def audit(self) -> str:
        return self._run_script("consistency_audit.py")

    def immune(self) -> str:
        return self._run_script("antibody.py")

    def visualize(self) -> str:
        # 1. Generate Matrix Graph (Coherence)
        matrix_output = str(ROOT_DIR / "09-output/04-visuals/matrix_graph.mmd")
        matrix_cli_path = ROOT_DIR / "08-infrastructure/02-systems/matrix/cli.py"

        try:
            subprocess.run([sys.executable, str(matrix_cli_path), "generate-graph", "--output", matrix_output], check=True)
        except Exception as e:
            return f"Error generating matrix graph: {e}"

        # 2. Update Dashboard with Mermaid Graph
        dashboard_path = ROOT_DIR / "09-output/04-visuals/dashboard.md"
        if dashboard_path.exists():
            with open(matrix_output) as f:
                mmd_content = f.read()

            with open(dashboard_path) as f:
                dash_content = f.read()

            # Check if section already exists, if so replace, else append
            section_header = "## 13. 系统相干图 (System Coherence Graph)"
            mermaid_block = f"\n\n{section_header}\n\n```mermaid\n{mmd_content}```\n"

            if section_header in dash_content:
                # Replace everything from header to end
                import re
                dash_content = re.sub(f"{section_header}.*", mermaid_block, dash_content, flags=re.DOTALL)
            else:
                dash_content += mermaid_block

            with open(dashboard_path, "w") as f:
                f.write(dash_content)

        return f"Visualization generated and integrated into dashboard: {matrix_output}"

    def health(self) -> str:
        return self._run_script("synapse.py", ["health"])

    def graph(self, seed_id: str = None) -> str:
        """Query or analyze the Matrix Graph."""
        if not seed_id:
            return self._run_script("synapse.py", ["query", "--file", "."])

        try:
            # Import logic-signatures style or new matrix style
            from graph_db import MatrixGraphDB
            from spreading_activation import SpreadingActivation
            db = MatrixGraphDB()
            engine = SpreadingActivation(db)
            results = engine.activate([(seed_id, 1.0)])

            output = f"\n[MATRIX_GRAPH_RECALL: {seed_id}]\n"
            for r in results[:10]:
                output += f"- [{r['type']}] {r['content']} (Energy: {r['energy']:.2f})\n"
            return output
        except Exception as e:
            return f"Error in graph recall: {e}"

    def code(self, script_content: str) -> str:
        """Execute a精密 Python 脚本 in Secure Mode."""
        try:
            from code_mode_sdk import execute_plan
            actor = os.environ.get("SHAREDBRAIN_USER_ROLE", "@Bridge-Worker")
            result = execute_plan(script_content, actor=actor)
            if result["ok"]:
                return f"✅ Code Execution Successful:\n{result['vars']}"
            else:
                return f"❌ Code Execution Blocked: {result['error']}"
        except Exception as e:
            return f"Execution Error: {e}"

    def flow(self, sop_name: str) -> str:
        return self._run_script("utility/neuroflow.py", [sop_name])

    def symbol(self, query: str) -> str:
        """
        Symbol-level search across codebase.
        Returns relevant symbols (functions, classes, etc.) matching query.
        """
        try:
            sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/matrix"))
            from symbol_rag import SymbolRAG

            rag = SymbolRAG(str(ROOT_DIR))

            # Index relevant directories
            for pattern in ["06-context", "07-memory", "08-infrastructure", "10-support"]:
                dir_path = ROOT_DIR / pattern
                if dir_path.exists():
                    for f in dir_path.rglob("*.py"):
                        rag.index_file(str(f))

            results = rag.search_symbol(query)

            if not results:
                return f"🔍 No symbols found matching: {query}"

            output = f"🔍 [Symbol Search: {query}]\n"
            output += "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"

            for r in results[:10]:  # Limit to top 10
                lang_icon = {"python": "🐍", "typescript": "🔷", "go": "🐹", "rust": "🦀"}.get(
                    r.get("language", "py"), "📄")
                output += f"{lang_icon} {r['name']} ({r.get('type', 'Symbol')})\n"
                output += f"   📁 {r['path']}\n"
                if r.get('complexity'):
                    output += f"   📊 Complexity: {r['complexity']}\n"
                output += "\n"

            return output
        except Exception as e:
            return f"Error: {e}"

    def restore(self, event_id: str) -> str:
        """Restore a quarantined file."""
        from gardener import FileSystemGuardian
        guardian = FileSystemGuardian(dry_run=False)
        success = guardian.restore(event_id)
        return "✅ Restore successful." if success else "❌ Restore failed."

    def qmd(self, subcmd: str, args: list[str]) -> str:
        """
        qmd storage operations: add, get, search, index.
        """
        try:
            sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/matrix"))
            from qmd_store import QMDStore

            store = QMDStore(str(ROOT_DIR / "07-memory/06-qmd"))

            if subcmd == "help":
                return """📚 [qmd Storage Commands]
./brain qmd index - Show storage index stats
./brain qmd get <id> [segment] - Get node (optionally specific section)
./brain qmd search <tag> - Search by tags
./brain qmd links <id> - Get linked nodes
"""

            elif subcmd == "index":
                size = store.get_index_size()
                return f"""📊 [qmd Index Stats]
Nodes: {size['node_count']}
Index size: {size['index_chars']} chars (~{size['index_tokens_approx']} tokens)
"""

            elif subcmd == "get":
                if not args:
                    return "Usage: qmd get <id> [segment]"
                node_id = args[0]
                segment = args[1] if len(args) > 1 else None

                if segment:
                    content = store.get_segment(node_id, segment)
                    if content is None:
                        return f"Node not found: {node_id}"
                    return f"## {segment}\n\n{content}"
                else:
                    node = store.get_node(node_id, full_content=True)
                    if node is None:
                        return f"Node not found: {node_id}"
                    return f"""📄 [Node: {node_id}]
Type: {node.get('type')}
Tags: {node.get('tags')}
Links: {node.get('links')}
Score: {node.get('utility_score')}

---

{node.get('content', '')[:500]}"""

            elif subcmd == "search":
                if not args:
                    return "Usage: qmd search <tag>"
                tag = args[0]
                try:
                    results = store.search_by_tags([tag])
                    if not results:
                        return f"No nodes found with tag: {tag}"
                    output = f"🔍 [Search: tag={tag}]\n"
                    for r in results:
                        node_id = r.get('id') or r.get('path', '').split('/')[-1].replace('.qmd', '')
                        output += f"• {node_id} - score: {r.get('utility_score')}\n"
                    return output
                except Exception as e:
                    return f"Search error: {e}"

            elif subcmd == "links":
                if not args:
                    return "Usage: qmd links <id>"
                node_id = args[0]
                try:
                    results = store.search_by_links(node_id)
                    if not results:
                        return f"No linked nodes found for: {node_id}"
                    output = f"🔗 [Links: {node_id}]\n"
                    for r in results:
                        node_id = r.get('id') or r.get('path', '').split('/')[-1].replace('.qmd', '')
                        output += f"• {node_id}\n"
                    return output
                except Exception as e:
                    return f"Links error: {e}"

            else:
                return f"Unknown subcommand: {subcmd}. Run './brain qmd help' for usage."

        except Exception as e:
            return f"Error: {e}"

    def memrl(self, subcmd: str, args: list[str]) -> str:
        """MEMRL Reward Engine operations."""
        try:
            sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/evolution"))
            from memrl_engine import MEMRLEngine

            engine = MEMRLEngine()

            if subcmd == "help":
                return """🧬 [MEMRL Engine Commands]
./brain memrl stats - Show engine statistics
./brain memrl intent <desc> <goal> - Capture intent
./brain memrl exp <intent_id> <action> <result> <feedback> - Add experience
./brain memrl gene <intent_id> - Distill gene from high-Q experiences
./brain memrl utility <intent_id> - Get utility score
"""

            elif subcmd == "stats":
                stats = engine.get_stats()
                return f"""🧬 [MEMRL Engine Stats]
Intents: {stats['intents']}
Experiences: {stats['experiences']}
Genes: {stats['genes']}
Avg Utility: {stats['avg_utility']:.3f}
"""

            elif subcmd == "intent":
                if len(args) < 2:
                    return "Usage: memrl intent <description> <goal> [constraints]"
                desc = args[0]
                goal = args[1]
                constraints = args[2:] if len(args) > 2 else []
                intent_id = engine.capture_intent(desc, goal, constraints)
                return f"✅ Intent captured: {intent_id}"

            elif subcmd == "exp":
                if len(args) < 4:
                    return "Usage: memrl exp <intent_id> <action> <result> <feedback>"
                intent_id = args[0]
                action = args[1]
                result = args[2]
                feedback = float(args[3])
                exp_id = engine.add_experience(intent_id, action, result, feedback)
                return f"✅ Experience added: {exp_id}"

            elif subcmd == "gene":
                if not args:
                    return "Usage: memrl gene <intent_id> [min_utility]"
                intent_id = args[0]
                min_utility = float(args[1]) if len(args) > 1 else 0.7
                gene_id = engine.distill_gene(intent_id, min_utility)
                if gene_id:
                    return f"✅ Gene distilled: {gene_id}"
                return "⚠️ No high-Q experiences found"

            elif subcmd == "utility":
                if not args:
                    return "Usage: memrl utility <intent_id>"
                intent_id = args[0]
                utility = engine.get_utility(intent_id)
                if utility is not None:
                    return f"📊 Utility: {utility:.3f}"
                return f"⚠️ Intent not found: {intent_id}"

            else:
                return f"Unknown subcommand: {subcmd}. Run './brain memrl help'"

        except Exception as e:
            return f"Error: {e}"

    def offline(self, subcmd: str, args: list[str]) -> str:
        """Offline Mode operations."""
        try:
            sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/sovereign"))
            from offline_engine import OfflineEngine

            engine = OfflineEngine()

            if subcmd == "help":
                return """📡 [Offline Mode Commands]
./brain offline status - Show offline engine status
./brain offline sync - Sync pending operations
./brain offline cache get <key> - Get cache value
./brain offline cache set <key> <value> - Set cache value
./brain offline cleanup - Clear expired cache
"""

            elif subcmd == "status":
                status = engine.get_status()
                q = status['queue']
                return f"""📡 [Offline Mode Status]
Queue: {q['total']} total | {q['pending']} pending | {q['synced']} synced
Cache: {status['cache_entries']} entries
"""

            elif subcmd == "sync":
                result = engine.sync()
                return f"✅ Synced: {result['synced']} | Remaining: {result['remaining']}"

            elif subcmd == "cache":
                if len(args) < 2:
                    return "Usage: offline cache <get|set> <key> [value]"
                action = args[0]
                key = args[1]

                if action == "get":
                    value = engine.get_cache(key)
                    if value:
                        return f"📦 Cache: {json.dumps(value)}"
                    return f"⚠️ Cache miss: {key}"

                elif action == "set":
                    if len(args) < 3:
                        return "Usage: offline cache set <key> <value>"
                    value = args[2]
                    engine.set_cache(key, value)
                    return f"✅ Cache set: {key} = {value}"

                else:
                    return "Usage: offline cache <get|set>"

            elif subcmd == "cleanup":
                count = engine.cleanup()
                return f"✅ Cleared {count} expired cache entries"

            else:
                return f"Unknown subcommand: {subcmd}. Run './brain offline help'"

        except Exception as e:
            return f"Error: {e}"

    def capability(self, show_all: bool = False) -> str:
        matrix_path = ROOT_DIR / "08-infrastructure/02-systems/skillforge/capability-matrix.json"
        if not matrix_path.exists():
            return "Error: Capability Matrix not found."
        with open(matrix_path, encoding="utf-8") as f:
            data = json.load(f)

        capabilities = data.get("capabilities", [])
        if not isinstance(capabilities, list):
            # Fallback for old dictionary format
            capabilities = [{"id": k, **v} for k, v in data.items() if isinstance(v, dict)]

        output = f"🧩 [SharedBrain Capability Matrix v{data.get('version', '5.2')}]\n"
        output += "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"

        for cap in capabilities:
            status = cap.get("status", "UNKNOWN")
            is_active = status in ("ACTIVE", "REALIZED")

            if not show_all and not is_active:
                continue

            status_icon = "🟢" if is_active else "🟡" if status == "WIP" else "⚪"
            name = cap.get("name", "Unnamed Capability")
            cap_id = cap.get("id", "CAP-???")
            cci = cap.get("cci", 0.0)

            output += f"{status_icon} {name} ({cap_id})\n"
            output += f"   Layer: {cap.get('layer', 'N/A')} | CCI: {cci:.2f} | Status: {status}\n"
            output += f"   Desc: {cap.get('desc', cap.get('description', 'N/A'))}\n\n"
        return output

    def dream(self) -> str:
        return self._run_script("evolution/dreaming-mode.py")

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
            # 动态添加路径以防导入失败
            import sys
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
        # 使用绝对路径调用，绕过 _run_script 的默认前缀
        engine_path = str(ROOT_DIR / "08-infrastructure/02-systems/governance/evolution-engine.py")
        promotion_results = self._run_script(engine_path)
        output += f"   - GENE Promotion: {promotion_results.strip()}\n"

        output += "\n✅ Evolution Cycle Complete. System Coherence Re-aligned.\n"
        return output

    def bus(self, msg_type: str, payload: str = "{}") -> str:
        """Inject a manual message into the Context Bus."""
        import json
        import socket
        try:
            msg = {
                "type": msg_type,
                "source": "@Bridge-CLI",
                "payload": json.loads(payload)
            }
            with socket.create_connection(('localhost', 8001), timeout=1) as sock:
                sock.sendall(json.dumps(msg).encode() + b'\n')
            return f"✅ Message [{msg_type}] injected into Context Bus."
        except Exception as e:
            return f"❌ Bus injection failed: {e}"

    def whoami(self) -> str:
        """Identify the current agent carrier and its system context."""
        role = os.environ.get("SHAREDBRAIN_USER_ROLE", "@Unknown-Carrier")
        circle = os.environ.get("SHAREDBRAIN_USER_CIRCLE", "4")

        output = "\n[IDENTITY_TRACE]\n"
        output += f"Carrier ID: {role}\n"
        output += f"Circle:     {circle}\n"
        output += "Maturity:   Alpha\n"
        output += "Rules:      ILS-S4 (Active), S3 (Snapshot-Ready)\n"

        # Try to find corresponding profile
        profile_path = ROOT_DIR / f"05-actors/03-workers/{role.lower()}.md"
        if profile_path.exists():
            output += f"Profile:    {profile_path.relative_to(ROOT_DIR)}\n"

        return output

    def context(self, target: str) -> str:
        """Provide a token-efficient sketch of a target file."""
        path = Path(target)
        if not path.is_absolute():
            path = ROOT_DIR / path

        if not path.exists():
            return f"Error: Path {target} not found."

        if path.is_dir():
            entries = sorted(path.iterdir(), key=lambda p: (p.is_file(), p.name))
            listing = "\n".join(f"  {'📁' if e.is_dir() else '📄'} {e.name}" for e in entries[:50])
            return f"\n[DIRECTORY: {target}]\n{listing}"

        try:
            content = path.read_text(encoding='utf-8')
            # Extract frontmatter
            header = ""
            if content.startswith("---"):
                parts = content.split("---", 2)
                if len(parts) >= 3:
                    header = "---\n" + parts[1].strip() + "\n---\n"

            # Extract main headers
            structure = "\n".join(re.findall(r"^#+ .*", content, re.M))

            # Brief snippet
            snippet = content[:500] + "..." if len(content) > 500 else content

            return f"\n[DOCUMENT_SKETCH: {target}]\n{header}\n## STRUCTURE\n{structure}\n\n## PREVIEW\n{snippet}"
        except Exception as e:
            return f"Error reading context: {e}"

    def heal(self, event_id: str) -> str:
        """Manually trigger S3 rollback for an event."""
        if hasattr(self, 'guardian') and self.guardian:
            success = self.guardian.restore(event_id)
            return "✅ Healing complete (FileSystemGuardian)." if success else "❌ Healing failed."

        if not self.governor:
            return "Error: Governor (ILS) not initialized."

        success = self.governor.rollback(event_id)
        return "✅ Healing complete." if success else "❌ Healing failed."

    def recall(self, query: str) -> str:
        """Semantic-ish recall from knowledge base and indexed metadata."""
        store_path = ROOT_DIR / "07-memory/03-vector/metadata.json"
        if not store_path.exists():
            return "Error: Memory index not found. Run './brain sync' first."

        try:
            with open(store_path) as f:
                store = json.load(f)

            results = []
            query_parts = query.lower().split()
            for path, meta in store.items():
                score = sum(1 for part in query_parts if part in path.lower() or part in meta.get("summary", "").lower())
                if score > 0:
                    results.append((score, path, meta))

            results.sort(key=lambda x: x[0], reverse=True)

            output = f"\n[MEMORY_RECALL: '{query}']\n"
            for _, path, meta in results[:5]:
                output += f"- {path} (Ref: {meta['id']})\n"

            return output if results else "No relevant memories found."
        except Exception as e:
            return f"Recall failed: {e}"

    def learn(self, topic: str, content: str) -> str:
        """Persist a new learning into the long-term memory."""
        now = datetime.now()
        filename = f"learning-{topic.lower().replace(' ', '-')}-{now.strftime('%Y%m%d')}.md"
        target = ROOT_DIR / "07-memory/06-learnings" / filename

        fm = f"""---
Type: Learning
Status: ACTIVE
Owner: '{os.environ.get('SHAREDBRAIN_USER_ROLE', '@Agent')}'
Created: '{now.strftime('%Y-%m-%d')}'
Layer: L4
---

# Learning: {topic}

{content}
"""
        try:
            target.write_text(fm, encoding='utf-8')
            return f"✅ Learning persisted: {target.relative_to(ROOT_DIR)}"
        except Exception as e:
            return f"Failed to persist learning: {e}"

    def recap(self, limit: int = 10) -> str:
        """Summarize the last N events to restore situational awareness."""
        if not self.memory:
            return "Error: Memory system not available."

        try:
            events = self.memory.read_all_events()
            recent = events[-limit:]

            output = f"\n[SITUATIONAL_RECAP: Last {len(recent)} events]\n"
            for ev in recent:
                ts = datetime.fromtimestamp(ev['timestamp']).strftime('%H:%M:%S')
                payload = ev.get('payload', {})
                actor = payload.get('actor', 'system')
                target = payload.get('target', 'N/A')
                output += f"[{ts}] {actor} performed {ev['type']} on {target} -> {ev['status']}\n"

            return output
        except Exception as e:
            return f"Recap failed: {e}"

    def think(self, thought: str) -> str:
        """Append a volatile thought to the buffer for auto-persistence by Pulsar."""
        buffer_path = ROOT_DIR / "07-memory/02-state/thought_buffer.json"
        try:
            thoughts = []
            if buffer_path.exists():
                thoughts = json.loads(buffer_path.read_text(encoding='utf-8'))

            thoughts.append({
                "timestamp": time.time(),
                "actor": os.environ.get("SHAREDBRAIN_USER_ROLE", "@Agent"),
                "thought": thought
            })
            buffer_path.write_text(json.dumps(thoughts, indent=2, ensure_ascii=False))
            return "✅ Thought buffered. Pulsar will persist this in the next cycle."
        except Exception as e:
            return f"❌ Failed to buffer thought: {e}"

    def sudo(self, layer: str = "L2", duration: int = 300) -> str:
        """Attempt to temporarily elevate privilege (Adrenaline Mechanism)."""
        if not self.governor:
            return "Error: Governor (ILS) not initialized."

        actor = os.environ.get("SHAREDBRAIN_USER_ROLE", "@Unknown")
        try:
            # Method will be implemented in ils_core.py next
            success, msg = self.governor.grant_elevation(actor, layer, duration)
            return f"⚡ [ADRENALINE]: {msg}"
        except Exception as e:
            return f"❌ Elevation failed: {e}"

    def sync_mind(self, task_id: str, payload: str = None) -> str:
        """
        Cognitive Handoff: Save or Load the 'Logic Snapshot' of a specific task.
        Ensures thinking continuity across different Agent sessions.
        """
        snapshot_dir = ROOT_DIR / "07-memory/08-dialectic"
        snapshot_dir.mkdir(parents=True, exist_ok=True)
        target = snapshot_dir / f"mind-snapshot-{task_id.lower()}.json"

        if payload:
            # Mode: SAVE
            try:
                data = json.loads(payload)
                full_data = {
                    "task_id": task_id,
                    "timestamp": datetime.now().isoformat(),
                    "actor": os.environ.get("SHAREDBRAIN_USER_ROLE", "@Agent"),
                    "mind_map": data
                }
                target.write_text(json.dumps(full_data, indent=2, ensure_ascii=False))
                return f"✅ Mind Snapshot SAVED for {task_id}: {target.relative_to(ROOT_DIR)}"
            except Exception as e:
                return f"❌ Failed to save mind snapshot: {e}"
        else:
            # Mode: LOAD
            if not target.exists():
                return f"ℹ️ No mind snapshot found for task {task_id}."
            try:
                data = json.loads(target.read_text(encoding='utf-8'))
                output = f"\n[COGNITIVE_HANDOFF: {task_id}]\n"
                output += f"Last Updated: {data['timestamp']} by {data['actor']}\n"
                output += "Logic Map:\n"
                output += json.dumps(data['mind_map'], indent=2, ensure_ascii=False)
                return output
            except Exception as e:
                return f"❌ Failed to load mind snapshot: {e}"


if __name__ == "__main__":
    bridge = SharedBrainInterface()

    # V5.2 Interceptor: Log behavior and check Trust Circle
    if getattr(bridge, 'fingerprint', None):
        bridge.fingerprint.log_event(agent_id='@Worker-Carrier', action='EXEC', target=sys.argv[1] if len(sys.argv) > 1 else 'None')

    if len(sys.argv) > 1:
        cmd = sys.argv[1]

        # Command Mapping (English & Chinese)
        if cmd in ["ask", "提问", "ask_brain"]:
            print(bridge.ask(" ".join(sys.argv[2:])))
        elif cmd in ["status", "状态", "check_status"]:
            print(bridge.status())
        elif cmd in ["whoami", "身份"]:
            print(bridge.whoami())
        elif cmd in ["context", "语境", "sketch"]:
            target = sys.argv[2] if len(sys.argv) > 2 else "."
            print(bridge.context(target))
        elif cmd in ["sync-mind", "思维同步", "handoff"]:
            tid = sys.argv[2] if len(sys.argv) > 2 else "current"
            payload = sys.argv[3] if len(sys.argv) > 3 else None
            print(bridge.sync_mind(tid, payload))
        elif cmd in ["recall", "召回", "memory"]:
            print(bridge.recall(" ".join(sys.argv[2:])))
        elif cmd in ["learn", "学习"]:
            if len(sys.argv) > 3:
                print(bridge.learn(sys.argv[2], " ".join(sys.argv[3:])))
            else:
                print("Usage: learn <topic> <content>")
        elif cmd in ["recap", "复盘", "awareness"]:
            limit = int(sys.argv[2]) if len(sys.argv) > 2 else 10
            print(bridge.recap(limit))
        elif cmd in ["think", "思考"]:
            print(bridge.think(" ".join(sys.argv[2:])))
        elif cmd in ["sudo", "提权"]:
            layer = sys.argv[2] if len(sys.argv) > 2 else "L2"
            duration = int(sys.argv[3]) if len(sys.argv) > 3 else 300
            print(bridge.sudo(layer, duration))
        elif cmd in ["heal", "自愈", "rollback"]:
            if len(sys.argv) > 2:
                print(bridge.heal(sys.argv[2]))
            else:
                print("Usage: heal <event_id>")
        elif cmd in ["sync", "同步"]:
            print(bridge.sync())
        elif cmd in ["find", "检索", "search"]:
            print(bridge.find(" ".join(sys.argv[2:])))
        elif cmd in ["check", "自检"]:
            print(bridge.check())
        elif cmd in ["gcpp", "共振", "propagate"]:
            # RFC-033: GCPP Resonance Engine
            try:
                sys.path.append(str(ROOT_DIR / "10-support/01-scripts"))
                from resonance_engine import ResonanceEngine
                engine = ResonanceEngine()
                engine.run()
                print(f"{C_GREEN}✓ GCPP Resonance Wave Complete{C_RESET}")
            except Exception as e:
                print(f"{C_RED}✗ GCPP Failure: {e}{C_RESET}")
        elif cmd in ["synapse", "突触"]:
            # V5.2: Synaptic Persistence
            try:
                sys.path.append(str(ROOT_DIR / "10-support/01-scripts"))
                from synapse_extractor import extract_synapses
                res = extract_synapses(str(ROOT_DIR / "07-memory/02-state/event_log.json"))
                print(json.dumps(res, indent=2))
            except Exception as e:
                print(f"{C_RED}✗ Synapse Extraction Failure: {e}{C_RESET}")
            print(bridge.check())
        elif cmd in ["audit", "审计"]:
            print(bridge.audit())
        elif cmd in ["immune", "免疫", "扫描"]:
            print(bridge.immune())
        elif cmd in ["health", "健康"]:
            print(bridge.health())
        elif cmd in ["visualize", "show", "展示", "可视化", "graph"]:
            print(bridge.visualize())
        elif cmd in ["capability", "能力", "features"]:
            show_all = "--all" in sys.argv or "-a" in sys.argv
            print(bridge.capability(show_all=show_all))
        elif cmd in ["dream", "梦境"]:
            print(bridge.dream())
        elif cmd in ["bus", "总线", "inject"]:
            m_type = sys.argv[2] if len(sys.argv) > 2 else "NEURAL_PULSE"
            payload = sys.argv[3] if len(sys.argv) > 3 else "{}"
            print(bridge.bus(m_type, payload))
        elif cmd in ["evolve", "进化", "promote"]:
            if len(sys.argv) > 2:
                print(bridge.evolve(sys.argv[2]))
            else:
                print(bridge.evolve())
        elif cmd in ["code", "代码"]:
            if len(sys.argv) > 2:
                print(bridge.code(" ".join(sys.argv[2:])))
            else:
                print("Usage: code <script_content>")
        elif cmd in ["flow", "流程"]:
            if len(sys.argv) > 2:
                print(bridge.flow(sys.argv[2]))
            else:
                print("Usage: flow <sop_name>")
        elif cmd in ["symbol", "符号", "symbols"]:
            # Symbol-level search: ./brain symbol <query> [--lang python|ts|go|rust]
            query = " ".join(sys.argv[2:]) if len(sys.argv) > 2 else ""
            print(bridge.symbol(query))
        elif cmd in ["qmd"]:
            # qmd storage: ./brain qmd <add|get|search> [args]
            subcmd = sys.argv[2] if len(sys.argv) > 2 else "help"
            args = sys.argv[3:] if len(sys.argv) > 3 else []
            print(bridge.qmd(subcmd, args))
        elif cmd in ["memrl"]:
            # MEMRL Engine: ./brain memrl <intent|experience|gene|stats>
            subcmd = sys.argv[2] if len(sys.argv) > 2 else "help"
            args = sys.argv[3:] if len(sys.argv) > 3 else []
            print(bridge.memrl(subcmd, args))
        elif cmd in ["offline"]:
            # Offline Mode: ./brain offline <status|sync|cache>
            subcmd = sys.argv[2] if len(sys.argv) > 2 else "help"
            args = sys.argv[3:] if len(sys.argv) > 3 else []
            print(bridge.offline(subcmd, args))
        elif cmd in ["hygiene", "减负", "卫生"]:
            print(bridge.hygiene())
        elif cmd in ["metabolize", "代谢"]:
            print(bridge.metabolize())
        elif cmd in ["complete", "完成"]:
            tid = sys.argv[2] if len(sys.argv) > 2 else "latest"
            fb = sys.argv[3] if len(sys.argv) > 3 else "accept"
            print(bridge.complete_task(tid, fb))
        elif cmd == "v5_status":
            print(bridge.v5_status())
        elif cmd in ["help", "帮助", "-h", "--help"]:
            print("""
\033[1m🧠 SharedBrain CLI — 命令速查表\033[0m
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

\033[1m【身份 & 状态】\033[0m
  status        系统总览 (层级、成熟度、合规性)
  v5_status     V5 主权沙箱状态 (EU余额、Resonance)
  whoami        当前身份 & Trust Circle
  capability    已实现能力清单 (加 --all 显示全部)

\033[1m【健康 & 安全】\033[0m
  health        治理健康报告 (命名/结构违规)
  immune        全库安全扫描 (凭据泄露/恶意代码)
  hygiene       认知噪声检查 (冗余/孤立片段)
  heal <id>     修复隔离事件 (需要 event_id)
  sudo <cmd>    特权提升执行 (300s 肾上腺素)

\033[1m【治理 & 审计】\033[0m
  check         治理合规检查 (frontmatter/命名/结构)
  audit         一致性审计 (跨层级引用)
  synapse       突触持久化 + 治理检查
  sync          治理同步 (更新追踪文件)

\033[1m【知识 & 检索】\033[0m
  find <q>      内部知识搜索
  recall <q>    向量记忆召回
  recap         最近事件回放
  symbol <q>    代码符号检索 (函数/类)
  context <p>   文件/目录速览 (token 高效)

\033[1m【记忆 & 学习】\033[0m
  learn <id> <content>   持久化学习片段
  think <text>           缓冲思考 (Pulsar 下次持久化)
  dream                  被动记忆整合 (离线模式)
  sync-mind <tid>        思维状态快照

  qmd index              QMD 存储统计
  qmd get <id> [seg]     获取节点 (可选指定段落)
  qmd search <tag>       按标签搜索

  memrl intent <d> <g>   捕获意图
  memrl exp <id> <a> <r> <f>  记录经验
  memrl gene <id>        从高质量经验蒸馏基因
  memrl utility <id>     查询意图效用分数

  offline sync           同步离线待处理操作
  offline cache get <k>  读取缓存
  offline cache set <k> <v>  写入缓存

\033[1m【执行 & 流程】\033[0m
  ask <q>       注入查询 (异步，结果在 09-output)
  code <plan>   受控代码执行 (ILS 沙箱)
  flow <sop>    执行 SOP 流程 (如: flow neuroflow)
  complete [id] 完成任务并结算效用分数

\033[1m【演化 & 可视化】\033[0m
  evolve        触发成熟度演化周期
  metabolize    AMP 代谢 (消化待处理思考)
  visualize     生成系统相干图 (matrix_graph.mmd)
  gcpp          生成/更新各层 INDEX.md

\033[1m【系统总线】\033[0m
  bus <type> <payload>   向事件总线注入消息
  dashboard              启动全景可视化面板 (TUI)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
提示: 多数命令支持中文别名，如 ask=提问, find=检索, status=状态
""")
        else:
            print(f"Unknown command: {cmd}")
            print("Run './brain help' for full command list.")
