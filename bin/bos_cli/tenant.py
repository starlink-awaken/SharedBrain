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
"""bos tenant — Multi-tenant EU quota management CLI.

Commands
--------
bos tenant list                              show all tenants with usage stats
bos tenant create <id> <name> --quota <f>   create a tenant
bos tenant info <id>                         show tenant details
bos tenant reset <id>                        reset EU usage to 0
bos tenant set-quota <id> <quota>            update quota ceiling
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Tenant_CLI ≡ Module
# 内涵 ≝ {handle_tenant_list, handle_tenant_create, handle_tenant_info,
#          handle_tenant_reset, handle_tenant_set_quota, register_tenant_parser}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Tenant_CLI)}
# 功能 ⊢ {List_Tenants, Create_Tenant, Show_Info, Reset_Quota, Set_Quota}
# =============================================================================
import argparse
import sys
from typing import Any

import click

# ---------------------------------------------------------------------------
# Optional rich console (graceful fallback)
# ---------------------------------------------------------------------------
console: Any

try:
    from .ui import (
        console as rich_console,
    )
    from .ui import (
        create_table,
        print_error,
        print_info,
        print_success,
    )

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

    def create_table(title: str, columns: list[str]) -> object | None:
        return None


# ---------------------------------------------------------------------------
# TenantManager import
# ---------------------------------------------------------------------------
from nucleus.Z_Spore.interfaces.tenant import (  # noqa: E402
    TenantManager,
)

_manager = TenantManager()


# ---------------------------------------------------------------------------
# Handlers
# ---------------------------------------------------------------------------


def handle_tenant_list(args: argparse.Namespace) -> None:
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
        header = (
            f"{'ID':<20} {'Name':<20} {'Quota':>10} {'Used':>10} {'Available':>10} {'Util%':>8}"
        )
        click.echo(header)
        click.echo("-" * len(header))
        for row in report:
            click.echo(
                f"{row['tenant_id']:<20} {row['name']:<20} "
                f"{row['eu_quota']:>10.2f} {row['eu_used']:>10.4f} "
                f"{row['eu_available']:>10.4f} {row['utilization_pct']:>7.2f}%"
            )


def handle_tenant_create(args: argparse.Namespace) -> None:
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


def handle_tenant_info(args: argparse.Namespace) -> None:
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
        click.echo(f"Tenant:       {tenant.tenant_id}")
        click.echo(f"Name:         {tenant.name}")
        click.echo(f"EU Quota:     {tenant.eu_quota:.4f}")
        click.echo(f"EU Used:      {tenant.eu_used:.4f}")
        click.echo(f"EU Reserved:  {tenant.eu_reserved:.4f}")
        click.echo(f"EU Available: {tenant.eu_available():.4f}")
        click.echo(f"Utilization:  {tenant.utilization_pct():.2f}%")


def handle_tenant_reset(args: argparse.Namespace) -> None:
    """Reset EU usage for a tenant."""
    try:
        _manager.reset_tenant_quota(args.tenant_id)
        print_success(f"EU usage reset for tenant {args.tenant_id!r}.")
    except KeyError as exc:
        print_error(str(exc))
        sys.exit(1)


def handle_tenant_set_quota(args: argparse.Namespace) -> None:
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


def register_tenant_parser(
    subparsers: argparse._SubParsersAction[argparse.ArgumentParser],
) -> None:
    """Register 'bos tenant' and its sub-commands into the root argparse."""
    tenant_parser = subparsers.add_parser(
        "tenant",
        help="Manage enterprise EU quota tenants",
        description="Manage enterprise Energy-Unit (EU) quota allocations across multi-tenant B-OS deployments.",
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
