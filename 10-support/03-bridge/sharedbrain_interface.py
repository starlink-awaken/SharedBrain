"""
sharedbrain_interface.py
SharedBrain interface — thin facade composed from focused mixins.

Module-level bootstrap (path setup, ILS init, constants) lives here so that
the original sharedbrain-interface.py __main__ block and any direct script
execution continue to work unchanged.
"""
import json
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# 🎯 Trigger SystemLoader Auto-Pathing FIRST
# ---------------------------------------------------------------------------
try:
    ROOT_DIR    = Path(__file__).parent.parent.parent.resolve()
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
        ROOT_DIR / "08-infrastructure/04-operators/os_proxy",
    ]
    for p in SYSTEM_PATHS:
        if str(p) not in sys.path:
            sys.path.insert(0, str(p))

    from behavioral_fingerprint import FingerprintLogger  # noqa: F401
    from system_loader import ModuleLoaders, SystemLoader  # noqa: F401
    from trust_circle_factory import CircleFactory  # noqa: F401
except ImportError as e:
    print(f"[Bridge] Critical Path Failure: {e}")
    raise


# ---------------------------------------------------------------------------
# 🎯 Realized ILS Core Integration
# ---------------------------------------------------------------------------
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

# ---------------------------------------------------------------------------
# UI Constants
# ---------------------------------------------------------------------------
C_BOLD   = "\033[1m"
C_DIM    = "\033[2m"
C_RESET  = "\033[0m"
C_RED    = "\033[91m"
C_GREEN  = "\033[92m"
C_YELLOW = "\033[93m"
C_BLUE   = "\033[94m"
C_CYAN   = "\033[96m"

# ---------------------------------------------------------------------------
# RFC-005: Activate Kernel-level IO Trap
# ---------------------------------------------------------------------------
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
# Audit logging helpers (re-exported here for any direct callers of this
# module; the canonical definitions live in brain_analysis_mixin.py)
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
# Mixin imports  (placed *after* all constants so that any mixin that computes
# ROOT_DIR from its own __file__ is already consistent)
# ---------------------------------------------------------------------------
from brain_analysis_mixin import BrainAnalysisMixin  # noqa: E402
from brain_core_mixin import BrainCoreMixin  # noqa: E402
from brain_governance_mixin import BrainGovernanceMixin  # noqa: E402
from brain_memory_mixin import BrainMemoryMixin  # noqa: E402
from brain_utils_mixin import BrainUtilsMixin  # noqa: E402

# Import command modules for CLI registration
try:
    sys.path.insert(0, str(ROOT_DIR / "10-support/03-bridge/commands"))
    from documentation import (  # noqa: E402
        doc_archive_command,
        doc_create_command,
        doc_review_command,
        doc_update_command,
    )
    from quality import terminology_command  # noqa: E402
except ImportError as e:
    print(f"[Bridge] Warning: Command module import failed: {e}")
    terminology_command = None
    doc_create_command = None
    doc_update_command = None
    doc_archive_command = None
    doc_review_command = None

# ---------------------------------------------------------------------------
# Composed interface
# ---------------------------------------------------------------------------

class SharedBrainInterface(
    BrainCoreMixin,
    BrainMemoryMixin,
    BrainAnalysisMixin,
    BrainGovernanceMixin,
    BrainUtilsMixin,
):
    """SharedBrain interface — composed from focused mixins."""
    pass


