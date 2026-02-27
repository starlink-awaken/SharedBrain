"""Governance & compliance command handlers.

Commands: check, audit, immune, sync, heal, sudo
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
}
