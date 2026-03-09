"""bos tenant — Multi-tenant EU quota management CLI.

Commands
--------
bos tenant list                              show all tenants with usage stats
bos tenant create <id> <name> --quota <f>   create a tenant
bos tenant info <id>                         show tenant details
bos tenant reset <id>                        reset EU usage to 0
bos tenant set-quota <id> <quota>            update quota ceiling
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Tenant_CLI ≡ Module
# 内涵 ≝ {handle_tenant_list, handle_tenant_create, handle_tenant_info,
#          handle_tenant_reset, handle_tenant_set_quota, register_tenant_parser}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Tenant_CLI)}
# 功能 ⊢ {List_Tenants, Create_Tenant, Show_Info, Reset_Quota, Set_Quota}
# =============================================================================


import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Ensure project root is importable
# ---------------------------------------------------------------------------
_project_root = Path(__file__).resolve().parents[2]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

# ---------------------------------------------------------------------------
# Optional rich console (graceful fallback)
# ---------------------------------------------------------------------------
try:
    from .ui import (  # type: ignore[import]
        console,
        create_table,
        print_error,
        print_info,
        print_success,
    )

    _RICH = True
except ImportError:
    import types

    console = types.SimpleNamespace(print=print, rule=lambda *a, **kw: None)  # type: ignore[assignment]
    _RICH = False

    def print_error(msg: str) -> None:  # type: ignore[misc]
        print(f"[ERROR] {msg}", file=sys.stderr)

    def print_info(msg: str) -> None:  # type: ignore[misc]
        print(f"[INFO] {msg}")

    def print_success(msg: str) -> None:  # type: ignore[misc]
        print(f"[OK] {msg}")

    def create_table(title: str, columns: list[str]):  # type: ignore[misc]
        return None


# ---------------------------------------------------------------------------
# TenantManager import
# ---------------------------------------------------------------------------
from nucleus.interfaces.tenant import (  # noqa: E402
    TenantManager,
)

_manager = TenantManager()


# ---------------------------------------------------------------------------
# Handlers
# ---------------------------------------------------------------------------


def handle_tenant_list(args) -> None:  # noqa: ANN001
    """Print a rich table (or plain text) of all tenants and their EU usage."""
    report = _manager.get_status_report()
    if not report:
        print_info("No tenants registered.")
        return

    if _RICH:
        table = create_table(
            "Tenant EU Quota Report",
            ["ID", "Name", "Quota", "Used", "Available", "Utilization %"],
        )
        for row in report:
            table.add_row(
                row["tenant_id"],
                row["name"],
                f"{row['eu_quota']:.2f}",
                f"{row['eu_used']:.4f}",
                f"{row['eu_available']:.4f}",
                f"{row['utilization_pct']:.2f}%",
            )
        console.print(table)
    else:
        header = f"{'ID':<20} {'Name':<20} {'Quota':>10} {'Used':>10} {'Available':>10} {'Util%':>8}"
        print(header)
        print("-" * len(header))
        for row in report:
            print(
                f"{row['tenant_id']:<20} {row['name']:<20} "
                f"{row['eu_quota']:>10.2f} {row['eu_used']:>10.4f} "
                f"{row['eu_available']:>10.4f} {row['utilization_pct']:>7.2f}%"
            )


def handle_tenant_create(args) -> None:  # noqa: ANN001
    """Create a new tenant with the given id, name, and quota."""
    try:
        tenant = _manager.create_tenant(
            tenant_id=args.tenant_id,
            name=args.name,
            eu_quota=args.quota,
        )
        print_success(
            f"Tenant {tenant.tenant_id!r} ({tenant.name}) created "
            f"with quota {tenant.eu_quota:.2f} EU."
        )
    except ValueError as exc:
        print_error(str(exc))
        sys.exit(1)


def handle_tenant_info(args) -> None:  # noqa: ANN001
    """Show detailed info for a single tenant."""
    try:
        tenant = _manager.get_tenant(args.tenant_id)
    except KeyError as exc:
        print_error(str(exc))
        sys.exit(1)

    if _RICH:
        console.rule(f"[bold cyan]Tenant: {tenant.tenant_id}")
        console.print(f"  [bold]Name:[/]            {tenant.name}")
        console.print(f"  [bold]EU Quota:[/]        {tenant.eu_quota:.4f}")
        console.print(f"  [bold]EU Used:[/]         {tenant.eu_used:.4f}")
        console.print(f"  [bold]EU Reserved:[/]     {tenant.eu_reserved:.4f}")
        console.print(f"  [bold]EU Available:[/]    {tenant.eu_available():.4f}")
        console.print(f"  [bold]Utilization:[/]     {tenant.utilization_pct():.2f}%")
        console.print(f"  [bold]Reset Interval:[/]  {tenant.reset_interval_s:.0f}s")
        if tenant.metadata:
            console.print(f"  [bold]Metadata:[/]        {tenant.metadata}")
    else:
        print(f"Tenant:       {tenant.tenant_id}")
        print(f"Name:         {tenant.name}")
        print(f"EU Quota:     {tenant.eu_quota:.4f}")
        print(f"EU Used:      {tenant.eu_used:.4f}")
        print(f"EU Reserved:  {tenant.eu_reserved:.4f}")
        print(f"EU Available: {tenant.eu_available():.4f}")
        print(f"Utilization:  {tenant.utilization_pct():.2f}%")


def handle_tenant_reset(args) -> None:  # noqa: ANN001
    """Reset EU usage for a tenant."""
    try:
        _manager.reset_tenant_quota(args.tenant_id)
        print_success(f"EU usage reset for tenant {args.tenant_id!r}.")
    except KeyError as exc:
        print_error(str(exc))
        sys.exit(1)


def handle_tenant_set_quota(args) -> None:  # noqa: ANN001
    """Update the EU quota for a tenant."""
    try:
        _manager.update_quota(args.tenant_id, args.quota)
        print_success(f"Quota for {args.tenant_id!r} updated to {args.quota:.2f} EU.")
    except KeyError as exc:
        print_error(str(exc))
        sys.exit(1)


# ---------------------------------------------------------------------------
# Parser registration
# ---------------------------------------------------------------------------


def register_tenant_parser(subparsers) -> None:  # noqa: ANN001
    """Register 'bos tenant' and its sub-commands into the root argparse."""
    tenant_parser = subparsers.add_parser(
        "tenant",
        help="Manage enterprise EU quota tenants",
    )
    tenant_sub = tenant_parser.add_subparsers(dest="tenant_cmd", required=True)

    # list
    tenant_sub.add_parser("list", help="List all tenants with EU usage stats")

    # create
    create_p = tenant_sub.add_parser("create", help="Register a new tenant")
    create_p.add_argument("tenant_id", help="Unique tenant identifier")
    create_p.add_argument("name", help="Human-readable tenant name")
    create_p.add_argument(
        "--quota",
        type=float,
        required=True,
        help="EU quota ceiling per billing period",
    )

    # info
    info_p = tenant_sub.add_parser("info", help="Show details for a single tenant")
    info_p.add_argument("tenant_id", help="Tenant identifier")

    # reset
    reset_p = tenant_sub.add_parser("reset", help="Reset EU usage to 0 for a tenant")
    reset_p.add_argument("tenant_id", help="Tenant identifier")

    # set-quota
    sq_p = tenant_sub.add_parser("set-quota", help="Update EU quota for a tenant")
    sq_p.add_argument("tenant_id", help="Tenant identifier")
    sq_p.add_argument("quota", type=float, help="New EU quota ceiling")
