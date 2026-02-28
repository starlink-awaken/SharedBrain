"""Governance & compliance command handlers.

Commands: check, audit, immune, sync, heal, sudo, propose, pdd-status, close
"""


def _check(args, ctx):
    return ctx['bridge'].check()


def _audit(args, ctx):
    return ctx['bridge'].audit()


def _immune(args, ctx):
    return ctx['bridge'].immune()


def _sync(args, ctx):
    return ctx['bridge'].sync()


def _heal(args, ctx):
    if args:
        return ctx['bridge'].heal(args[0])
    return "Usage: heal <event_id>"


def _sudo(args, ctx):
    layer = args[0] if args else "L2"
    duration = int(args[1]) if len(args) > 1 else 300
    return ctx['bridge'].sudo(layer, duration)


# ── PDD Engine (RFC-020) ──────────────────────────────────────────
def _propose(args, ctx):
    """brain propose <title> [--type RFC|Protocol] [--layer L0-L4]"""
    if not args:
        return "Usage: brain propose <title>"
    # Parse optional flags
    title_parts = []
    rfc_type = "RFC"
    layer = "L4"
    i = 0
    while i < len(args):
        if args[i] == "--type" and i + 1 < len(args):
            rfc_type = args[i + 1]
            i += 2
        elif args[i] == "--layer" and i + 1 < len(args):
            layer = args[i + 1]
            i += 2
        else:
            title_parts.append(args[i])
            i += 1
    title = " ".join(title_parts)
    return ctx['bridge'].pdd_propose(title, rfc_type=rfc_type, layer=layer)


def _pdd_status(args, ctx):
    """brain pdd-status [--filter active|draft|all]"""
    filter_mode = "active"
    if args and args[0] in ("--filter", "-f") and len(args) > 1:
        filter_mode = args[1]
    elif args and args[0] in ("all", "draft", "active"):
        filter_mode = args[0]
    return ctx['bridge'].pdd_status(filter_mode)


def _close_rfc(args, ctx):
    """brain close <rfc-id>"""
    rfc_id = args[0] if args else ""
    return ctx['bridge'].pdd_close(rfc_id)


GOVERNANCE_COMMANDS = {
    # check / self-check
    "check": _check, "自检": _check,
    # audit
    "audit": _audit, "审计": _audit,
    # immune / security scan
    "immune": _immune, "免疫": _immune, "扫描": _immune,
    # sync / governance sync
    "sync": _sync, "同步": _sync,
    # heal / rollback
    "heal": _heal, "自愈": _heal, "rollback": _heal,
    # sudo / privilege elevation
    "sudo": _sudo, "提权": _sudo,
    # PDD Engine (RFC-020)
    "propose": _propose, "提案": _propose,
    "pdd-status": _pdd_status, "pdd": _pdd_status, "提案状态": _pdd_status,
    "close": _close_rfc, "关闭": _close_rfc,
}
