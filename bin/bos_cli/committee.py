from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
Layer: L3
---
"""
"""bos committee — Committee management CLI for B-OS governance.

Commands
--------
bos committee list-domains      list available domain presets
bos committee create <domain>   create a committee for a domain
bos committee info <domain>     show roles and responsibilities
bos committee deliberate        run a deliberation template
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Committee_CLI ≡ Module
# 内涵 ≝ {handle_committee, register_committee_parser}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Committee_CLI)}
# 功能 ⊢ {List_Domains, Create_Committee, Show_Info, Deliberate}
# =============================================================================
import argparse
import sys
from typing import Any, Protocol, TypedDict

import click

# ---------------------------------------------------------------------------
# Optional rich console (graceful fallback)
# ---------------------------------------------------------------------------
console: Any

try:
    from .ui import console as rich_console
    from .ui import print_error, print_info, print_success

    console = rich_console
    _RICH = True
except ImportError:
    import types

    console = types.SimpleNamespace(print=print, rule=lambda *a, **kw: None)
    _RICH = False

    def print_error(msg: str) -> None:
        click.echo(f"[ERROR] {msg}", err=True)

    def print_info(msg: str) -> None:
        click.echo(f"[INFO] {msg}")

    def print_success(msg: str) -> None:
        click.echo(f"[OK] {msg}")


# ---------------------------------------------------------------------------
# Domain presets
# ---------------------------------------------------------------------------


class _DomainPreset(TypedDict):
    description: str
    roles: list[str]
    quorum: int


class _ADRLike(Protocol):
    id: str
    title: str
    status: str
    author: str
    created_at: str
    updated_at: str
    context: str | None
    decision: str | None
    consequences: str | None


class _ADRStorageLike(Protocol):
    def list(self, status: str | None = None) -> list[_ADRLike]: ...
    def get(self, adr_id: str) -> _ADRLike | None: ...
    def create(self, title: str, context: str, author: str = "@Prime") -> _ADRLike: ...
    def update(self, adr_id: str, **fields: object) -> None: ...
    def transition(self, adr_id: str, new_status: str) -> bool: ...


_DOMAIN_PRESETS: dict[str, _DomainPreset] = {
    "platform": {
        "description": "Infrastructure, DevOps, and platform reliability",
        "roles": ["CTO", "TECH_LEAD", "PLATFORM", "QA_LEAD", "DEVIL_ADVOCATE"],
        "quorum": 3,
    },
    "product": {
        "description": "Product vision, roadmap, and user stories",
        "roles": ["CPO", "CTO", "TECH_LEAD", "QA_LEAD", "SYNTHESIZER"],
        "quorum": 3,
    },
    "security": {
        "description": "Security review, RBAC, and audit",
        "roles": ["CTO", "SECURITY", "TECH_LEAD", "QA_LEAD"],
        "quorum": 2,
    },
    "data": {
        "description": "Data models, schemas, and storage strategy",
        "roles": ["DATA_ARCHITECT", "CTO", "TECH_LEAD", "RESEARCHER"],
        "quorum": 2,
    },
    "ml-ops": {
        "description": "ML pipeline, model deployment, and experimentation",
        "roles": ["RESEARCHER", "DATA_ARCHITECT", "TECH_LEAD", "PLATFORM"],
        "quorum": 2,
    },
    "growth": {
        "description": "Growth, ecosystem, and external integrations",
        "roles": ["CGO", "CPO", "TECH_LEAD", "FACILITATOR"],
        "quorum": 2,
    },
}

_DELIBERATION_TEMPLATE = """\
=== Committee Deliberation Template ===

Topic: {topic}
Domain: {domain}
Quorum: {quorum}

Agenda:
  1. Problem statement (5 min)
  2. Context review — relevant ADRs / RFCs (10 min)
  3. Options analysis (15 min)
  4. Risk / trade-off discussion (10 min)
  5. Consensus check (5 min)
  6. Decision + action items capture (5 min)

Roles present: {roles}

---
Decision record will be written as an ADR.
"""


# ---------------------------------------------------------------------------
# Handlers
# ---------------------------------------------------------------------------


def handle_committee_list_domains() -> None:
    """List available domain presets."""
    if _RICH:
        console.rule("[bold cyan]Available Committee Domains")
    else:
        click.echo("\n=== Available Committee Domains ===")
    for domain, info in _DOMAIN_PRESETS.items():
        click.echo(f"  {domain:<12}  {info['description']}")
    click.echo()


