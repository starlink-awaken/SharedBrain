"""Memory & knowledge command handlers.

Commands: recall, learn, recap, think, sync-mind, find, symbol,
          context, qmd, memrl, dream, offline
"""


def _recall(args, ctx):
    return ctx['bridge'].recall(" ".join(args))


def _learn(args, ctx):
    if len(args) >= 2:
        return ctx['bridge'].learn(args[0], " ".join(args[1:]))
    return "Usage: learn <topic> <content>"


def _recap(args, ctx):
    limit = int(args[0]) if args else 10
    return ctx['bridge'].recap(limit)


def _think(args, ctx):
    return ctx['bridge'].think(" ".join(args))


def _sync_mind(args, ctx):
    tid = args[0] if args else "current"
    payload = args[1] if len(args) > 1 else None
    return ctx['bridge'].sync_mind(tid, payload)


def _find(args, ctx):
    return ctx['bridge'].find(" ".join(args))


def _symbol(args, ctx):
    query = " ".join(args) if args else ""
    return ctx['bridge'].symbol(query)


def _context(args, ctx):
    target = args[0] if args else "."
    return ctx['bridge'].context(target)


def _qmd(args, ctx):
    subcmd = args[0] if args else "help"
    rest = args[1:] if len(args) > 1 else []
    return ctx['bridge'].qmd(subcmd, rest)


def _memrl(args, ctx):
    subcmd = args[0] if args else "help"
    rest = args[1:] if len(args) > 1 else []
    return ctx['bridge'].memrl(subcmd, rest)


def _dream(args, ctx):
    return ctx['bridge'].dream()


def _offline(args, ctx):
    subcmd = args[0] if args else "help"
    rest = args[1:] if len(args) > 1 else []
    return ctx['bridge'].offline(subcmd, rest)


MEMORY_COMMANDS = {
    # recall / memory
    "recall": _recall, "召回": _recall, "memory": _recall,
    # learn
    "learn": _learn, "学习": _learn,
    # recap / situational awareness
    "recap": _recap, "复盘": _recap, "awareness": _recap,
    # think
    "think": _think, "思考": _think,
    # sync-mind / cognitive handoff
    "sync-mind": _sync_mind, "思维同步": _sync_mind, "handoff": _sync_mind,
    # find / search
    "find": _find, "检索": _find, "search": _find,
    # symbol
    "symbol": _symbol, "符号": _symbol, "symbols": _symbol,
    # context / sketch
    "context": _context, "语境": _context, "sketch": _context,
    # qmd
    "qmd": _qmd,
    # memrl
    "memrl": _memrl,
    # dream
    "dream": _dream, "梦境": _dream,
    # offline
    "offline": _offline,
}
