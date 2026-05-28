from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: L0
Summary: Shared command registration helpers for the B-OS CLI parser.
Authority: bin/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Command Registry ≡ Module
# 内涵 ≝ {Command, Registry}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, CommandRegistry)}
# 功能 ⊢ {Command_Registry, Init_Command, Validate_Registry}
# =============================================================================



import argparse
import importlib
import logging
import os

_log = logging.getLogger(__name__)


def _safe_register_parser(
    subparsers: argparse._SubParsersAction, module_name: str, parser_name: str
) -> None:  # type: ignore[type-arg]
    module_path = f"{__package__}.{module_name}"
    try:
        module = importlib.import_module(module_path)
    except ImportError as exc:
        _log.debug("Skipping parser %s from %s due to missing dependency: %s", parser_name, module_path, exc)
        return

    register_fn = getattr(module, parser_name, None)
    if callable(register_fn):
        register_fn(subparsers)
    else:
        _log.debug("Skipping parser %s from %s because it is not callable", parser_name, module_path)


def _register_core_parsers(subparsers: argparse._SubParsersAction) -> None:  # type: ignore[type-arg]
    status_p = subparsers.add_parser(
        "status",
        help="Global B-OS health dashboard (offline, no daemon required)",
        description=(
            "Display the B-OS global health dashboard.\n\n"
            "Works entirely offline — no daemon connection required.\n"
            "Shows subsystem component states, domain counts, and configuration summary.\n"
            "Use --verbose for per-domain detail and subsystem probe results."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  bos status                  # offline system overview\n"
            "  bos status --verbose        # detailed per-domain breakdown\n"
            "  bos status --json           # machine-readable JSON output\n"
        ),
    )
    status_p.add_argument("--json", action="store_true", default=False, help="Output as machine-readable JSON")
    status_p.add_argument(
        "--verbose",
        action="store_true",
        default=False,
        help="Show detailed per-domain info and subsystem probes",
    )

    health_parser = subparsers.add_parser(
        "health",
        help="Offline health check — verify CLI deps and config (no daemon required)",
        description=(
            "Verify CLI dependencies and local configuration without the daemon.\n\n"
            "Checks that required Python packages (yaml, rich, httpx) are available,\n"
            "that nucleus/ and organs/ directories exist under BOS_ROOT, and probes\n"
            "the RPC path to determine daemon reachability.\n\n"
            "Use 'bos doctor' for a more comprehensive system self-diagnosis."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  bos health                  # quick offline dependency check\n"
            "  bos health --verbose        # add EU balance, workers, SLO latency\n"
            "  bos health --json           # machine-readable JSON output\n"
            "  bos doctor                  # full 21-point system diagnosis\n"
        ),
    )
    health_parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        default=False,
        help="Show extended info: EU balance, active workers, SLO latency, alert status",
    )
    health_parser.add_argument(
        "--json",
        action="store_true",
        default=False,
        help="Output as machine-readable JSON for scripted consumers",
    )

    possess_parser = subparsers.add_parser(
        "possess",
        help="Activate an AI role by loading a soul file (avatar possession)",
        description=(
            "Activate an AI role by loading a soul YAML file.\n\n"
            "Possession loads a role definition that specifies identity, capabilities,\n"
            "energy budget, and permitted BOS-URI actions. Once possessed, all 'bos call'\n"
            "commands are scoped to the role's capabilities.\n\n"
            "Use 'bos unpossess' to exit the session.\n\n"
            "Examples:\n"
            "  bos possess docs/archive/root_cleanup_20260428/SOUL.md                  # load from explicit path\n"
            "  bos possess roles/engineer.yaml       # load a specific role\n"
            "  bos possess --list                    # interactive role browser\n"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    possess_parser.add_argument("soul_path", nargs="?", help="Path to the soul.yaml file (omit to use --list browser)")
    possess_parser.add_argument(
        "--list",
        action="store_true",
        help="Browse available roles interactively from the roles/ directory",
    )

    subparsers.add_parser(
        "unpossess",
        help="Exit the current possession session and clear role context",
        description=(
            "Exit the active possession session and clear the local role context.\n\n"
            "Removes the .bos_session file and, if the daemon is reachable,\n"
            "notifies it to release the session. Safe to run even if the daemon\n"
            "is not running — the local session is always cleared."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  bos unpossess               # exit current role session\n"
            "  bos possess --list          # start a new session after unpossess\n"
        ),
    )

    call_parser = subparsers.add_parser(
        "call",
        help="Make a direct call to a BOS URI",
        description=(
            "Send a direct BOS-URI call to the running daemon.\n\n"
            "BOS URIs follow the pattern bos://<organ>/<path>/<action>.\n"
            "An optional JSON payload can be supplied with --payload.\n"
            "Execution URIs auto-attach the active possession session as _control_plane;\n"
            "other BOS URIs only forward an explicit --control-plane payload unchanged.\n"
            "Requires the daemon to be running: bos daemon start"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  bos call bos://economy/ledger/balance\n"
            "  bos call bos://execution/task/list\n"
            '  bos call bos://memory/holo/read --payload \'{"key": "project:status"}\'\n'
            '  bos call bos://execution/status --control-plane \'{"role_state":{"role_id":"operator"},"policies":[] }\'\n'
            "  # Only bos://execution/swarm/governance_action is fallback-allowlisted when unresolved\n"
            "\nTip: bos daemon start — ensure the daemon is running first.\n"
        ),
    )
    call_parser.add_argument("uri", help="The URI to call (e.g., bos://economy/ledger/balance)")
    call_parser.add_argument("--payload", help="JSON payload string (must be valid JSON)")
    call_parser.add_argument(
        "--control-plane",
        help="Optional JSON control-plane envelope passed as _control_plane for execution RPCs",
    )

    swarm_parser = subparsers.add_parser(
        "swarm",
        help="Interact with the Distributed Swarm",
        description=(
            "Inspect and interact with the B-OS Distributed Swarm.\n\n"
            "  radar  — show active local workers and their EU budget usage\n"
            "  nodes  — list discovered P2P peer nodes in the global mesh\n\n"
            "Both subcommands require the daemon to be running."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  bos swarm radar             # local worker EU usage snapshot\n"
            "  bos swarm nodes             # global P2P node discovery list\n"
            "\nTip: bos daemon start — ensure the daemon is running first.\n"
        ),
    )
    swarm_subparsers = swarm_parser.add_subparsers(dest="swarm_cmd", required=True)
    swarm_radar_parser = swarm_subparsers.add_parser(
        "radar", help="Show active workers and EU usage (Local)"
    )
    swarm_radar_parser.add_argument(
        "--worker-id",
        help="Optional worker ID filter for focusing on a single active worker",
    )
    swarm_subparsers.add_parser("nodes", help="List discovered P2P nodes (Global)")

    dashboard_parser = subparsers.add_parser(
        "dashboard",
        help="Full-screen interactive operations dashboard",
        description=(
            "Launch the B-OS Dashboard v2.0 - a full-screen interactive control center.\n\n"
            "Features:\n"
            "  • Multi-view modes: Overview | Extensions | Federation | Economy | Security | Evolution\n"
            "  • Real-time data refresh with keyboard navigation\n"
            "  • Integrated view of all B-OS subsystems\n\n"
            "Use bos pulse for the primary live observability stream, or bos monitor\n"
            "only when you need the legacy compatibility alias.\n\n"
            "Keyboard shortcuts (in dashboard):\n"
            "  1-6  Switch between views\n"
            "  n/p  Next/Previous view\n"
            "  q    Quit dashboard\n\n"
            "Requires the daemon to be running: bos daemon start"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  bos dashboard                              # Launch dashboard\n"
            "  bos dashboard --view extensions            # Start in extensions view\n"
            "  bos dashboard --interval 1.0               # Faster refresh rate\n"
            "  bos daemon start && bos dashboard          # Start daemon then dashboard\n"
        ),
    )
    dashboard_parser.add_argument(
        "--view",
        "-v",
        choices=["overview", "extensions", "federation", "economy", "security", "evolution"],
        help="Initial view to display (default: overview)"
    )
    dashboard_parser.add_argument(
        "--interval",
        "-i",
        type=float,
        default=2.0,
        help="Refresh interval in seconds (default: 2.0)"
    )

    results_parser = subparsers.add_parser(
        "results",
        help="View swarm execution results",
        description=(
            "Browse and inspect output from completed swarm task executions.\n\n"
            "  list  — show all stored execution results\n"
            "  show  — print full output for a specific task ID\n\n"
            "Requires the daemon to be running."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  bos results list            # all completed task results\n"
            "  bos results show <task-id>  # full output for one task\n"
        ),
    )
    results_subparsers = results_parser.add_subparsers(dest="results_cmd", required=True)
    results_subparsers.add_parser("list", help="List all execution results")
    results_show = results_subparsers.add_parser("show", help="Show full output for a task")
    results_show.add_argument("task_id", help="Task ID to inspect")

    research_parser = subparsers.add_parser(
        "research",
        help="查看研究对象（来自 workspace CLI）",
        description=(
            "浏览和查看来自 workspace CLI 的研究结果。\n\n"
            "  list  — 列出所有研究\n"
            "  open  — 查看研究全文\n\n"
            "从 workspace（wksp）的本地 SQLite 数据库读取数据。"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  bos research list             # 列出所有研究\n"
            "  bos research open 1           # 打开研究 #1\n"
            "  bos research open 1 --full    # 查看研究全文\n"
        ),
    )
    research_subparsers = research_parser.add_subparsers(dest="research_cmd", required=True)
    research_subparsers.add_parser("list", help="列出所有研究对象")
    research_open = research_subparsers.add_parser("open", help="查看研究详情")
    research_open.add_argument("research_id", type=int, help="研究 ID")
    research_open.add_argument("--full", action="store_true", help="显示全文")

    subparsers.add_parser(
        "version",
        help="Print B-OS version information",
        description="Print B-OS version, phase, and status from version.json.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="Examples:\n  bos version\n",
    )

    init_p = subparsers.add_parser(
        "init",
        help="Initialize B-OS workspace with guided setup wizard",
        description=(
            "Initialize a new B-OS workspace with step-by-step guided setup.\n\n"
            "Recommended for first-time users — runs an interactive wizard (Step 1/4, 2/4...)\n"
            "that detects domains, checks system health, and shows your next commands.\n\n"
            "  Step 1/4: Welcome & node identity\n"
            "  Step 2/4: LLM provider configuration\n"
            "  Step 3/4: System health check (bos doctor)\n"
            "  Step 4/4: Next steps & quick-start commands\n\n"
            "Re-running on an already-initialized workspace is safe — it prints\n"
            "current state and exits without overwriting configuration.\n\n"
            "Examples:\n"
            "  bos init --wizard          # guided step-by-step setup (recommended)\n"
            "  bos init                   # fast automated init\n"
            "  bos init --auto            # fully non-interactive\n"
            "  bos init --cluster         # init + federation cluster\n"
            "  bos doctor                 # re-check health after init\n"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    init_p.add_argument("--json", action="store_true", default=False, help="Output as machine-readable JSON")
    init_p.add_argument(
        "--cluster",
        action="store_true",
        default=False,
        help="Initialize as cluster node with federation support",
    )
    init_p.add_argument(
        "--bootstrap",
        action="append",
        default=[],
        metavar="ADDR",
        help="Bootstrap node address (can be specified multiple times). Example: --bootstrap node1:7420 --bootstrap node2:7420",
    )
    init_p.add_argument(
        "--auto",
        action="store_true",
        default=False,
        help="Automated initialization (no prompts, uses defaults/env)",
    )
    init_p.add_argument(
        "--wizard",
        action="store_true",
        default=False,
        help="Step-by-step guided setup wizard (1/4 → 2/4 → 3/4 → 4/4) — recommended for first time",
    )
    init_p.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        default=False,
        help="Show detailed output during initialization",
    )
    init_p.add_argument(
        "--preset",
        choices=["minimal", "standard", "full"],
        default=None,
        metavar="PRESET",
        help=(
            "Configuration preset: minimal (5 required fields), "
            "standard (15 fields), or full (30 fields, production cluster). "
            "Default: no preset (manual configuration)."
        ),
    )


def _register_eager_module_parsers(subparsers: argparse._SubParsersAction) -> None:  # type: ignore[type-arg]
    parser_specs = [
        ("approval", "register_approval_parser"),
        ("ext_cmd", "register_ext_parser"),
        ("dev_cmd", "register_dev_parser"),
        ("memory", "register_memory_parser"),
        ("knowledge", "register_knowledge_parser"),
        ("migrate", "register_migrate_parser"),
        ("ask", "register_ask_parser"),
        ("assistant_cmd", "register_assistant_parser"),
        ("xai_cmd", "register_xai_parser"),
        ("heal_cmd", "register_heal_parser"),
        ("federation", "register_federation_parser"),
        ("plugin", "register_plugin_parser"),
        ("plugins", "register_plugins_parser"),
        ("roles", "register_roles_parser"),
        ("committee", "register_committee_parser"),
        ("conductor_cmd", "register_conductor_parser"),
        ("economy", "register_economy_parser"),
        ("execution", "register_execution_parser"),
        ("governance", "register_governance_parser"),
        ("harvest_cmd", "register_harvest_parser"),
        ("tutorial", "register_tutorial_parser"),
        ("workflow_cmd", "register_workflow_parser"),
        ("genesis", "register_genesis_parser"),
        ("tenant", "register_tenant_parser"),
        ("logos", "register_logos_parser"),
        ("monitoring", "register_monitoring_parser"),
        ("doctor", "register_doctor_parser"),
        ("harness", "register_harness_parser"),
        ("immunity", "register_immunity_parser"),
        ("gateway", "register_gateway_parser"),
        ("daemon_cmd", "register_daemon_parser"),
        ("pulse", "register_pulse_parser"),
    ]
    for module_name, parser_name in parser_specs:
        _safe_register_parser(subparsers, module_name, parser_name)


def _register_deferred_module_parsers(
    subparsers: argparse._SubParsersAction,
) -> None:  # type: ignore[type-arg]
    parser_specs = [
        ("task_cmd", "register_task_parser"),
        ("mcp_cmd", "register_mcp_parser"),
        ("vision", "register_vision_parser"),
        ("help_cmd", "register_help_parser"),
        ("association", "register_association_parser"),
        ("ecosystem_cmd", "register_ecosystem_parser"),
    ]
    for module_name, parser_name in parser_specs:
        _safe_register_parser(subparsers, module_name, parser_name)


def _resolve_cli_profile() -> str:
    profile = os.environ.get("BOS_CLI_PROFILE", "full").strip().lower()
    if profile in {"minimal", "full"}:
        return profile
    return "full"


def register_all_commands(subparsers: argparse._SubParsersAction) -> None:  # type: ignore[type-arg]
    _register_core_parsers(subparsers)
    _register_deferred_module_parsers(subparsers)
    if _resolve_cli_profile() == "minimal":
        _log.info("BOS_CLI_PROFILE=minimal: skipping eager parser registration")
        return
    _register_eager_module_parsers(subparsers)