def handle_committee_create(domain: str) -> None:
    """Create a committee for the given domain."""
    preset = _DOMAIN_PRESETS.get(domain)
    if preset is None:
        print_error(f"Unknown domain: '{domain}'. Run 'bos committee list-domains' to see options.")
        sys.exit(1)
    print_success(f"Committee created for domain: {domain}")
    click.echo(f"  Description : {preset['description']}")
    click.echo(f"  Roles       : {', '.join(preset['roles'])}")
    click.echo(f"  Quorum      : {preset['quorum']}")


def handle_committee_info(domain: str) -> None:
    """Show roles and responsibilities for a domain preset."""
    preset = _DOMAIN_PRESETS.get(domain)
    if preset is None:
        print_error(f"Unknown domain: '{domain}'. Run 'bos committee list-domains' to see options.")
        sys.exit(1)
    try:
        from organs.D_Governance.organs.committee import CommitteeFactory

        committee = CommitteeFactory.for_domain(domain, goal=str(preset["description"]))
        click.echo(f"\n=== {domain.upper()} Committee ===")
        click.echo(f"Description: {preset['description']}")
        click.echo(f"Quorum     : {preset['quorum']}")
        click.echo("\nRoles:")
        for role in committee.roles:
            resps = ", ".join(role.responsibilities[:2]) if role.responsibilities else "—"
            click.echo(f"  [{role.role_type.value:<18}] {role.name:<20}  {resps}")
    except ImportError:
        # Fallback: static display when nucleus not importable
        click.echo(f"\n=== {domain.upper()} Committee ===")
        click.echo(f"Description: {preset['description']}")
        click.echo(f"Quorum     : {preset['quorum']}")
        click.echo(f"Roles      : {', '.join(preset['roles'])}")


def handle_committee_deliberate(domain: str, topic: str) -> None:
    """Print a deliberation template for the given domain and topic."""
    preset = _DOMAIN_PRESETS.get(
        domain,
        {
            "description": "General committee deliberation",
            "roles": ["CTO", "TECH_LEAD"],
            "quorum": 2,
        },
    )
    roles_str = ", ".join(preset["roles"])
    click.echo(
        _DELIBERATION_TEMPLATE.format(
            topic=topic,
            domain=domain,
            quorum=preset["quorum"],
            roles=roles_str,
        )
    )


def handle_committee(args: argparse.Namespace) -> None:
    """Dispatch committee subcommand."""
    cmd = args.committee_cmd

    if cmd == "list-domains":
        handle_committee_list_domains()
    elif cmd == "create":
        handle_committee_create(args.domain)
    elif cmd == "info":
        handle_committee_info(args.domain)
    elif cmd == "deliberate":
        topic = getattr(args, "topic", "General deliberation")
        domain = getattr(args, "domain", "platform")
        handle_committee_deliberate(domain, topic)
    elif cmd == "adr":
        handle_committee_adr(args)
    else:
        print_error(f"Unknown committee subcommand: {cmd}")
        sys.exit(1)


# ---------------------------------------------------------------------------
# ADR subcommand handlers
# ---------------------------------------------------------------------------


def _get_adr_storage() -> _ADRStorageLike:
    """Return a SQLiteADRStorage instance (lazy import)."""
    from organs.D_Governance.organs.adr_storage import SQLiteADRStorage

    return SQLiteADRStorage()


def handle_committee_adr(args: argparse.Namespace) -> None:
    """Dispatch 'bos committee adr' sub-subcommands."""
    adr_cmd = getattr(args, "adr_cmd", None)

    if adr_cmd == "list":
        _adr_list(status=getattr(args, "status", None))
    elif adr_cmd == "show":
        _adr_show(args.id)
    elif adr_cmd == "create":
        _adr_create(
            title=args.title, context=args.context, author=getattr(args, "author", "@Prime")
        )
    elif adr_cmd == "decide":
        _adr_decide(
            adr_id=args.id,
            decision=getattr(args, "decision", ""),
            consequences=getattr(args, "consequences", ""),
        )
    else:
        click.echo("Usage: bos committee adr {list,show,create,decide} [options]")
        click.echo("Run 'bos committee adr --help' for more information.")


def _adr_list(status: str | None = None) -> None:
    storage = _get_adr_storage()
    adrs = storage.list(status=status)
    if not adrs:
        print_info("No ADRs found.")
        return
    label = f" [{status}]" if status else ""
    console.print(f"\n=== Architecture Decision Records{label} ===\n")
    for adr in adrs:
        click.echo(f"  {adr.id}  [{adr.status}]  {adr.title}  (author: {adr.author})")
    click.echo()