# ---------------------------------------------------------------------------
# CLI entry-point (unchanged from original sharedbrain-interface.py)
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    bridge = SharedBrainInterface()

    # V5.2 Interceptor: Log behavior and check Trust Circle
    bridge.fingerprint.log_event(
        agent_id='@Worker-Carrier',
        action='EXEC',
        target=sys.argv[1] if len(sys.argv) > 1 else 'None',
    )

    if len(sys.argv) > 1:
        cmd = sys.argv[1]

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
            tid     = sys.argv[2] if len(sys.argv) > 2 else "current"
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
            layer    = sys.argv[2] if len(sys.argv) > 2 else "L2"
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
            m_type  = sys.argv[2] if len(sys.argv) > 2 else "NEURAL_PULSE"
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
            query = " ".join(sys.argv[2:]) if len(sys.argv) > 2 else ""
            print(bridge.symbol(query))
        elif cmd in ["qmd"]:
            subcmd = sys.argv[2] if len(sys.argv) > 2 else "help"
            args   = sys.argv[3:] if len(sys.argv) > 3 else []
            print(bridge.qmd(subcmd, args))
        elif cmd in ["memrl"]:
            subcmd = sys.argv[2] if len(sys.argv) > 2 else "help"
            args   = sys.argv[3:] if len(sys.argv) > 3 else []
            print(bridge.memrl(subcmd, args))
        elif cmd in ["offline"]:
            subcmd = sys.argv[2] if len(sys.argv) > 2 else "help"
            args   = sys.argv[3:] if len(sys.argv) > 3 else []
            print(bridge.offline(subcmd, args))
        elif cmd in ["hygiene", "减负", "卫生"]:
            print(bridge.hygiene())
        elif cmd in ["metabolize", "代谢"]:
            print(bridge.metabolize())
        elif cmd in ["complete", "完成"]:
            tid = sys.argv[2] if len(sys.argv) > 2 else "latest"
            fb  = sys.argv[3] if len(sys.argv) > 3 else "accept"
            print(bridge.complete_task(tid, fb))
        elif cmd == "v5_status":
            print(bridge.v5_status())
        elif cmd in ["terminology", "术语"]:
            # Quality: Terminology consistency check
            if terminology_command:
                class Args:
                    dir = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith('-') else None
                    verbose = '-v' in sys.argv or '--verbose' in sys.argv
                terminology_command(Args())
            else:
                print(f"{C_RED}✗ Terminology command not available{C_RESET}")
        elif cmd == "doc":
            # Documentation lifecycle management
            if len(sys.argv) < 3:
                print("Usage: doc <create|update|archive|review> [options]")
            else:
                subcmd = sys.argv[2]
                if subcmd == "create" and doc_create_command:
                    class Args:
                        type = sys.argv[4] if len(sys.argv) > 4 and sys.argv[3] == '--type' else 'protocol'
                        title = sys.argv[6] if len(sys.argv) > 6 and sys.argv[5] == '--title' else 'Untitled'
                        output = sys.argv[8] if len(sys.argv) > 8 and sys.argv[7] == '--output' else None
                    doc_create_command(Args())
                elif subcmd == "update" and doc_update_command:
                    class Args:
                        file = sys.argv[4] if len(sys.argv) > 4 and sys.argv[3] == '--file' else None
                        bump = sys.argv[6] if len(sys.argv) > 6 and sys.argv[5] == '--bump' else 'patch'
                    if Args.file:
                        doc_update_command(Args())
                    else:
                        print("Usage: doc update --file <path> [--bump major|minor|patch]")
                elif subcmd == "archive" and doc_archive_command:
                    class Args:
                        file = sys.argv[4] if len(sys.argv) > 4 and sys.argv[3] == '--file' else None
                        reason = sys.argv[6] if len(sys.argv) > 6 and sys.argv[5] == '--reason' else 'Archived'
                    if Args.file:
                        doc_archive_command(Args())
                    else:
                        print("Usage: doc archive --file <path> --reason <reason>")
                elif subcmd == "review" and doc_review_command:
                    class Args:
                        file = sys.argv[4] if len(sys.argv) > 4 and sys.argv[3] == '--file' else None
                    if Args.file:
                        doc_review_command(Args())
                    else:
                        print("Usage: doc review --file <path>")
                else:
                    print(f"Unknown doc subcommand: {subcmd}")
                    print("Available: create, update, archive, review")
        else:
            print(f"Unknown command: {cmd}")
            print(
                "Available: ask/提问, sync/同步, find/检索, check/自检, audit/审计, "
                "status/状态, visualize/展示, evolve/进化, metabolize/代谢, v5_status, "
                "terminology/术语, doc"
            )
