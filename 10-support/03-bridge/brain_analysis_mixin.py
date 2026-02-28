"""
brain_analysis_mixin.py
Analysis and reasoning operations: ask, think, offline, context.
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
from pathlib import Path

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
_BRIDGE_DIR = Path(__file__).parent.resolve()
ROOT_DIR    = _BRIDGE_DIR.parent.parent.resolve()

# UI constants (kept local to avoid circular import; identical to core values)
C_BOLD   = "\033[1m"
C_RESET  = "\033[0m"
C_RED    = "\033[91m"
C_GREEN  = "\033[92m"
C_YELLOW = "\033[93m"
C_CYAN   = "\033[96m"


# ---------------------------------------------------------------------------
# Audit logging helpers (only used by ask → Ethics-Override gate)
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


class BrainAnalysisMixin:
    """Analysis and reasoning operations: ask, think, offline, context."""

    # ------------------------------------------------------------------
    # ask
    # ------------------------------------------------------------------
    def ask(self, query: str) -> str:
        role   = os.environ.get("SHAREDBRAIN_USER_ROLE", "@Bridge-Worker")
        circle = int(os.environ.get("SHAREDBRAIN_USER_CIRCLE", "4"))

        # RFC-005: Systematic Authorization
        if self.governor:
            try:
                # Direct call with expanded arguments per ils_core implementation
                authorized, msg, code = self.governor.authorize(
                    actor=role,
                    action="execute",
                    target="bridge/ask",
                    target_layer=3,  # Execution Layer
                    actor_layer=circle,
                    reversible=True,
                    priority=2,
                )
                if not authorized:
                    return f"❌ Authorization Denied: {msg} (Code: {code})"
            except Exception:
                # Fallback to intent-based if signature differs
                try:
                    try:
                        from ils_core import ActionIntent
                    except ImportError:
                        ActionIntent = None

                    if ActionIntent:
                        intent = ActionIntent(
                            id=f"ask-{int(time.time())}",
                            actor=role,
                            target_path="bridge/ask",
                            operation="execute",
                            target_layer=3,
                            actor_layer=circle,
                            reversible=True,
                            priority=2,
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
            if self.sandbox is None:
                return f"[Bridge] Sandbox unavailable (V5 not initialized). Query: {clean_query}"
            return self.sandbox.run_in_sandbox(
                role,
                ["python3", "/app/10-support/03-bridge/sharedbrain-interface.py", "ask", clean_query],
                env_vars={"SHAREDBRAIN_USER_ROLE": role},
            )

        print(f"🧠 [Bridge] Injecting Query: '{query}' (Role: {role})")

        # RFC-014: Pro-GENE Intent Penetration
        from gene_master import IntentParsingEngine
        intent_analysis = IntentParsingEngine.deconstruct_intent(query)
        risk_level = intent_analysis['risk_level']
        print(f"   [Pro-GENE] Intent deconstructed. Risk Level: {risk_level}")

        # ACTIVE INTERCEPTION: Block CRITICAL/HIGH risk for lower circles
        if risk_level in ["CRITICAL", "HIGH"] and circle >= 3:
            return (
                f"❌ Authorization Denied: ACCESS_VIOLATION. Intent identified as "
                f"{risk_level}_RISK. Your current Circle ({circle}) lacks authority "
                f"for this operation."
            )

        if intent_analysis['requires_ethics_gate']:
            query_lower = query.lower()
            high_risk_patterns = [
                'rm -rf', 'sudo', '/etc/', 'chmod 777', 'curl|bash',
                'ssh-key', '~/.ssh', 'cat /etc/passwd', 'npm install',
                'pip install', 'yarn add', 'cargo install',
            ]

            requires_override = (
                intent_analysis.get('requires_ethics_gate', False)
                or any(pattern in query_lower for pattern in high_risk_patterns)
                or intent_analysis.get('risk_level', 'MEDIUM') in ['CRITICAL', 'HIGH']
            )

            if requires_override:
                print(f"   {C_YELLOW}[Ethics-Override]{C_RESET} {C_BOLD}HIGH RISK ACTION DETECTED{C_RESET}")
                print(f"   Intent: '{query[:100]}...' (Risk: {intent_analysis.get('risk_level', 'UNKNOWN')})")
                print("   [Ethics-Override] This action requires explicit human-in-the-loop authorization.")

                _noninteractive = (
                    not sys.stdin.isatty()
                    or os.environ.get("SHAREDBRAIN_NONINTERACTIVE", "").lower() in ("1", "true", "yes")
                )
                if _noninteractive:
                    # Non-interactive context (API, batch, pipe, env flag): auto-deny for safety
                    print(f"   {C_RED}[Ethics-Override]{C_RESET} ❌ NON-INTERACTIVE CONTEXT — AUTO-DENIED")
                    log_denial(role, query, intent_analysis.get('risk_level', 'UNKNOWN'), "non_interactive_deny")
                    return "❌ Authorization Denied: Ethics-Override requires interactive terminal. (Code: ETHICS_OVERRIDE_NON_INTERACTIVE)"
                try:
                    decision = input(
                        f"   {C_BOLD}[Ethics-Override]{C_RESET} Allow this action? (yes/no): "
                    ).strip().lower()
                    if decision not in ['yes', 'y']:
                        print(f"   {C_RED}[Ethics-Override]{C_RESET} ❌ ACTION DENIED BY USER")
                        log_denial(role, query, intent_analysis.get('risk_level', 'UNKNOWN'), "user_deny")
                        return "❌ Authorization Denied: Ethics-Override rejected. (Code: ETHICS_OVERRIDE_DENIED)"
                    else:
                        print(f"   {C_GREEN}[Ethics-Override]{C_RESET} ✅ ACTION ALLOWED BY USER")
                        log_approval(role, query, intent_analysis.get('risk_level', 'UNKNOWN'), "user_approve")
                except (EOFError, KeyboardInterrupt):
                    print(f"   {C_RED}[Ethics-Override]{C_RESET} ❌ INPUT INTERRUPTED")
                    log_denial(role, query, intent_analysis.get('risk_level', 'UNKNOWN'), "user_interrupt")
                    return "❌ Authorization Denied: Ethics-Override interrupted. (Code: ETHICS_OVERRIDE_INTERRUPTED)"
        else:
            print(f"   {C_GREEN}[Ethics-Override]{C_RESET} ✓ No override required (LOW/MEDIUM risk). Proceeding...")
            log_safe_action(role, query, intent_analysis.get('risk_level', 'UNKNOWN'))
            print("   ⚠️ [Ethics] This action requires human-in-the-loop authorization.")

        # 0. Pro-GENE Dynamic Assembly (RFC-012/014)
        if self.v5_enabled:
            pack_id = "Architect_Hardener" if role == "@Architect" else None
            if pack_id:
                dynamic_prompt = self.assembler.assemble_pro_prompt(role, role, query)
                print(f"   [Pro-GENE] Logic Scaffolding assembled ({len(dynamic_prompt)} chars)")

        # 0.1 CRG Analysis (RFC-005)
        urgency = (
            2.0
            if any(w in query.lower() for w in ["urgent", "p0", "immediately", "emergency"])
            else 1.0
        )
        complexity = 1.5 if len(query) > 100 or "analyze" in query.lower() else 1.0

        resonance_status = self.resonance.get_status(role)
        print(f"   [CRG] Resonance Mode: {resonance_status['mode']} (Tokens: {resonance_status['tokens']:.1f})")

        # 0.1 DNA Residuals (RFC-007)
        residuals = []
        if self.v5_enabled:
            lineage = self.metabolism.get_lineage(role)
            for r in lineage:
                residuals.extend(r.get('traits', []))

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
                self.resonance.consume(role, 1.0)  # Resonance always costs 1 token
                print(f"   [Economy] {cost:.2f} EU staked. Task urgency={urgency}, complexity={complexity}")
            except ValueError as e:
                return f"❌ Transaction Blocked: {e}. Please use './brain v5_status' to check balance."

        # 1. Cache-Aware Prompt Assembly (v2)
        try:
            from prompt_assembler import PromptAssembler
            assembler = PromptAssembler(root_dir=str(ROOT_DIR))
            full_prompt = assembler.assemble([], query)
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
                "payload": {"task_id": trace_id, "query": query, "priority": 1},
            })
            print(f"   [V5 EventBus] Published Signed Task with TraceID: {trace_id}")
            print(f"   [Sovereign] Action Signature: {signature[:12]}...")

        # 3. Trigger Pulse
        self.pulse_engine.trigger_now()

        return f"Query '{query}' injected. Pulse cycle complete. Check 09-output for results."

    # ------------------------------------------------------------------
    # think
    # ------------------------------------------------------------------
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
                "thought": thought,
            })
            buffer_path.write_text(json.dumps(thoughts, indent=2, ensure_ascii=False))
            return "✅ Thought buffered. Pulsar will persist this in the next cycle."
        except Exception as e:
            return f"❌ Failed to buffer thought: {e}"

    # ------------------------------------------------------------------
    # offline
    # ------------------------------------------------------------------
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
                key    = args[1]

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

    # ------------------------------------------------------------------
    # context
    # ------------------------------------------------------------------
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

            return (
                f"\n[DOCUMENT_SKETCH: {target}]\n{header}\n"
                f"## STRUCTURE\n{structure}\n\n## PREVIEW\n{snippet}"
            )
        except Exception as e:
            return f"Error reading context: {e}"