def _adr_show(adr_id: str) -> None:
    storage = _get_adr_storage()
    adr = storage.get(adr_id)
    if adr is None:
        print_error(f"ADR '{adr_id}' not found.")
        sys.exit(1)
    click.echo(f"\n{'=' * 60}")
    click.echo(f"ID:           {adr.id}")
    click.echo(f"Title:        {adr.title}")
    click.echo(f"Status:       {adr.status}")
    click.echo(f"Author:       {adr.author}")
    click.echo(f"Created:      {adr.created_at}")
    click.echo(f"Updated:      {adr.updated_at}")
    click.echo(f"\nContext:\n  {adr.context or '(none)'}")
    click.echo(f"\nDecision:\n  {adr.decision or '(pending)'}")
    click.echo(f"\nConsequences:\n  {adr.consequences or '(pending)'}")
    click.echo(f"{'=' * 60}\n")


def _adr_create(title: str, context: str, author: str = "@Prime") -> None:
    storage = _get_adr_storage()
    adr = storage.create(title=title, context=context, author=author)
    print_success(f"Created {adr.id}: {adr.title} [DRAFT]")


def _adr_decide(adr_id: str, decision: str, consequences: str) -> None:
    storage = _get_adr_storage()
    adr = storage.get(adr_id)
    if adr is None:
        print_error(f"ADR '{adr_id}' not found.")
        sys.exit(1)
    storage.update(adr_id, decision=decision, consequences=consequences)
    # Advance to REVIEW if still DRAFT, then DECIDED
    if adr.status == "DRAFT":
        storage.transition(adr_id, "REVIEW")
    ok = storage.transition(adr_id, "DECIDED")
    if ok:
        print_success(f"{adr_id} → DECIDED")
    else:
        print_error(f"Could not transition {adr_id} to DECIDED (current status: {adr.status})")
        sys.exit(1)


# ---------------------------------------------------------------------------
# Parser registration
# ---------------------------------------------------------------------------


def register_committee_parser(
    subparsers: argparse._SubParsersAction[argparse.ArgumentParser],
) -> None:
    """Register 'bos committee' subcommand with its sub-subcommands."""
    committee_parser = subparsers.add_parser(
        "committee",
        help="Committee governance — create, inspect, and run deliberations",
    )
    committee_subparsers = committee_parser.add_subparsers(
        dest="committee_cmd",
        required=True,
    )

    # list-domains
    committee_subparsers.add_parser(
        "list-domains",
        help="List available domain presets",
    )

    # create <domain>
    create_p = committee_subparsers.add_parser(
        "create",
        help="Create a committee for a domain",
    )
    create_p.add_argument("domain", help="Domain preset name (see list-domains)")

    # info <domain>
    info_p = committee_subparsers.add_parser(
        "info",
        help="Show roles and responsibilities for a domain committee",
    )
    info_p.add_argument("domain", help="Domain preset name")

    # deliberate
    deliberate_p = committee_subparsers.add_parser(
        "deliberate",
        help="Run a deliberation template",
    )
    deliberate_p.add_argument(
        "--domain",
        default="platform",
        help="Domain preset (default: platform)",
    )
    deliberate_p.add_argument(
        "--topic",
        default="General deliberation",
        help="Topic for this deliberation",
    )

    # adr
    adr_p = committee_subparsers.add_parser(
        "adr",
        help="Manage Architecture Decision Records",
    )
    adr_sub = adr_p.add_subparsers(dest="adr_cmd", required=False)

    # bos committee adr list [--status ...]
    adr_list_p = adr_sub.add_parser("list", help="List all ADRs")
    adr_list_p.add_argument(
        "--status",
        choices=["DRAFT", "REVIEW", "DECIDED", "SUPERSEDED"],
        default=None,
        help="Filter by status",
    )

    # bos committee adr show <id>
    adr_show_p = adr_sub.add_parser("show", help="Show a specific ADR")
    adr_show_p.add_argument("id", help="ADR ID (e.g. ADR-A1B2C3D4)")

    # bos committee adr create --title "..." --context "..."
    adr_create_p = adr_sub.add_parser("create", help="Create a new ADR")
    adr_create_p.add_argument("--title", required=True, help="Short descriptive title")
    adr_create_p.add_argument("--context", required=True, help="Problem context / motivation")
    adr_create_p.add_argument("--author", default="@Prime", help="Author (default: @Prime)")

    # bos committee adr decide <id> --decision "..." --consequences "..."
    adr_decide_p = adr_sub.add_parser("decide", help="Record decision and advance to DECIDED")
    adr_decide_p.add_argument("id", help="ADR ID")
    adr_decide_p.add_argument("--decision", required=True, help="Decision text")
    adr_decide_p.add_argument("--consequences", default="", help="Consequences / trade-offs")
